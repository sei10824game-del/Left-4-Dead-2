package com.l4d.infected.client;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.*;
import net.minecraft.core.particles.SimpleParticleType;

/** Heavy yellow-green clot: flies in an arc, stretches out on the ground and dries up. */
final class BileParticle extends TextureSheetParticle {
    private BileParticle(ClientLevel l, double x, double y, double z, double dx, double dy, double dz) {
        super(l, x, y, z);
        xd = dx; yd = dy; zd = dz;
        gravity = 0.75f; friction = 0.97f;
        lifetime = 22 + random.nextInt(26);
        quadSize = 0.07f + random.nextFloat() * 0.11f;
        float k = 0.65f + random.nextFloat() * 0.35f, y0 = random.nextFloat();
        setColor((0.55f + 0.25f * y0) * k, (0.72f - 0.04f * y0) * k, (0.16f + 0.08f * y0) * k);
        roll = oRoll = random.nextFloat() * 6.28f;
    }

    @Override
    public void tick() {
        super.tick();
        oRoll = roll;
        if (onGround) { xd = zd = 0; quadSize *= 0.965f; } else roll += 0.12f;
    }
    @Override public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_OPAQUE; }

    record Provider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override public Particle createParticle(SimpleParticleType t, ClientLevel l, double x, double y, double z, double dx, double dy, double dz) {
            BileParticle p = new BileParticle(l, x, y, z, dx, dy, dz);
            p.pickSprite(sprites);
            return p;
        }
    }
}
