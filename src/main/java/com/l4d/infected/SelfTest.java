package com.l4d.infected;

import com.l4d.infected.entity.Infected;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.*;

/** Dev only (env L4D_SELFTEST=1): spawns every infected next to a villager for 600 ticks and logs what happened. */
public class SelfTest {
    private final List<Infected> mobs = new ArrayList<>();
    private final Map<Infected, Villager> prey = new HashMap<>();
    private final Map<Infected, Set<Integer>> actions = new HashMap<>();
    private int tick;
    private Infected swInf;
    private net.minecraft.world.entity.monster.Zombie swZ;

    /** 300 infected packed together all seeing one victim (once with target changes vetoed, as team/mob-battle mods do). */
    private static void crowd(ServerLevel lvl, int z, boolean veto) {
        var pos = new net.minecraft.core.BlockPos(0, lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, 0, z), z);
        Villager v = EntityType.VILLAGER.spawn(lvl, pos.offset(6, 0, 0), MobSpawnType.COMMAND);
        List<Infected> l = new ArrayList<>();
        for (int i = 0; i < 300; i++) {
            Infected m = (Infected) L4D.INFECTED.get(i % L4D.INFECTED.size()).type().get().create(lvl);
            if (veto) m.addTag("l4dtest_veto");
            m.moveTo(pos.getX() + (i % 17) * 0.4, pos.getY(), z + (i / 17) * 0.4);
            lvl.addFreshEntity(m); l.add(m);
        }
        try {
            for (Infected m : l) m.setTarget(v);
            System.out.println("L4DTEST crowd veto=" + veto + " OK");
        } catch (StackOverflowError e) { System.out.println("L4DTEST crowd veto=" + veto + " STACKOVERFLOW"); }
        for (Infected m : l) m.discard();
        v.discard();
    }
    @SubscribeEvent
    public void veto(net.minecraftforge.event.entity.living.LivingChangeTargetEvent e) {
        if (e.getEntity().getTags().contains("l4dtest_veto")) e.setCanceled(true);
    }

    @SubscribeEvent
    public void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        ServerLevel lvl = e.getServer().overworld();
        tick++;
        if (tick == 30) { crowd(lvl, -90, false); crowd(lvl, -90, true); }
        if (tick == 40) {
            int i = 0;
            for (L4D.Entry en : L4D.INFECTED) {
                double x = -60 + (i % 9) * 14, z = 20 + (i / 9) * 24; i++;
                Infected m = (Infected) en.type().get().spawn(lvl, new net.minecraft.core.BlockPos((int) x, lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, (int) x, (int) z), (int) z), MobSpawnType.COMMAND);
                Villager v = EntityType.VILLAGER.spawn(lvl, new net.minecraft.core.BlockPos((int) x + 7, m.getBlockY(), (int) z + 3), MobSpawnType.COMMAND);
                if (m == null || v == null) { System.out.println("L4DTEST spawn FAILED " + en.name()); continue; }
                v.setNoAi(true);
                m.setTarget(v);
                mobs.add(m); prey.put(m, v); actions.put(m, new TreeSet<>());
            }
        }
        for (Infected m : mobs) if (m.isAlive()) actions.get(m).add(m.action());
        // target switching: a common infected chasing a far villager must turn on a zombie that is hitting it
        if (tick == 100) {
            var pos = new net.minecraft.core.BlockPos(-60, lvl.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, -60, -40), -40);
            swInf = L4D.COMMON.get().spawn(lvl, pos, MobSpawnType.COMMAND);
            Villager far = EntityType.VILLAGER.spawn(lvl, pos.offset(25, 0, 0), MobSpawnType.COMMAND); far.setNoAi(true);
            swInf.setTarget(far);
            swZ = EntityType.ZOMBIE.spawn(lvl, pos.offset(-2, 0, 0), MobSpawnType.COMMAND);
            swZ.setTarget(swInf);
        }
        if (tick == 160 && swInf != null) System.out.println("L4DTEST retarget target=" + swInf.getTarget() + " zombieAlive=" + swZ.isAlive());
        // force the Meat Wall's scripted attacks and its death explosion so their code paths run at least once
        for (Infected m : mobs) if (m instanceof com.l4d.infected.entity.MeatWallInfected w && w.isAlive()) {
            if (tick == 300) w.startAction(com.l4d.infected.entity.MeatWallInfected.CRACK5, 48);
            if (tick == 400) w.startAction(com.l4d.infected.entity.MeatWallInfected.CRACK3, 40);
            if (tick == 500) w.startAction(com.l4d.infected.entity.MeatWallInfected.GRAB, 76);
            if (tick == 650) w.kill();
        }
        if (tick == 700) {
            for (Infected m : mobs) {
                Villager v = prey.get(m);
                System.out.println("L4DTEST " + m.getType().getDescriptionId() + " alive=" + m.isAlive() + " preyHp=" + (v.isAlive() ? v.getHealth() : -1) + " actions=" + actions.get(m));
            }
            System.out.println("L4DTEST DONE");
            e.getServer().halt(false);
        }
    }
}
