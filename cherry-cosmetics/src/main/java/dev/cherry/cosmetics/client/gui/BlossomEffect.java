package dev.cherry.cosmetics.client.gui;

import dev.cherry.cosmetics.CherryCosmetics;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.util.Identifier;

/** Soft falling cherry blossoms / petals. Purely cosmetic, cheap (about 40 textured quads). */
public final class BlossomEffect {
	private static final Identifier FLOWER = CherryCosmetics.id("textures/gui/flower.png");
	private static final Identifier PETAL = CherryCosmetics.id("textures/gui/petal.png");
	private static final int COUNT = 44;

	private static final class Particle {
		float x, y, fall, drift, rot, spin, scale, phase, alpha;
		boolean flower, front;
	}

	private final List<Particle> particles = new ArrayList<>();
	private final Random rng = new Random();
	private long last = System.nanoTime();
	private float time;

	private void respawn(Particle p, int w, int h, boolean anywhere) {
		p.x = rng.nextFloat() * w;
		p.y = anywhere ? rng.nextFloat() * h : -24;
		p.fall = 14 + rng.nextFloat() * 20;
		p.drift = 4 + rng.nextFloat() * 8;
		p.rot = rng.nextFloat() * 6.283f;
		p.spin = (rng.nextFloat() - 0.5f) * 1.6f;
		p.phase = rng.nextFloat() * 6.283f;
		p.flower = rng.nextInt(3) == 0;
		p.front = rng.nextFloat() < 0.6f;
		p.scale = p.front ? 0.35f + rng.nextFloat() * 0.4f : 0.6f + rng.nextFloat() * 0.5f;
		p.alpha = p.front ? 0.6f + rng.nextFloat() * 0.35f : 0.3f + rng.nextFloat() * 0.25f;
	}

	private void update(int w, int h) {
		long now = System.nanoTime();
		float dt = Math.min(0.05f, (now - last) / 1_000_000_000f);
		last = now;
		time += dt;
		if (particles.isEmpty()) {
			for (int i = 0; i < COUNT; i++) {
				Particle p = new Particle();
				respawn(p, w, h, true);
				particles.add(p);
			}
		}
		for (Particle p : particles) {
			p.y += p.fall * dt;
			p.x += (p.drift + (float) Math.sin(time * 0.9f + p.phase) * 14f) * dt;
			p.rot += p.spin * dt;
			if (p.y > h + 24 || p.x > w + 24) respawn(p, w, h, false);
		}
	}

	/** Call with front=false first (behind the menu), then front=true (above it). */
	public void render(DrawContext ctx, int w, int h, boolean front) {
		if (!front) update(w, h);
		for (Particle p : particles) {
			if (p.front != front) continue;
			// COMPAT: 1.21.6+ uses a 2D matrix stack (Matrix3x2fStack) in DrawContext.
			var m = ctx.getMatrices();
			m.pushMatrix();
			m.translate(p.x, p.y);
			m.rotate(p.rot);
			m.scale(p.scale, p.scale);
			int argb = ((int) (p.alpha * 255) << 24) | 0xFFFFFF;
			Gfx.texTinted(ctx, p.flower ? FLOWER : PETAL, -16, -16, 32, 32, 0, 0, 32, 32, 32, 32, argb);
			m.popMatrix();
		}
	}
}
