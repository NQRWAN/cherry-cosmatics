package dev.cherry.cosmetics;

import net.minecraft.util.Identifier;

/**
 * One cosmetic = one cape + the matching elytra. Texture locations follow a naming convention,
 * so adding a design only needs three PNGs and one line in cosmetics.json (see README).
 */
public record CosmeticSet(String id, String name) {
	/** Full resource path of the 64x32 cape texture. */
	public Identifier capeTexture() {
		return CherryCosmetics.id("textures/cosmetics/capes/" + id + ".png");
	}

	/** Full resource path of the 64x32 elytra texture. */
	public Identifier elytraTexture() {
		return CherryCosmetics.id("textures/cosmetics/elytras/" + id + ".png");
	}

	/** 96x56 menu preview of the flying elytra. */
	public Identifier previewTexture() {
		return CherryCosmetics.id("textures/gui/previews/" + id + ".png");
	}

	/** Logical asset ids (without "textures/" and ".png"). */
	public Identifier capeAssetId() {
		return CherryCosmetics.id("cosmetics/capes/" + id);
	}

	public Identifier elytraAssetId() {
		return CherryCosmetics.id("cosmetics/elytras/" + id);
	}
}
