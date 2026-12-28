package com.l4d.infected.client;

import com.l4d.infected.L4D;
import com.l4d.infected.entity.*;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.world.entity.EntityType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.RegistryObject;

import java.util.ArrayList;
import java.util.List;

@Mod.EventBusSubscriber(modid = L4D.ID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class ClientSetup {
    record Reg<T extends Infected>(String name, RegistryObject<EntityType<T>> type, float shadow, float scale, int variants) {}

    static final List<Reg<?>> ALL = new ArrayList<>();
    static {
        ALL.add(new Reg<>("common", L4D.COMMON, 0.5f, 1f, CommonInfected.VARIANTS));
        ALL.add(new Reg<>("ceda", L4D.CEDA, 0.5f, 1f, 0));
        ALL.add(new Reg<>("mudman", L4D.MUDMAN, 0.5f, 1f, 0));
        ALL.add(new Reg<>("roadcrew", L4D.ROADCREW, 0.5f, 1f, 0));
        ALL.add(new Reg<>("fallen", L4D.FALLEN, 0.5f, 1f, 0));
        ALL.add(new Reg<>("riot", L4D.RIOT, 0.55f, 1f, 0));
        ALL.add(new Reg<>("clown", L4D.CLOWN, 0.5f, 1f, 0));
        ALL.add(new Reg<>("jimmy", L4D.JIMMY, 0.6f, 1.05f, 0));
        ALL.add(new Reg<>("boomer", L4D.BOOMER, 0.9f, 1.06f, 0));
        ALL.add(new Reg<>("boomette", L4D.BOOMETTE, 0.8f, 1f, 0));
        ALL.add(new Reg<>("hunter", L4D.HUNTER, 0.5f, 1f, 0));
        ALL.add(new Reg<>("smoker", L4D.SMOKER, 0.55f, 1.08f, 0));
        ALL.add(new Reg<>("spitter", L4D.SPITTER, 0.5f, 1.1f, 0));
        ALL.add(new Reg<>("jockey", L4D.JOCKEY, 0.45f, 1.2f, 0));
        ALL.add(new Reg<>("charger", L4D.CHARGER, 1.1f, 1.35f, 0));
        ALL.add(new Reg<>("tank", L4D.TANK, 1.8f, 1.4f, 0));
        ALL.add(new Reg<>("meatwall", L4D.MEATWALL, 2.9f, 2.55f, 0));
        ALL.add(new Reg<>("screamer", L4D.SCREAMER, 0.5f, 1f, 0));
        ALL.add(new Reg<>("crawler", L4D.CRAWLER, 0.4f, 1f, 0));
        ALL.add(new Reg<>("witch", L4D.WITCH, 0.5f, 1f, 2));
    }

    /** dev only (env L4D_SELFTEST): reaching the title screen proves every mesh and clip loaded and every renderer built. */
    @SubscribeEvent
    public static void selfTest(net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent e) {
        if (System.getenv("L4D_SELFTEST") == null) return;
        net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.client.event.ScreenEvent.Init.Post ev) -> {
            { // first screen after resource load (title or onboarding)
                System.out.println("L4DTEST CLIENT OK");
                net.minecraft.client.Minecraft.getInstance().stop();
            }
        });
    }

    @SubscribeEvent
    public static void particles(net.minecraftforge.client.event.RegisterParticleProvidersEvent e) { e.registerSpriteSet(L4D.BILE.get(), BileParticle.Provider::new); }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers e) {
        for (Reg<?> r : ALL) reg(e, r);
        e.registerEntityRenderer(L4D.ACID_SPIT.get(), AcidRenderer.Spit::new);
        e.registerEntityRenderer(L4D.TANK_ROCK.get(), TankRockRenderer::new);
        e.registerEntityRenderer(L4D.ACID_POOL.get(), AcidRenderer.Pool::new);
    }

    private static <T extends Infected> void reg(EntityRenderersEvent.RegisterRenderers e, Reg<T> r) {
        e.registerEntityRenderer(r.type().get(), (EntityRendererProvider.Context c) ->
                new InfectedRenderer<>(c, r.name(), r.shadow(), r.scale(), r.variants()));
    }
}
