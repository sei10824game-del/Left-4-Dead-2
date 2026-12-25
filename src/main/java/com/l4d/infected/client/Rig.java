package com.l4d.infected.client;

import com.l4d.infected.L4D;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.*;

/** Skinned mesh (assets/l4dinfected/mesh/NAME.bin) plus its clips (anim/NAME.bin). Written by tools/sculpt; px units, y up, z forward, x = own left. */
final class Rig {
    static final class Clip {
        boolean loop, upper;
        float ticks, stride, fin, fout;
        int frames, step;
        short[] data;   // per frame: hip xyz * 256, then a quaternion per bone * 32767

        /** pose at time t (ticks): out = hip xyz, then xyzw per bone. */
        void sample(float t, float[] out) {
            float u = loop ? t / ticks - (float) Math.floor(t / ticks) : Math.max(0, Math.min(1, t / ticks)), f = u * (frames - 1);
            int i = Math.min((int) f, frames - 2), a = i * step, b = a + step;
            float w = f - i;
            for (int k = 0; k < 3; k++) out[k] = (data[a + k] + (data[b + k] - data[a + k]) * w) / 256f;
            for (int k = 3; k < step; k++) out[k] = (data[a + k] + (data[b + k] - data[a + k]) * w) / 32767f;
        }
    }

    final String[] bones;
    final int[] parent;
    final float[] rest;             // xyz per bone
    final int verts;
    final float[] pos, nor, uv, weight;
    final byte[] bone;
    final int[][] quads = new int[4][];   // LOD 0..2, glow
    final int[][] used = new int[4][];    // vertices each list needs
    final Map<String, Clip[]> clips = new HashMap<>();

    final String name;

    Rig(ResourceManager rm, String name) {
        this.name = name;
        try (DataInputStream in = open(rm, "mesh/" + name)) {
            int nb = in.readUnsignedByte();
            bones = new String[nb]; parent = new int[nb]; rest = new float[nb * 3];
            for (int i = 0; i < nb; i++) { bones[i] = in.readUTF(); parent[i] = in.readByte(); for (int k = 0; k < 3; k++) rest[i * 3 + k] = in.readFloat(); }
            verts = in.readUnsignedShort();
            pos = new float[verts * 3]; nor = new float[verts * 3]; uv = new float[verts * 2]; bone = new byte[verts * 4]; weight = new float[verts * 4];
            for (int i = 0; i < pos.length; i++) pos[i] = in.readFloat();
            for (int i = 0; i < nor.length; i++) nor[i] = in.readByte() / 127f;
            for (int i = 0; i < uv.length; i++) uv[i] = in.readFloat();
            in.readFully(bone);
            for (int i = 0; i < weight.length; i++) weight[i] = in.readUnsignedByte() / 255f;
            for (int l = 0; l < 4; l++) {
                int[] q = quads[l] = new int[in.readInt() * 4];
                BitSet s = new BitSet(verts);
                for (int i = 0; i < q.length; i++) s.set(q[i] = in.readUnsignedShort());
                used[l] = s.stream().toArray();
            }
        } catch (IOException e) { throw new IllegalStateException("broken mesh " + name, e); }
        if (rm.getResource(id("anim/" + name)).isEmpty()) return;       // props have no clips
        try (DataInputStream in = open(rm, "anim/" + name)) {
            int nb = in.readUnsignedByte(), n = in.readUnsignedShort();
            if (nb != bones.length) throw new IllegalStateException("anim/mesh mismatch " + name);
            Map<String, List<Clip>> m = new TreeMap<>();
            for (int i = 0; i < n; i++) {
                String cn = in.readUTF();
                Clip c = new Clip();
                int fl = in.readUnsignedByte(); c.loop = (fl & 1) != 0; c.upper = (fl & 2) != 0;
                c.ticks = in.readFloat(); c.stride = in.readFloat(); c.fin = in.readFloat(); c.fout = in.readFloat(); c.frames = in.readUnsignedShort(); c.step = 3 + nb * 4;
                short[] hip = shorts(in, c.frames * 3), rot = shorts(in, c.frames * nb * 4);
                c.data = new short[c.frames * c.step];
                for (int f = 0; f < c.frames; f++) { System.arraycopy(hip, f * 3, c.data, f * c.step, 3); System.arraycopy(rot, f * nb * 4, c.data, f * c.step + 3, nb * 4); }
                m.computeIfAbsent(cn.contains("_") ? cn.substring(0, cn.indexOf('_')) : cn, k -> new ArrayList<>()).add(c);
            }
            m.forEach((k, v) -> clips.put(k, v.toArray(new Clip[0])));
        } catch (IOException e) { throw new IllegalStateException("broken anim " + name, e); }
    }

    private static ResourceLocation id(String p) { return new ResourceLocation(L4D.ID, p + ".bin"); }
    private static DataInputStream open(ResourceManager rm, String p) throws IOException { return new DataInputStream(new BufferedInputStream(rm.getResourceOrThrow(id(p)).open(), 1 << 16)); }
    private static short[] shorts(DataInputStream in, int n) throws IOException { short[] s = new short[n]; for (int i = 0; i < n; i++) s[i] = in.readShort(); return s; }

    int bone(String n) { for (int i = 0; i < bones.length; i++) if (bones[i].equals(n)) return i; return -1; }
    /** one of the clips called n (NAME_0, NAME_1 ...), picked by seed; null when there is none. */
    Clip clip(String n, int seed) { Clip[] c = clips.get(n); return c == null ? null : c[Math.floorMod(seed, c.length)]; }
}
