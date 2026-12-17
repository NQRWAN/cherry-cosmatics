package dev.cherry.cosmetics.client;

import dev.cherry.cosmetics.CosmeticSet;
import net.minecraft.entity.player.SkinTextures;
import net.minecraft.util.AssetInfo;

/**
 * The ONLY place that builds a modified SkinTextures. Verified against the yarn 1.21.11 docs:
 * SkinTextures(body, cape, elytra, model, secure) and AssetInfo.TextureAssetInfo(id, texturePath).
 */
public final class SkinOverride {
	private SkinOverride() {}

	public static SkinTextures apply(SkinTextures base, CosmeticSet set) {
		AssetInfo.TextureAssetInfo cape = new AssetInfo.TextureAssetInfo(set.capeAssetId(), set.capeTexture());
		AssetInfo.TextureAssetInfo elytra = new AssetInfo.TextureAssetInfo(set.elytraAssetId(), set.elytraTexture());
		return new SkinTextures(base.body(), cape, elytra, base.model(), base.secure());
	}
}
