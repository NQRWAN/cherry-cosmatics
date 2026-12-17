package dev.cherry.cosmetics;

import net.minecraft.util.Identifier;

/**
 * A 3D cosmetic worn on the head, face, or back. Files, all named after the id:
 *  wearables/<id>.json            model (list of cuboids)
 *  textures/wearables/<id>.png    texture
 *  textures/gui/previews/wear_<id>.png  128x128 model preview
 */
public record WearableSet(String id, String name, Slot slot, boolean sakura) {
	public Identifier spec() {
		return CherryCosmetics.id("wearables/" + id + ".json");
	}

	public Identifier texture() {
		return CherryCosmetics.id("textures/wearables/" + id + ".png");
	}

	public Identifier previewTexture() {
		return CherryCosmetics.id("textures/gui/previews/wear_" + id + ".png");
	}
}
