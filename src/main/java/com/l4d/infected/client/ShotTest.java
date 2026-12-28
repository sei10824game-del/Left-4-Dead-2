package com.l4d.infected.client;

import com.l4d.infected.L4D;
import com.l4d.infected.entity.Infected;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.entity.Entity;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.io.File;
import java.nio.file.Files;
import java.util.ArrayDeque;
import java.util.Deque;

/**
 * Dev only (env L4D_SHOT=script file): plays a script in a single player world and saves screenshots, see tools/shots.sh.
 * Lines: cmd COMMAND | act TYPE ACTION LEN | cam X Y Z YAW PITCH | wait TICKS | view 0..2 (camera type) | boxes 0..1 (hitbox outlines) | shot NAME | fps | quit
 */
@Mod.EventBusSubscriber(modid = L4D.ID, value = Dist.CLIENT)
public final class ShotTest {
    private static final String FILE = System.getenv("L4D_SHOT");
    private static Deque<String> script;
    private static int wait = 60;

    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent ev) throws Exception {
        Minecraft mc = Minecraft.getInstance();
        MinecraftServer sv = mc.getSingleplayerServer();
        if (FILE == null || ev.phase != TickEvent.Phase.END || mc.level == null || mc.player == null || sv == null) return;
        if (script == null) { script = new ArrayDeque<>(Files.readAllLines(new File(FILE).toPath())); mc.options.hideGui = true; mc.options.pauseOnLostFocus = false; }
        if (mc.screen != null) mc.setScreen(null);
        if (--wait > 0) return;
        while (!script.isEmpty()) {
            String[] a = script.poll().trim().split(" ", 2), b = a.length > 1 ? a[1].split(" ") : new String[0];
            switch (a[0]) {
                case "cmd" -> sv.execute(() -> sv.getCommands().performPrefixedCommand(sv.createCommandSourceStack().withSuppressedOutput(), a[1]));
                case "act" -> sv.execute(() -> { for (Entity e : sv.overworld().getAllEntities()) if (e instanceof Infected i && e.getType().toShortString().equals(b[0])) i.startAction(Integer.parseInt(b[1]), Integer.parseInt(b[2])); });
                case "cam" -> sv.execute(() -> sv.getPlayerList().getPlayers().get(0).connection.teleport(Double.parseDouble(b[0]), Double.parseDouble(b[1]), Double.parseDouble(b[2]), Float.parseFloat(b[3]), Float.parseFloat(b[4])));
                case "wait" -> { wait = Integer.parseInt(b[0]); return; }
                case "shot" -> { try (var img = Screenshot.takeScreenshot(mc.getMainRenderTarget())) { File f = new File("shots", b[0] + ".png"); f.getParentFile().mkdirs(); img.writeToFile(f); } }
                case "view" -> mc.options.setCameraType(net.minecraft.client.CameraType.values()[Integer.parseInt(b[0])]);
                case "boxes" -> mc.getEntityRenderDispatcher().setRenderHitBoxes(b[0].equals("1"));
                case "fps" -> System.out.println("L4DTEST fps " + mc.fpsString);
                case "quit" -> { System.out.println("L4DTEST SHOTS DONE"); mc.stop(); return; }
                default -> {}
            }
        }
    }
}
