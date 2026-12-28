package com.l4d.infected.entity;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

import java.util.EnumSet;

/**
 * Base of every infected.
 * <p>Animation contract: server calls {@link #startAction(int, int)}; the id + length are synced, and both sides
 * count {@link #actionTick}. Models read {@link #action()} and {@link #actionTime(float)} /
 * {@link #actionProgress(float)} so the swing visible on screen IS the swing that deals damage
 * ({@link #onActionTick} fires the hit on a specific frame).
 */
public abstract class Infected extends Monster {
    public static final int NONE = 0, CLAW = 1; // subclasses use 2+
    static final EntityDataAccessor<Integer> ACTION = SynchedEntityData.defineId(Infected.class, EntityDataSerializers.INT);
    static final EntityDataAccessor<Integer> ACTION_LEN = SynchedEntityData.defineId(Infected.class, EntityDataSerializers.INT);
    static final EntityDataAccessor<Boolean> ALT = SynchedEntityData.defineId(Infected.class, EntityDataSerializers.BOOLEAN);
    static final EntityDataAccessor<Integer> VARIANT = SynchedEntityData.defineId(Infected.class, EntityDataSerializers.INT);
    /** entity id of whoever we hold / pin / drag, -1 = nobody. */
    static final EntityDataAccessor<Integer> VICTIM = SynchedEntityData.defineId(Infected.class, EntityDataSerializers.INT);
    /** client: victim id -> its captor, so the victim's renderer can bend it. */
    public static final java.util.Map<Integer, Infected> HELD = new java.util.HashMap<>();

    public int actionTick;
    /** tickCount at which the action began: tells two identical actions in a row apart. */
    public int actionStart;
    /** client: the renderer's animation player. */
    public Object anim;
    protected int clawCooldown;

    protected Infected(EntityType<? extends Infected> t, Level l) {
        super(t, l);
        xpReward = 10;
        if (getNavigation() instanceof GroundPathNavigation g) g.setCanOpenDoors(true);
    }

    public static AttributeSupplier.Builder baseAttrs(double hp, double dmg, double speed) {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, hp).add(Attributes.ATTACK_DAMAGE, dmg)
                .add(Attributes.MOVEMENT_SPEED, speed).add(Attributes.FOLLOW_RANGE, 40).add(Attributes.KNOCKBACK_RESISTANCE, 0.1)
                .add(Attributes.ATTACK_KNOCKBACK, 0.4);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(ACTION, 0);
        entityData.define(ACTION_LEN, 0);
        entityData.define(ALT, false);
        entityData.define(VARIANT, 0);
        entityData.define(VICTIM, -1);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (key == ACTION) { actionTick = 0; actionStart = tickCount; }
    }

    // ---------- action API ----------
    public int action() { return entityData.get(ACTION); }
    public int actionLen() { return entityData.get(ACTION_LEN); }
    /** true when the claw uses the left hand. */
    public boolean alt() { return entityData.get(ALT); }
    public int variant() { return entityData.get(VARIANT); }
    public void setVariant(int v) { entityData.set(VARIANT, v); }
    public int heldId() { return entityData.get(VICTIM); }
    void setVictim(int id) { entityData.set(VICTIM, id); }
    // ---------- what the animation player asks ----------
    /** clip played while standing still. */
    public String idleClip() { return "idle"; }
    /** 0..1: how much the head follows the look direction. */
    public float lookWeight() { return 1; }
    /** alt() names the hand of this action (otherwise the mirrored clip is picked at random). */
    public boolean altPicksHand(int id) { return id == CLAW; }
    @Override public net.minecraft.world.phys.AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(getBbWidth() + 0.5); }

    /** Vanilla drops the rest of a position lerp when a rotation-only packet follows (it passes our current position): mobs that stop dead after a leap would stay short of the real spot. */
    @Override
    public void lerpTo(double x, double y, double z, float yaw, float pitch, int steps, boolean teleport) {
        boolean turnOnly = lerpSteps > 0 && x == getX() && y == getY() && z == getZ();
        super.lerpTo(turnOnly ? lerpX : x, turnOnly ? lerpY : y, turnOnly ? lerpZ : z, yaw, pitch, steps, teleport);
    }

    /** ticks since the action began (smooth). */
    public float actionTime(float pt) { return actionTick + pt; }
    /** 0..1 over the action length (clamped; 0 when len unlimited). */
    public float actionProgress(float pt) {
        int len = actionLen();
        return len <= 0 ? 0 : Math.min(1f, (actionTick + pt) / len);
    }

    /** len <= 0: open ended, ends via {@link #endAction()}. */
    public void startAction(int id, int len) {
        entityData.set(ACTION_LEN, len);
        if (action() == id) entityData.set(ACTION, 0); // force a sync edge for repeated actions
        entityData.set(ACTION, id);
        actionTick = 0;
    }
    public void endAction() { if (action() != NONE) { entityData.set(ACTION, NONE); actionTick = 0; } }
    public boolean busy() { return action() != NONE; }

    /** server: called every tick of an action BEFORE actionTick increments. */
    protected void onActionTick(int id, int t) {
        if (id == CLAW) {
            int len = actionLen();
            if (t == len * 5 / 12) hitTarget(1f);
        }
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide && heldId() >= 0) HELD.put(heldId(), this);
        if (clawCooldown > 0) clawCooldown--;
        int a = action();
        if (a != NONE) {
            if (!level().isClientSide) {
                onActionTick(a, actionTick);
                int len = actionLen();
                if (len > 0 && actionTick >= len) { endAction(); return; }
            }
            actionTick++;
        }
    }

    // ---------- death: the body falls (clip), lies there for a moment, then goes up in smoke ----------
    protected int corpseTicks() { return 46; }
    @Override
    protected void tickDeath() {
        if (++deathTime >= corpseTicks() && !level().isClientSide && !isRemoved()) { level().broadcastEntityEvent(this, (byte) 60); remove(RemovalReason.KILLED); }
    }
    @Override
    public void die(DamageSource s) { super.die(s); if (!level().isClientSide && isDeadOrDying()) { endAction(); setVictim(-1); } }

    // ---------- combat helpers ----------
    public double reach() { return 2.0 + getBbWidth() * 0.5; }
    /** eye height as a part of the hitbox height (measured: tools/sculpt/sizes.py). A constant per class: asked for before the constructor runs. */
    protected float eyeAt() { return 0.88f; }
    @Override protected float getStandingEyeHeight(net.minecraft.world.entity.Pose p, net.minecraft.world.entity.EntityDimensions d) { return d.height * eyeAt(); }

    public boolean inReach(LivingEntity t) {
        return distanceToSqr(t.getX(), t.getY(), t.getZ()) <= Math.pow(reach() + t.getBbWidth() * 0.5, 2)
                && Math.abs(getY() - t.getY()) < 2.2 + t.getBbHeight() * 0.5;
    }

    /** Standard melee hit used at the strike frame; returns true on damage. */
    public boolean hitTarget(float mult) {
        LivingEntity t = getTarget();
        if (t == null || !t.isAlive() || !inReach(t)) return false;
        float dmg = (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * mult;
        boolean ok = t.hurt(damageSources().mobAttack(this), dmg);
        if (ok) {
            double kb = getAttributeValue(Attributes.ATTACK_KNOCKBACK) * mult;
            t.knockback(kb, Math.sin(getYRot() * Math.PI / 180), -Math.cos(getYRot() * Math.PI / 180));
            onHitEffect(t);
        }
        return ok;
    }
    protected void onHitEffect(LivingEntity t) {}

    /** infected never harm / target each other. */
    public static boolean isEnemy(LivingEntity e) {
        return !(e instanceof Infected) && e.isAlive() && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    @Override
    public boolean canAttack(LivingEntity e) { return !(e instanceof Infected) && super.canAttack(e); }

    @Override
    public boolean hurt(DamageSource s, float a) {
        if (s.getEntity() instanceof Infected) return false;
        return super.hurt(s, a);
    }

    private boolean called;     // true while a caller hands us its target: the called never call others in turn
    private int nextCall;

    @Override
    public void setTarget(LivingEntity t) {
        LivingEntity old = getTarget();
        super.setTarget(t);
        // getTarget() != t: another mod vetoed or replaced the target, so there is nothing to shout about
        if (t == null || old == t || called || getTarget() != t || level().isClientSide || !alertsHorde() || tickCount < nextCall) return;
        nextCall = tickCount + 40;
        callHorde(t, 18, 8, 0.8f);
    }
    protected boolean alertsHorde() { return true; }

    /** horde instinct: idle infected in range join the hunt. One hop only - letting the called call on overflowed the stack in packed hordes. */
    protected void callHorde(LivingEntity t, double range, double height, float chance) {
        for (Infected i : level().getEntitiesOfClass(Infected.class, getBoundingBox().inflate(range, height, range), i -> i != this && i.getTarget() == null))
            if (random.nextFloat() < chance) i.answerCall(t);
    }
    /** take a target from someone else without passing it on. */
    protected void answerCall(LivingEntity t) {
        if (this instanceof WitchInfected || !isAlive()) return;
        called = true;
        try { setTarget(t); } finally { called = false; }
    }

    // ---------- target switching ----------
    /** Re-picks the target so a far-off victim never keeps us busy while something else is chewing on us. */
    @Override
    public void aiStep() {
        super.aiStep();
        if (!level().isClientSide && tickCount % 5 == 0 && !(this instanceof WitchInfected) && (!busy() || action() == CLAW)) retarget();
    }

    private void retarget() {
        LivingEntity t = getTarget(), atk = getLastHurtByMob();
        double dt = t == null ? Double.MAX_VALUE : distanceToSqr(t);
        if (atk != null && atk != t && tickCount - getLastHurtByMobTimestamp() < 100 && atk.isAlive() && canAttack(atk) && isEnemy(atk)
                && (dt > 36 || distanceToSqr(atk) < dt)) { setTarget(atk); return; }
        if (t != null && dt > 49) {                    // current victim is far: take a much closer enemy instead
            LivingEntity c = level().getNearestEntity(level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(6, 3, 6), e -> e != t && canAttack(e) && isEnemy(e) && hasLineOfSight(e)),
                    net.minecraft.world.entity.ai.targeting.TargetingConditions.forCombat().ignoreLineOfSight(), this, getX(), getY(), getZ());
            if (c != null) setTarget(c);
        }
    }

    // ---------- AI ----------
    /** A mob wider than 0.75 standing exactly on a block centre (= just spawned) never leaves the first path node: skip the block it already stands on. */
    @Override
    protected net.minecraft.world.entity.ai.navigation.PathNavigation createNavigation(Level l) {
        return new net.minecraft.world.entity.ai.navigation.GroundPathNavigation(this, l) {
            @Override public boolean moveTo(net.minecraft.world.level.pathfinder.Path p, double speed) {
                if (p != null && p.getNextNodeIndex() == 0 && p.getNodeCount() > 1 && p.getNodePos(0).equals(mob.blockPosition())) p.advance();
                return super.moveTo(p, speed);
            }
        };
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new BreakDoorGoal(this, d -> true));
        registerActionGoals();
        goalSelector.addGoal(4, new InfectedMelee(this));
        goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.55));
        goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12f));
        goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this, Infected.class).setAlertOthers());
        registerTargets();
    }

    /** specials add their attack goals (priority 2/3) here. */
    protected void registerActionGoals() {}

    protected void registerTargets() {
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, LivingEntity.class, 0, true, false,
                e -> e instanceof Mob || e instanceof Player ? isEnemy(e) : false));
    }

    /** Move towards target, then play the claw action. Windup is visible and the hit lands on the strike frame. */
    public static class InfectedMelee extends Goal {
        final Infected m;
        int repath;
        public InfectedMelee(Infected m) { this.m = m; setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK)); }
        @Override public boolean canUse() { LivingEntity t = m.getTarget(); return t != null && t.isAlive(); }
        @Override public boolean canContinueToUse() { return canUse(); }
        @Override public void start() { m.setAggressive(true); }
        @Override public void stop() { m.setAggressive(false); m.getNavigation().stop(); }
        @Override public boolean requiresUpdateEveryTick() { return true; }
        @Override
        public void tick() {
            LivingEntity t = m.getTarget();
            if (t == null) return;
            m.getLookControl().setLookAt(t, 30, 30);
            if (m.action() == CLAW) {                     // swings on the move: keeps closing in on a victim that runs
                if (m.distanceTo(t) < (m.getBbWidth() + t.getBbWidth()) * 0.5 + 0.7) m.getNavigation().stop();
                else if (--repath <= 0) { repath = 4; m.getNavigation().moveTo(t, m.moveSpeedMul()); }
                return;
            }
            if (m.busy()) return;
            if (--repath <= 0) { repath = 4 + m.random.nextInt(4); m.getNavigation().moveTo(t, m.moveSpeedMul()); }
            if (m.clawCooldown <= 0 && m.inReach(t)) {
                m.entityData.set(ALT, !m.alt());
                m.startAction(CLAW, m.clawLength());
                m.clawCooldown = m.clawLength() + 6;
                m.playSound(m.getAttackSwingSound(), 1f, 0.9f + m.random.nextFloat() * 0.2f);
            }
        }
    }
    protected double moveSpeedMul() { return 1.15; }
    protected int clawLength() { return 14; }
    protected SoundEvent getAttackSwingSound() { return SoundEvents.PLAYER_ATTACK_SWEEP; }

    // ---------- sounds (vanilla based, pitched per type) ----------
    protected float voicePitch() { return 0.9f + random.nextFloat() * 0.2f; }
    @Override public float getVoicePitch() { return voicePitch(); }
    @Override protected SoundEvent getAmbientSound() { return SoundEvents.ZOMBIE_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource s) { return SoundEvents.ZOMBIE_HURT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.ZOMBIE_DEATH; }
    @Override protected void playStepSound(BlockPos p, BlockState b) { playSound(SoundEvents.ZOMBIE_STEP, 0.15f, 1f); }

    @Override
    public void addAdditionalSaveData(CompoundTag t) { super.addAdditionalSaveData(t); t.putInt("Variant", variant()); }
    @Override
    public void readAdditionalSaveData(CompoundTag t) { super.readAdditionalSaveData(t); setVariant(t.getInt("Variant")); }
    @Override public boolean removeWhenFarAway(double d) { return !hasCustomName() && super.removeWhenFarAway(d); }
}
