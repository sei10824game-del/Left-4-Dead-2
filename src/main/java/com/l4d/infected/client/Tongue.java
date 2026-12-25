package com.l4d.infected.client;

import com.l4d.infected.L4D;
import com.l4d.infected.entity.SmokerInfected;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.List;

/** The smoker's tongue: a wet tube from its mouth to the victim, with a coil around the victim's chest once it holds. */
final class Tongue {
    private static final ResourceLocation TEX = new ResourceLocation(L4D.ID, "textures/entity/tongue.png");
    private static final int SIDES = 6;

    static void render(SmokerInfected e, AnimState s, float body, float pt, PoseStack ps, MultiBufferSource buf, int light) {
        Entity v = e.victim();
        int id = e.action();
        if (v == null || id < SmokerInfected.TONGUE || id == SmokerInfected.RECOIL) return;
        float t = e.actionTime(pt), hit = SmokerInfected.TONGUE_HIT;
        float out = id == SmokerInfected.TONGUE ? Mth.clamp((t - hit + 3) / 3, 0, 1) : id == SmokerInfected.RETRACT ? 1 - Mth.clamp(t / 6, 0, 1) : 1;
        if (out <= 0) return;
        Vec3 a = s.point(s.rig.bone("jaw"), 0, -.2f, 2.6f, body), me = new Vec3(Mth.lerp(pt, e.xo, e.getX()), Mth.lerp(pt, e.yo, e.getY()), Mth.lerp(pt, e.zo, e.getZ()));
        Vec3 b = new Vec3(Mth.lerp(pt, v.xo, v.getX()), Mth.lerp(pt, v.yo, v.getY()) + v.getBbHeight() * .72, Mth.lerp(pt, v.zo, v.getZ())).subtract(me);
        boolean holds = id == SmokerInfected.PULL || id == SmokerInfected.CHOKE;
        if (id == SmokerInfected.PULL) {                                           // VictimPose tips it over: the coil goes along
            float lean = VictimPose.lean(t) * Mth.DEG_TO_RAD, h = v.getBbHeight() * .72f;
            b = b.add(b.multiply(-1, 0, -1).normalize().scale(h * Mth.sin(lean))).add(0, h * (Mth.cos(lean) - 1), 0);
        }
        double rad = v.getBbWidth() * .5 + .07, len = b.subtract(a).length();
        Vec3 to = b.subtract(a).normalize(), side = new Vec3(-to.z, 0, to.x);
        List<Vec3> path = new ArrayList<>();
        int n = (int) Mth.clamp(len * 3, 8, 40);
        Vec3 end = holds ? b.add(side.scale(rad)) : a.add(b.subtract(a).scale(out));
        float time = e.tickCount + pt;
        double slack = holds ? .03 : .16 * (1 - out) + .05;
        for (int i = 0; i <= n; i++) {
            double u = i / (double) n, w = Math.sin(Math.PI * u);
            path.add(a.lerp(end, u).add(side.scale(Math.sin(u * 9 - time * 1.4) * slack * w)).add(0, (-.05 * len * (holds ? .25 : .6) + Math.sin(u * 7 - time * 1.1) * slack) * w, 0));
        }
        if (holds) for (int i = 1; i <= 44; i++) {                                 // two and a half turns around the chest, sliding tighter
            double u = i / 44., ang = u * Math.PI * 5, r = rad * (1 + .05 * Math.sin(time * .6 + u * 9));
            path.add(b.add(side.scale(Math.cos(ang) * r)).add(to.scale(Math.sin(ang) * r)).add(0, -.34 * u + .1, 0));
        }
        VertexConsumer vc = buf.getBuffer(RenderType.entityCutoutNoCull(TEX));
        Matrix4f m = ps.last().pose(); Matrix3f nm = ps.last().normal();
        Vec3 up = new Vec3(0, 1, 0);
        float dist = 0;
        Vec3[] p0 = null, n0 = null;
        for (int i = 0; i < path.size(); i++) {
            Vec3 c = path.get(i), d = (i + 1 < path.size() ? path.get(i + 1) : c).subtract(i > 0 ? path.get(i - 1) : c).normalize(), x = d.cross(up);
            x = x.lengthSqr() < 1e-4 ? side : x.normalize();
            Vec3 y = x.cross(d);
            float u = i / (float) (path.size() - 1), prev = dist;
            if (i > 0) dist += (float) c.distanceTo(path.get(i - 1));
            double r = Mth.lerp(u, .075, .042) * (1 + .22 * Math.max(0, Math.sin(dist * 5 + time * .9))) * (i == path.size() - 1 ? .2 : 1);   // swallowing bulges travel to the mouth
            Vec3[] p1 = new Vec3[SIDES], n1 = new Vec3[SIDES];
            for (int k = 0; k < SIDES; k++) { double q = Math.PI * 2 * k / SIDES; n1[k] = x.scale(Math.cos(q)).add(y.scale(Math.sin(q))); p1[k] = c.add(n1[k].scale(r)); }
            if (p0 != null) for (int k = 0; k < SIDES; k++) {
                int l = (k + 1) % SIDES;
                float u0 = k / (float) SIDES, u1 = (k + 1) / (float) SIDES;
                put(vc, m, nm, p0[k], n0[k], u0, prev, light); put(vc, m, nm, p0[l], n0[l], u1, prev, light); put(vc, m, nm, p1[l], n1[l], u1, dist, light); put(vc, m, nm, p1[k], n1[k], u0, dist, light);
            }
            p0 = p1; n0 = n1;
        }
    }

    private static void put(VertexConsumer vc, Matrix4f m, Matrix3f nm, Vec3 p, Vec3 n, float u, float v, int light) {
        vc.vertex(m, (float) p.x, (float) p.y, (float) p.z).color(255, 255, 255, 255).uv(u, v).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light).normal(nm, (float) n.x, (float) n.y, (float) n.z).endVertex();
    }
}
