package dev.cherry.cosmetics.client;

import dev.cherry.cosmetics.CosmeticSet;
import dev.cherry.cosmetics.client.render.VanillaElytraCosmetic;
import net.minecraft.entity.player.SkinTextures;
import net.minecraft.util.AssetInfo;
import net.minecraft.util.Identifier;

/**
 * The ONLY place that builds a modified SkinTextures. Verified against the yarn 1.21.11 docs:
 * SkinTextures(body, cape, elytra, model, secure) and AssetInfo.TextureAssetInfo(id, texturePath).
 */
public final class SkinOverride {
	private SkinOverride() {}

	public static SkinTextures apply(SkinTextures base, CosmeticSet set) {
		AssetInfo.TextureAssetInfo cape = new AssetInfo.TextureAssetInfo(set.capeAssetId(), set.capeTexture());
		// Explicit vanilla wing asset: null would allow the cape texture to be reused.
		AssetInfo.TextureAssetInfo elytra = new AssetInfo.TextureAssetInfo(Identifier.ofVanilla("elytra"),
			VanillaElytraCosmetic.TEXTURE);
		return new SkinTextures(base.body(), cape, elytra, base.model(), base.secure());
	}

    public static SkinTextures vanillaElytra(SkinTextures base) {
        AssetInfo.TextureAssetInfo elytra = new AssetInfo.TextureAssetInfo(Identifier.ofVanilla("elytra"),
            VanillaElytraCosmetic.TEXTURE);
        return new SkinTextures(base.body(), base.cape(), elytra, base.model(), base.secure());
    }
}
