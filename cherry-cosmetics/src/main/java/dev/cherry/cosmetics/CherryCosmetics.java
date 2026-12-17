package dev.cherry.cosmetics;

import net.minecraft.util.Identifier;

/** Constants only. The mod is purely client-side: it has no common/server entrypoint and sends no packets. */
public final class CherryCosmetics {
	public static final String MOD_ID = "cherrycosmetics";

	private CherryCosmetics() {}

	public static Identifier id(String path) {
		return Identifier.of(MOD_ID, path);
	}
}
