package com.l4d.infected.client;

import com.l4d.infected.L4D;
import com.l4d.infected.entity.TankRock;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;

/** The torn-up boulder, in the tank's hands and in flight. */
public class TankRockRenderer extends EntityRenderer<TankRock> {
    private static final ResourceLocation TEX = new ResourceLocation(L4D.ID, "textures/entity/rock.png");
    private static Rig rig;

    public TankRockRenderer(EntityRendererProvider.Context c) { super(c); rig = new Rig(c.getResourceManager(), "rock"); shadowRadius = 0.6f; }

    /** centred on the current origin. */
    static void rock(PoseStack ps, MultiBufferSource buf, int light, float yaw, float spin) {
        if (rig == null) return;
        ps.pushPose();
        ps.mulPose(Axis.YP.rotationDegrees(yaw));
        ps.mulPose(Axis.XP.rotationDegrees(spin));
        ps.mulPose(Axis.ZP.rotationDegrees(spin * 0.37f));
        ps.scale(1.3f, 1.3f, 1.3f);
        ps.translate(0, -1.501, 0);                              // emit() works in entity model space
        InfectedModel.emit(rig, null, 0, 0, ps.last(), buf.getBuffer(RenderType.entityCutout(TEX)), light, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
        ps.popPose();
    }

    @Override
    public void render(TankRock e, float yaw, float pt, PoseStack ps, MultiBufferSource buf, int light) {
        ps.pushPose();
        ps.translate(0, 0.65, 0);
        rock(ps, buf, light, e.getId() * 47 % 360, (e.tickCount + pt) * 18f);
        ps.popPose();
        super.render(e, yaw, pt, ps, buf, light);
    }

    @Override public ResourceLocation getTextureLocation(TankRock e) { return TEX; }
}
