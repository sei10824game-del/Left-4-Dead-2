package com.l4d.infected.client;

import com.l4d.infected.entity.Infected;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/** Skins the current {@link AnimState} on the CPU and writes plain quads, so every renderer replacement (Embeddium, shaders ...) can take it. */
public class InfectedModel<T extends Infected> extends EntityModel<T> {
    private final Rig[] rigs;            // one per variant
    private final float scale;
    private T ent;
    AnimState state;
    private int lod;

    // render thread only: scratch buffers shared by every model
    private static float[] bm = new float[0], v = new float[0];
    private static long frame;
    private static int drawn, crowd;

    InfectedModel(Rig[] rigs, float scale) { super(RenderType::entityCutout); this.rigs = rigs; this.scale = scale; }

    static AnimState state(Infected e, Rig rig, float scale) {
        if (e.anim instanceof AnimState s && s.rig == rig) return s;
        AnimState s = new AnimState(rig, scale);
        e.anim = s;
        return s;
    }

    @Override
    public void setupAnim(T e, float limbSwing, float limbAmount, float age, float headYaw, float headPitch) {
        ent = e;
        state = state(e, rigs[Math.floorMod(e.variant(), rigs.length)], scale);
        float pt = age - e.tickCount;
        state.update(e, pt);
        long f = e.level().getGameTime() << 20 ^ Float.floatToIntBits(pt);
        if (f != frame) { frame = f; crowd = drawn; drawn = 0; }
        drawn++;
        double d = Math.sqrt(Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(e.getX(), e.getY() + e.getBbHeight() * .5, e.getZ()));
        d = d / Math.max(1, e.getBbHeight() / 2) * Math.max(1, crowd / 45.0);     // big ones keep their detail longer, hordes drop it sooner
        lod = d < 12 ? 0 : d < 26 ? 1 : 2;
    }

    @Override
    public void renderToBuffer(PoseStack ps, VertexConsumer vc, int light, int overlay, float r, float g, float b, float a) {
        if (state == null) return;
        if (ent.deathTime > 6) overlay = OverlayTexture.NO_OVERLAY;               // a corpse does not stay red
        emit(state.rig, state.g, lod, 0, ps.last(), vc, light, overlay, r, g, b, a);
    }

    boolean glows() { return state != null && state.rig.quads[3].length > 0 && ent.deathTime < 10; }
    void glow(PoseStack ps, VertexConsumer vc) {
        float k = ent.deathTime > 0 ? 1 - ent.deathTime / 10f : .88f + .12f * Mth.sin((ent.tickCount + ent.getId() * 5) * .21f);
        emit(state.rig, state.g, 3, lod == 0 ? .02f : .22f, ps.last(), vc, 0xF000F0, OverlayTexture.NO_OVERLAY, k, k, k, 1);
    }

    /** bones == null: rest pose. push moves the surface outwards (px) so an overlay does not fight with a coarser mesh below it. */
    static void emit(Rig rig, float[] bones, int list, float push, PoseStack.Pose p, VertexConsumer vc, int light, int overlay, float r, float g, float b, float a) {
        int nb = rig.bones.length;
        if (bm.length < nb * 21) bm = new float[nb * 21];
        if (v.length < rig.verts * 6) v = new float[rig.verts * 6];
        Matrix4f m = p.pose(); Matrix3f n = p.normal();
        float m00 = m.m00() / 16, m01 = m.m10() / -16, m02 = m.m20() / -16, m10 = m.m01() / 16, m11 = m.m11() / -16, m12 = m.m21() / -16, m20 = m.m02() / 16, m21 = m.m12() / -16, m22 = m.m22() / -16;
        float t0 = m.m30() + m.m10() * 1.501f, t1 = m.m31() + m.m11() * 1.501f, t2 = m.m32() + m.m12() * 1.501f;
        for (int i = 0; i < nb; i++) {
            int o = i * 21, q = i * 12;
            float x = rig.rest[i * 3], y = rig.rest[i * 3 + 1], z = rig.rest[i * 3 + 2], tx = 0, ty = 0, tz = 0;
            for (int c = 0; c < 3; c++) {
                float r0 = bones == null ? c == 0 ? 1 : 0 : bones[q + c], r1 = bones == null ? c == 1 ? 1 : 0 : bones[q + 3 + c], r2 = bones == null ? c == 2 ? 1 : 0 : bones[q + 6 + c], h = c == 0 ? x : c == 1 ? y : z;
                bm[o + c] = m00 * r0 + m01 * r1 + m02 * r2; bm[o + 3 + c] = m10 * r0 + m11 * r1 + m12 * r2; bm[o + 6 + c] = m20 * r0 + m21 * r1 + m22 * r2;
                bm[o + 12 + c] = n.m00() * r0 - n.m10() * r1 - n.m20() * r2; bm[o + 15 + c] = n.m01() * r0 - n.m11() * r1 - n.m21() * r2; bm[o + 18 + c] = n.m02() * r0 - n.m12() * r1 - n.m22() * r2;
                tx -= r0 * h; ty -= r1 * h; tz -= r2 * h;
            }
            if (bones != null) { tx += bones[q + 9]; ty += bones[q + 10]; tz += bones[q + 11]; } else { tx += x; ty += y; tz += z; }
            bm[o + 9] = m00 * tx + m01 * ty + m02 * tz + t0; bm[o + 10] = m10 * tx + m11 * ty + m12 * tz + t1; bm[o + 11] = m20 * tx + m21 * ty + m22 * tz + t2;
        }
        float[] P = rig.pos, N = rig.nor, W = rig.weight;
        for (int i : rig.used[list]) {
            float nx = N[i * 3], ny = N[i * 3 + 1], nz = N[i * 3 + 2], x = P[i * 3] + nx * push, y = P[i * 3 + 1] + ny * push, z = P[i * 3 + 2] + nz * push, ox = 0, oy = 0, oz = 0, qx = 0, qy = 0, qz = 0;
            for (int k = i * 4; k < i * 4 + 4; k++) {
                float w = W[k];
                if (w == 0) break;                                                // sorted by weight
                int o = rig.bone[k] * 21;
                ox += w * (bm[o] * x + bm[o + 1] * y + bm[o + 2] * z + bm[o + 9]); oy += w * (bm[o + 3] * x + bm[o + 4] * y + bm[o + 5] * z + bm[o + 10]); oz += w * (bm[o + 6] * x + bm[o + 7] * y + bm[o + 8] * z + bm[o + 11]);
                qx += w * (bm[o + 12] * nx + bm[o + 13] * ny + bm[o + 14] * nz); qy += w * (bm[o + 15] * nx + bm[o + 16] * ny + bm[o + 17] * nz); qz += w * (bm[o + 18] * nx + bm[o + 19] * ny + bm[o + 20] * nz);
            }
            float l = Mth.invSqrt(qx * qx + qy * qy + qz * qz + 1e-9f);
            int o = i * 6;
            v[o] = ox; v[o + 1] = oy; v[o + 2] = oz; v[o + 3] = qx * l; v[o + 4] = qy * l; v[o + 5] = qz * l;
        }
        for (int i : rig.quads[list]) {
            int o = i * 6;
            vc.vertex(v[o], v[o + 1], v[o + 2], r, g, b, a, rig.uv[i * 2], rig.uv[i * 2 + 1], overlay, light, v[o + 3], v[o + 4], v[o + 5]);
        }
    }
}
