package com.l4d.infected.client;

import com.l4d.infected.entity.Infected;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** Per entity animation player: gait driven by the distance really covered, action clips, crossfades, look, flinch and jiggle bones. */
final class AnimState {
    private static final float D = Mth.DEG_TO_RAD;
    final Rig rig;
    final float scale;
    final float[] g;                     // per bone: global rotation (3x3, row major) + position in px
    private final float[] pose, a, b, from, last;
    private final int neck, head, chest, spine;
    private final int[] jig;             // per bone: index into js or -1
    private final float[] js;            // per loose bone: pitch, roll, vPitch, vRoll, last xyz, gain
    private final boolean[] lower;       // legs and pelvis keep running while an "upper" clip plays

    private float time = Float.NaN, phase, speed, idleT, airT, fade = 1, fadeLen = 1, turn, lastYaw, look = 1;
    private double lx, ly, lz;
    private String key = "";
    private Rig.Clip act;
    private float fp, fy, fr, vp, vy, vr; // flinch spring (degrees)
    private int lastHurt;
    private boolean fresh;                // no usable bone motion yet: do not kick the loose parts

    AnimState(Rig rig, float scale) {
        this.rig = rig; this.scale = scale;
        int n = rig.bones.length, m = 3 + n * 4;
        pose = new float[m]; a = new float[m]; b = new float[m]; from = new float[m]; last = new float[m]; g = new float[n * 12];
        neck = rig.bone("neck"); head = rig.bone("head"); chest = rig.bone("chest"); spine = rig.bone("spine");
        jig = new int[n]; lower = new boolean[n];
        int loose = 0;
        for (int i = 0; i < n; i++) { jig[i] = gain(rig.bones[i]) != 0 ? loose++ : -1; lower[i] = rig.bones[i].matches("hips|skirt|(leg|shin|foot|toe)_."); }
        js = new float[loose * 8];
        for (int i = 0; i < n; i++) if (jig[i] >= 0) js[jig[i] * 8 + 7] = gain(rig.bones[i]);
    }

    /** how far a loose part swings (degrees per block/tick); negative = it stands up instead of hanging down. */
    private static float gain(String n) {
        return switch (n) {
            case "skirt" -> 150; case "hair" -> 150; case "tail" -> 230; case "gut1", "gut2", "gut3" -> 60;
            case "cap_l", "cap_r" -> -170; case "belly", "sac", "mand_l", "mand_r" -> 55; default -> 0;
        };
    }

    void update(Infected e, float pt) {
        float now = e.tickCount + pt, dt = now - time, yaw = Mth.rotLerp(pt, e.yBodyRotO, e.yBodyRot);
        double x = Mth.lerp(pt, e.xo, e.getX()), y = Mth.lerp(pt, e.yo, e.getY()), z = Mth.lerp(pt, e.zo, e.getZ());
        if (dt == 0) return;                                        // same frame again (shader shadow pass)
        if (!(dt > 0 && dt < 10)) { lx = x; ly = y; lz = z; lastYaw = yaw; fade = 1; dt = 0; fresh = true; } // first frame, or unseen for a while
        time = now;

        // ---- the distance covered along the facing drives the gait, so feet stay planted
        double dx = x - lx, dy = y - ly, dz = z - lz;
        lx = x; ly = y; lz = z;
        float s = Mth.sin(yaw * D), c = Mth.cos(yaw * D), dist = (float) Math.sqrt(dx * dx + dz * dz), fwd = (float) (-s * dx + c * dz);
        if (dist > 2f * Math.max(dt, .05f)) { dist = fwd = 0; dx = dy = dz = 0; } // teleport
        float yawStep = Mth.clamp(Mth.wrapDegrees(yaw - lastYaw), -30, 30);
        lastYaw = yaw;
        if (dt > 0) { float k = 1 - (float) Math.exp(-dt / 2.2f); speed += (dist / dt - speed) * k; turn += (yawStep / dt - turn) * k; }
        airT = e.onGround() || e.isNoAi() || e.isPassenger() || e.isInWater() || e.onClimbable() ? 0 : airT + dt;
        idleT += dt;

        // ---- base layer: idle / walk / run
        int seed = e.getId();
        String idleName = e.idleClip();
        Rig.Clip idle = rig.clip(idleName, seed), walk = rig.clip("walk", seed), run = rig.clip("run", seed / 3);
        float vr = run.stride * scale / run.ticks, wm = smooth(speed, .012f, .05f), wr = smooth(speed, .42f * vr, .8f * vr);
        phase += (fwd < -.3f * dist ? -dist : dist) / (scale * Mth.lerp(wr, walk.stride, run.stride));
        phase -= Mth.floor(phase);
        idle.sample(idleT + seed * 7, pose);
        if (wm > 0) {
            walk.sample(phase * walk.ticks, a);
            if (wr > 0) { run.sample(phase * run.ticks, b); mix(a, b, wr, wr); }
            mix(pose, a, wm, wm);
        }

        // ---- action / death / fall on top
        int id = e.action();
        String k;
        if (e.deathTime > 0) k = key.startsWith("death") ? key : speed > .1f && rig.clips.containsKey("deathrun") ? "deathrun" : "death";
        else if (id != 0) k = id + "@" + e.actionStart;
        else k = airT > 3.5f ? "fall" : idleName;
        if (!k.equals(key)) {
            float len = act == null ? 5 : act.fout;
            act = null;
            if (e.deathTime > 0 || k.equals("fall")) act = rig.clip(k, seed);
            else if (id != 0) {
                int r = seed * 31 + e.actionStart * 7;
                String n = "a" + id, m = n + "m";
                act = rig.clip(rig.clips.containsKey(m) && (e.altPicksHand(id) ? e.alt() : (r & 8) != 0) ? m : n, r);
            }
            if (!key.isEmpty()) { fade = 0; fadeLen = act == null ? len : act.fin; System.arraycopy(last, 0, from, 0, last.length); }
            key = k;
        }
        float lookTo = e.lookWeight();
        if (act != null) {
            float t = idleT;
            if (e.deathTime > 0) { t = e.deathTime - 1 + pt; lookTo = 0; }
            else if (id != 0) { t = e.actionTime(pt); if (!act.loop && e.actionLen() > 0) t *= act.ticks / e.actionLen(); lookTo *= .4f; }
            act.sample(t, a);
            mix(pose, a, 1, act.upper ? 1 - wm : 1);
        }
        if (fade < 1) { fade = Math.min(1, fade + dt / fadeLen); float f = 1 - fade * fade * (3 - 2 * fade); mix(pose, from, f, f); }
        System.arraycopy(pose, 0, last, 0, pose.length);

        // ---- flinch, look, lean into turns
        if (e.hurtTime > lastHurt && e.deathTime == 0) {
            var r = e.getRandom(); float p = 10 / Math.max(1, scale * rig.rest[head * 3 + 1] / 27);
            vp -= p * (.6f + r.nextFloat()); vy += p * 3 * (r.nextFloat() - .5f); vr += p * 2 * (r.nextFloat() - .5f);
        }
        lastHurt = e.hurtTime;
        for (float left = dt; left > 0; left -= .5f) {
            float h = Math.min(.5f, left);
            vp += (-.5f * fp - .45f * vp) * h; vy += (-.5f * fy - .45f * vy) * h; vr += (-.5f * fr - .45f * vr) * h;
            fp += vp * h; fy += vy * h; fr += vr * h;
        }
        look += (lookTo - look) * (1 - (float) Math.exp(-dt / 2.5f));
        float hy = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot) - yaw), -70, 70) * look, hx = Mth.clamp(Mth.lerp(pt, e.xRotO, e.getXRot()), -45, 45) * look;
        solve(-hy * D, hx * D, Mth.clamp(turn * speed * 5, -11, 11) * D);
        if (js.length > 0 && (dt > 0 || fresh)) jiggle((float) dx, (float) dy, (float) dz, s, c, dt);
    }

    /** a frozen frame of a clip, for bodies that are not entities. */
    void still(String clip, float t) { rig.clip(clip, 0).sample(t, pose); solve(0, 0, 0); }

    private static float smooth(float x, float a, float b) { float t = Mth.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }

    /** dst -> src by w; legs and pelvis by wl. */
    private void mix(float[] dst, float[] src, float w, float wl) {
        for (int i = 0; i < 3; i++) dst[i] += (src[i] - dst[i]) * wl;
        for (int n = 0, i = 3; i < dst.length; n++, i += 4) {
            float k = lower[n] ? wl : w;
            if (k <= 0) continue;
            float d = dst[i] * src[i] + dst[i + 1] * src[i + 1] + dst[i + 2] * src[i + 2] + dst[i + 3] * src[i + 3], q = d < 0 ? -k : k;
            for (int j = i; j < i + 4; j++) dst[j] = dst[j] * (1 - k) + src[j] * q;
        }
    }

    private final float[] m1 = new float[9], m2 = new float[9];

    private void solve(float yaw, float pitch, float bank) {
        float[] rest = rig.rest;
        for (int n = 0; n < rig.bones.length; n++) {
            int p = rig.parent[n], o = n * 12, q = 3 + n * 4;
            quat(pose[q], pose[q + 1], pose[q + 2], pose[q + 3], m1);
            if (p < 0) {
                euler(0, 0, bank, m2); mul(m2, 0, m1, g, o);
                for (int k = 0; k < 3; k++) g[o + 9 + k] = rest[n * 3 + k] + pose[k];
                continue;
            }
            int po = p * 12;
            if (n == spine) flinch(.25f); else if (n == chest) flinch(.55f); else if (n == head) flinch(1f);
            else if (jig[n] >= 0) { int j = jig[n] * 8; euler(js[j] * D, 0, js[j + 1] * D, m2); mul(m1, 0, m2, m1b, 0); System.arraycopy(m1b, 0, m1, 0, 9); }
            mul(g, po, m1, g, o);
            if (n == neck || n == head) {                           // look in body space: also right for creatures that go on all fours
                float w = n == neck ? .35f : .65f;
                euler(pitch * w, yaw * w, 0, m2); mul(m2, 0, copy(g, o), g, o);
            }
            float x = rest[n * 3] - rest[p * 3], y = rest[n * 3 + 1] - rest[p * 3 + 1], z = rest[n * 3 + 2] - rest[p * 3 + 2];
            for (int k = 0; k < 3; k++) g[o + 9 + k] = g[po + 9 + k] + g[po + k * 3] * x + g[po + k * 3 + 1] * y + g[po + k * 3 + 2] * z;
        }
    }
    private final float[] m1b = new float[9], tmp = new float[9];
    private void flinch(float w) { euler(fp * w * D, fy * w * D, fr * w * D, m2); mul(m1, 0, m2, m1b, 0); System.arraycopy(m1b, 0, m1, 0, 9); }
    private float[] copy(float[] s, int o) { System.arraycopy(s, o, tmp, 0, 9); return tmp; }

    /** dst = a(at ao) * b */
    private static void mul(float[] a, int ao, float[] b, float[] dst, int o) {
        for (int r = 0; r < 3; r++) {
            float x = a[ao + r * 3], y = a[ao + r * 3 + 1], z = a[ao + r * 3 + 2];
            for (int c = 0; c < 3; c++) dst[o + r * 3 + c] = x * b[c] + y * b[3 + c] + z * b[6 + c];
        }
    }
    private static void quat(float x, float y, float z, float w, float[] m) {
        float s = 2 / Math.max(1e-6f, x * x + y * y + z * z + w * w);
        m[0] = 1 - s * (y * y + z * z); m[1] = s * (x * y - z * w); m[2] = s * (x * z + y * w);
        m[3] = s * (x * y + z * w); m[4] = 1 - s * (x * x + z * z); m[5] = s * (y * z - x * w);
        m[6] = s * (x * z - y * w); m[7] = s * (y * z + x * w); m[8] = 1 - s * (x * x + y * y);
    }
    /** Ry * Rx * Rz */
    private static void euler(float x, float y, float z, float[] m) {
        float sx = Mth.sin(x), cx = Mth.cos(x), sy = Mth.sin(y), cy = Mth.cos(y), sz = Mth.sin(z), cz = Mth.cos(z);
        m[0] = cy * cz + sy * sx * sz; m[1] = -cy * sz + sy * sx * cz; m[2] = sy * cx;
        m[3] = cx * sz; m[4] = cx * cz; m[5] = -sx;
        m[6] = -sy * cz + cy * sx * sz; m[7] = sy * sz + cy * sx * cz; m[8] = cy * cx;
    }

    /** skirts, hair, bellies...: damped springs dragged behind by the motion of the bone itself. */
    private void jiggle(float dx, float dy, float dz, float s, float c, float dt) {
        float u = scale / 16;
        if (fresh) { for (int n = 0; n < jig.length; n++) if (jig[n] >= 0) System.arraycopy(g, n * 12 + 9, js, jig[n] * 8 + 4, 3); fresh = false; return; }
        for (int n = 0; n < jig.length; n++) {
            if (jig[n] < 0) continue;
            int j = jig[n] * 8, o = n * 12 + 9;
            float vx = (c * dx + s * dz + (g[o] - js[j + 4]) * u) / dt, vyy = (dy + (g[o + 1] - js[j + 5]) * u) / dt, vz = (-s * dx + c * dz + (g[o + 2] - js[j + 6]) * u) / dt, k = js[j + 7];
            js[j + 4] = g[o]; js[j + 5] = g[o + 1]; js[j + 6] = g[o + 2];
            float tp = Mth.clamp((vz + (Math.abs(k) < 100 ? vyy : -Math.abs(vyy) * .3f)) * k, -50, 50), tr = Mth.clamp(-vx * k, -40, 40);
            for (float left = dt; left > 0; left -= .5f) {
                float h = Math.min(.5f, left);
                js[j + 2] += ((tp - js[j]) * .42f - js[j + 2] * .34f) * h; js[j + 3] += ((tr - js[j + 1]) * .42f - js[j + 3] * .34f) * h;
                js[j] += js[j + 2] * h; js[j + 1] += js[j + 3] * h;
            }
        }
    }

    /** a point fixed to a bone (px offset from its joint) as a world offset from the entity's feet. */
    Vec3 point(int bone, float ox, float oy, float oz, float yaw) {
        int o = bone * 12;
        float[] v = new float[3];
        for (int k = 0; k < 3; k++) v[k] = (g[o + 9 + k] + g[o + k * 3] * ox + g[o + k * 3 + 1] * oy + g[o + k * 3 + 2] * oz) * scale / 16;
        float s = Mth.sin(yaw * D), c = Mth.cos(yaw * D);
        return new Vec3(c * v[0] - s * v[2], v[1], s * v[0] + c * v[2]);
    }
}
