package com.l4d.infected.client;

import com.l4d.infected.L4D;
import com.l4d.infected.entity.Infected;
import com.l4d.infected.entity.MeatWallInfected;
import com.l4d.infected.entity.SmokerInfected;
import com.l4d.infected.entity.TankInfected;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** Mesh, texture and glow map are found by name: NAME, or NAME_0 .. NAME_(variants-1). */
public class InfectedRenderer<T extends Infected> extends MobRenderer<T, InfectedModel<T>> {
    private final ResourceLocation[] tex;
    private final float scale;
    private final AnimState[] torn;     // meat wall: the bodies it drags out of itself

    public InfectedRenderer(EntityRendererProvider.Context c, String name, float shadow, float scale, int variants) {
        super(c, new InfectedModel<>(rigs(c, name, variants), scale), shadow);
        this.scale = scale;
        torn = new AnimState[name.equals("meatwall") ? 3 : 0];
        for (int i = 0; i < torn.length; i++) (torn[i] = new AnimState(new Rig(c.getResourceManager(), "common_" + (i * 3 + 1)), 1)).still("fall", 3 + i * 4);
        tex = new ResourceLocation[Math.max(1, variants)];
        ResourceLocation[] glow = new ResourceLocation[tex.length];
        for (int i = 0; i < tex.length; i++) {
            String n = "textures/entity/" + name + (variants > 0 ? "_" + i : "");
            tex[i] = new ResourceLocation(L4D.ID, n + ".png");
            glow[i] = new ResourceLocation(L4D.ID, n + "_glow.png");
        }
        addLayer(new RenderLayer<>(this) {
            @Override
            public void render(PoseStack ps, MultiBufferSource b, int light, T e, float ls, float la, float pt, float age, float yaw, float pitch) {
                if (!e.isInvisible() && getParentModel().glows()) getParentModel().glow(ps, b.getBuffer(RenderType.eyes(glow[Math.floorMod(e.variant(), glow.length)])));
            }
        });
    }

    private static Rig[] rigs(EntityRendererProvider.Context c, String name, int variants) {
        Rig[] r = new Rig[Math.max(1, variants)];
        for (int i = 0; i < r.length; i++) r[i] = new Rig(c.getResourceManager(), name + (variants > 0 ? "_" + i : ""));
        return r;
    }

    @Override public ResourceLocation getTextureLocation(T e) { return tex[Math.floorMod(e.variant(), tex.length)]; }
    @Override protected void scale(T e, PoseStack ps, float pt) { ps.scale(scale, scale, scale); }
    @Override protected float getFlipDegrees(T e) { return 0; }                    // the death clips do the falling
    @Override public boolean shouldRender(T e, Frustum f, double x, double y, double z) { return super.shouldRender(e, f, x, y, z) || e.heldId() >= 0 && e.distanceToSqr(x, y, z) < 64 * 64; }

    @Override
    public void render(T e, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int light) {
        super.render(e, yaw, pt, ps, buf, light);
        AnimState s = model.state;
        if (s == null || !e.isAlive()) return;
        float body = Mth.rotLerp(pt, e.yBodyRotO, e.yBodyRot);
        if (e instanceof SmokerInfected k) Tongue.render(k, s, body, pt, ps, buf, light);
        if (torn.length > 0 && e.action() == MeatWallInfected.PULL) {
            float t = e.actionTime(pt);
            int i = t > 9 && t < 24 ? 0 : t > 34 && t < 40 ? 1 : t > 49 && t < 56 ? 2 : -1;   // hand comes out of the gut .. throw
            if (i >= 0) {
                Vec3 h = s.point(s.rig.bone("fing_r"), 0, -1, 0, body);
                ps.pushPose();
                ps.translate(h.x, h.y, h.z);                                       // dangles by the neck
                ps.mulPose(Axis.YP.rotationDegrees(180 - body + 40 * i));
                ps.mulPose(Axis.XP.rotationDegrees(25 * Mth.sin(t * .8f)));
                ps.scale(-1, -1, 1);
                InfectedModel.emit(torn[i].rig, torn[i].g, 0, 0, ps.last(), buf.getBuffer(RenderType.entityCutout(new ResourceLocation(L4D.ID, "textures/entity/" + torn[i].rig.name + ".png"))), light, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
                ps.popPose();
            }
        }
        if (e instanceof TankInfected && e.action() == TankInfected.THROW) {
            float t = e.actionTime(pt);
            if (t > 9 && t < TankInfected.THROW_REL + 1.5f) {                             // the boulder it just ripped out of the ground
                Vec3 p = s.point(s.rig.bone("fing_l"), -1, -1.5f, 0, body).add(s.point(s.rig.bone("fing_r"), 1, -1.5f, 0, body)).scale(.5);
                ps.pushPose();
                ps.translate(p.x, Math.max(p.y, .45 * Math.min(1, (t - 9) / 5) - .2), p.z);
                TankRockRenderer.rock(ps, buf, light, e.getId() * 47, t * 1.5f);
                ps.popPose();
            }
        }
    }
}
