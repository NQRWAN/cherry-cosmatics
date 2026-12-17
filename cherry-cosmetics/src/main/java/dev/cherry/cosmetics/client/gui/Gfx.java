package dev.cherry.cosmetics.client.gui;

import net.minecraft.client.gl.RenderPipelines;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.util.Identifier;

/** All texture/shape drawing goes through here, so a rendering-API change only needs fixing in this file. */
final class Gfx {
	private Gfx() {}

	/** Draws the region (u,v,rw,rh) of a tw*th texture into a w*h rectangle. */
	static void tex(DrawContext c, Identifier id, int x, int y, int w, int h, float u, float v, int rw, int rh, int tw, int th) {
		// COMPAT: 1.21.6+ GUI drawing needs a RenderPipeline.
		c.drawTexture(RenderPipelines.GUI_TEXTURED, id, x, y, u, v, w, h, rw, rh, tw, th);
	}

	/** Same, with an ARGB tint (used for transparency). */
	static void texTinted(DrawContext c, Identifier id, int x, int y, int w, int h, float u, float v, int rw, int rh, int tw, int th, int argb) {
		c.drawTexture(RenderPipelines.GUI_TEXTURED, id, x, y, u, v, w, h, rw, rh, tw, th, argb);
	}

	/** Rounded rectangle built from horizontal strips. */
	static void roundedFill(DrawContext c, int x, int y, int w, int h, int r, int color) {
		r = Math.max(0, Math.min(r, Math.min(w, h) / 2));
		c.fill(x, y + r, x + w, y + h - r, color);
		for (int i = 0; i < r; i++) {
			double dy = r - i - 0.5;
			int inset = r - (int) Math.round(Math.sqrt(r * r - dy * dy));
			c.fill(x + inset, y + i, x + w - inset, y + i + 1, color);
			c.fill(x + inset, y + h - i - 1, x + w - inset, y + h - i, color);
		}
	}
}
