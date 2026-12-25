package com.l4d.infected.client;

import com.l4d.infected.L4D;
import com.l4d.infected.entity.AcidPool;
import com.l4d.infected.entity.AcidSpit;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/** Glowing acid visuals: a wobbling clot for {@link AcidSpit}, a swirling puddle draped over the ground for {@link AcidPool}. */
public abstract class AcidRenderer<T extends Entity> extends EntityRenderer<T> {
    static final ResourceLocation SPIT = new ResourceLocation(L4D.ID, "textures/entity/glob.png"), GLOW = new ResourceLocation(L4D.ID, "textures/entity/glob_glow.png");
    static final ResourceLocation POOL = new ResourceLocation(L4D.ID, "textures/entity/acid_pool.png");

    protected AcidRenderer(EntityRendererProvider.Context c) { super(c); }

    public static class Spit extends AcidRenderer<AcidSpit> {
        private final Rig rig;
        public Spit(EntityRendererProvider.Context c) { super(c); rig = new Rig(c.getResourceManager(), "glob"); }
        @Override public ResourceLocation getTextureLocation(AcidSpit e) { return SPIT; }
        @Override
        public void render(AcidSpit e, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int light) {
            float age = e.tickCount + pt, w = 0.16f * Mth.sin(age * 1.3f);
            ps.pushPose();
            ps.translate(0, 0.2, 0);
            ps.mulPose(Axis.YP.rotationDegrees(Mth.lerp(pt, e.yRotO, e.getYRot())));       // droplets trail behind the flight
            ps.mulPose(Axis.XP.rotationDegrees(-Mth.lerp(pt, e.xRotO, e.getXRot())));
            ps.mulPose(Axis.ZP.rotationDegrees(age * 25));
            ps.scale(1 - w, 1 + w, 1.15f + w); // jelly wobble
            ps.translate(0, -1.501, 0);
            InfectedModel.emit(rig, null, 0, 0, ps.last(), buf.getBuffer(RenderType.entityCutout(SPIT)), LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
            InfectedModel.emit(rig, null, 3, .05f, ps.last(), buf.getBuffer(RenderType.eyes(GLOW)), LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
            ps.popPose();
            super.render(e, yaw, pt, ps, buf, light);
        }
    }

    public static class Pool extends AcidRenderer<AcidPool> {
        public Pool(EntityRendererProvider.Context c) { super(c); }
        @Override public ResourceLocation getTextureLocation(AcidPool e) { return POOL; }
        @Override
        public void render(AcidPool e, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int light) {
            float age = e.tickCount + pt, r = e.radius();
            float a = 0.9f * Math.min(1, age / 6) * Math.max(0, Math.min(1, (e.life() - age) / 25));
            float spread = 0.55f + 0.45f * (1 - (float) Math.pow(1 - Math.min(1, age / 10), 3));
            VertexConsumer vc = buf.getBuffer(RenderType.entityTranslucentEmissive(POOL));
            // draped over the ground like a shadow: one patch per block column, following steps and slabs
            double x = Mth.lerp(pt, e.xo, e.getX()), y = Mth.lerp(pt, e.yo, e.getY()), z = Mth.lerp(pt, e.zo, e.getZ());
            float R = r * spread, churn = 0.72f + 0.05f * Mth.sin(age * 0.2f);
            for (int bx = Mth.floor(x - R); bx <= Mth.floor(x + R); bx++) for (int bz = Mth.floor(z - R); bz <= Mth.floor(z + R); bz++) {
                float x0 = (float) Math.max(bx - x, -R), x1 = (float) Math.min(bx + 1 - x, R), z0 = (float) Math.max(bz - z, -R), z1 = (float) Math.min(bz + 1 - z, R);
                float h = ground(e, bx, bz, y);
                if (Float.isNaN(h)) continue;
                patch(ps, vc, x0, x1, z0, z1, (float) (h - y) + 0.02f, R, age * 0.8f, a);
                patch(ps, vc, Math.max(x0, -R * churn), Math.min(x1, R * churn), Math.max(z0, -R * churn), Math.min(z1, R * churn), (float) (h - y) + 0.03f, R * churn, -age * 2.1f + 70, a * 0.6f);   // churning inner layer
            }
            super.render(e, yaw, pt, ps, buf, light);
        }

        /** top of the block the acid lies on in this column, NaN when there is none within reach. */
        private static float ground(AcidPool e, int bx, int bz, double y) {
            for (int by = Mth.floor(y + 0.6); by >= Mth.floor(y) - 2; by--) {
                BlockPos p = new BlockPos(bx, by, bz);
                VoxelShape s = e.level().getBlockState(p).getCollisionShape(e.level(), p);
                if (s.isEmpty()) continue;
                double top = by + s.max(Direction.Axis.Y);
                return top > y + 1.1 ? Float.NaN : (float) top;
            }
            return Float.NaN;
        }
        private static void patch(PoseStack ps, VertexConsumer vc, float x0, float x1, float z0, float z1, float y, float r, float deg, float a) {
            Matrix4f m = ps.last().pose(); Matrix3f n = ps.last().normal();
            float s = Mth.sin(deg * Mth.DEG_TO_RAD) / r / 2.8285f, c = Mth.cos(deg * Mth.DEG_TO_RAD) / r / 2.8285f;
            if (x0 >= x1 || z0 >= z1) return;
            for (int i = 0; i < 4; i++) {
                float x = i < 2 ? x0 : x1, z = i == 0 || i == 3 ? z0 : z1, u = 0.5f + c * x - s * z, v = 0.5f + s * x + c * z;
                vc.vertex(m, x, y, z).color(1f, 1f, 1f, a).uv(u, v).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(LightTexture.FULL_BRIGHT).normal(n, 0, 1, 0).endVertex();
            }
        }
    }
}
