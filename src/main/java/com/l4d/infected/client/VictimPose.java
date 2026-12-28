package com.l4d.infected.client;

import com.l4d.infected.L4D;
import com.l4d.infected.entity.*;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RenderLivingEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.ArrayDeque;
import java.util.Deque;

/** Bends whoever is being held: pinned flat under a hunter, carried and slammed by a charger, dragged by a smoker. Rendering only. */
@Mod.EventBusSubscriber(modid = L4D.ID, value = Dist.CLIENT)
public final class VictimPose {
    private static final Deque<LivingEntity> BENT = new ArrayDeque<>();

    /** LOWEST: whoever cancels the event did so already, so Post is sure to follow. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void pre(RenderLivingEvent.Pre<?, ?> ev) {
        LivingEntity v = ev.getEntity();
        Infected h = Infected.HELD.get(v.getId());
        if (h == null) return;
        if (h.isRemoved() || !h.isAlive() || h.level() != v.level() || h.heldId() != v.getId() || h.distanceToSqr(v) > 64 * 64) { Infected.HELD.remove(v.getId(), h); return; }
        float pt = ev.getPartialTick(), yaw = Mth.rotLerp(pt, h.yBodyRotO, h.yBodyRot), t = h.actionTime(pt), tall = v.getBbHeight();
        PoseStack ps = ev.getPoseStack();
        ps.pushPose();
        BENT.push(v);
        follow(ps, h, v, t, yaw, tall, pt);
        if (h instanceof HunterInfected && h.action() == HunterInfected.PIN) {
            float k = Mth.clamp(t / 4, 0, 1), jerk = t % HunterInfected.RAKE;
            lie(ps, v, yaw, 90 * k, tall, .16f, pt);
            if (jerk > HunterInfected.RAKE_HIT && jerk < HunterInfected.RAKE_HIT + 4) ps.mulPose(Axis.ZP.rotationDegrees(5 * Mth.sin(jerk * 3)));
        } else if (h instanceof ChargerInfected) {
            float a = switch (h.action()) { case ChargerInfected.CHARGE -> 38; case ChargerInfected.STUN -> 60; case ChargerInfected.POUND -> 90 - 45 * ChargerInfected.poundLift(t % ChargerInfected.POUND_PERIOD / ChargerInfected.POUND_PERIOD); default -> 0; };
            lie(ps, v, yaw, a, tall, .14f, pt);
        } else if (h instanceof SmokerInfected && h.action() == SmokerInfected.PULL) {   // heels dug in, hauled chest first
            ps.mulPose(Axis.YP.rotationDegrees(-yaw)); ps.mulPose(Axis.XP.rotationDegrees(-lean(t))); ps.mulPose(Axis.YP.rotationDegrees(yaw));
        } else if (h instanceof JockeyInfected) {
            ps.mulPose(Axis.ZP.rotationDegrees(7 * Mth.sin(t * .45f))); ps.mulPose(Axis.XP.rotationDegrees(4 * Mth.sin(t * .31f)));
        } else {                                                                        // choked, crushed in a fist: kicks and trembles
            ps.translate(0, tall * .5, 0); ps.mulPose(Axis.ZP.rotationDegrees(8 * Mth.sin(t * 1.1f))); ps.mulPose(Axis.XP.rotationDegrees(6 * Mth.sin(t * .8f + 1))); ps.translate(0, -tall * .5, 0);
        }
    }

    @SubscribeEvent
    public static void post(RenderLivingEvent.Post<?, ?> ev) { if (BENT.peek() == ev.getEntity()) { BENT.pop(); ev.getPoseStack().popPose(); } }

    @SubscribeEvent
    public static void leave(ClientPlayerNetworkEvent.LoggingOut ev) { Infected.HELD.clear(); }

    /** glues the victim to the hands that swing it: the synced position trails a fast arm by a few ticks. */
    private static void follow(PoseStack ps, Infected h, LivingEntity v, float t, float yaw, float tall, float pt) {
        if (!(h.anim instanceof AnimState s)) return;
        s.update(h, pt);                                                                // the victim may be drawn first: same frame twice is free
        Vec3 p;
        float w;
        if (h instanceof ChargerInfected && h.action() == ChargerInfected.POUND) {
            p = s.point(s.rig.bone("fing_r"), 0, 0, 0, yaw).add(Vec3.directionFromRotation(0, yaw).scale(.45)).subtract(0, .15, 0);
            w = Mth.clamp(t / 5, 0, 1);
        } else if (h instanceof MeatWallInfected && h.action() == MeatWallInfected.GRAB) {
            p = s.point(s.rig.bone("fing_l"), 0, 0, 0, yaw).add(s.point(s.rig.bone("fing_r"), 0, 0, 0, yaw)).scale(.5).subtract(0, tall * .55, 0);
            w = Mth.clamp((t - 8) / 4, 0, 1) * Mth.clamp(59 - t, 0, 1);
        } else return;
        Vec3 d = p.add(at(h, pt)).subtract(at(v, pt));
        if (w > 0 && d.lengthSqr() < 36) ps.translate(d.x * w, Math.max(d.y, h.getY() - v.getY()) * w, d.z * w);
    }
    private static Vec3 at(LivingEntity e, float pt) { return new Vec3(Mth.lerp(pt, e.xo, e.getX()), Mth.lerp(pt, e.yo, e.getY()), Mth.lerp(pt, e.zo, e.getZ())); }

    static float lean(float t) { return Math.min(22, t * 4) - 5 * Mth.sin(t * .5f); }

    /** tips the victim onto its back, head away from the attacker, centred on where it stands. */
    private static void lie(PoseStack ps, LivingEntity v, float yaw, float angle, float tall, float lift, float pt) {
        float k = angle / 90, r = yaw * Mth.DEG_TO_RAD;
        ps.translate(Mth.sin(r) * tall * .5f * k, lift * k, -Mth.cos(r) * tall * .5f * k);
        ps.mulPose(Axis.YP.rotationDegrees(-yaw - 180)); ps.mulPose(Axis.XP.rotationDegrees(-angle)); ps.mulPose(Axis.YP.rotationDegrees(Mth.rotLerp(pt, v.yBodyRotO, v.yBodyRot)));
    }
}
