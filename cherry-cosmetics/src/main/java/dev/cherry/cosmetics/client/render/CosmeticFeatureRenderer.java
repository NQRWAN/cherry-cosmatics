package dev.cherry.cosmetics.client.render;

import dev.cherry.cosmetics.Slot;
import dev.cherry.cosmetics.WearableSet;
import dev.cherry.cosmetics.client.ClientCosmeticState;
import dev.cherry.cosmetics.client.WearableModels;
import dev.cherry.cosmetics.client.WearableMeshes;
import dev.cherry.cosmetics.client.WearableRegistry;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.RenderLayers;
import net.minecraft.client.render.command.OrderedRenderCommandQueue;
import net.minecraft.client.render.entity.feature.FeatureRenderer;
import net.minecraft.client.render.entity.feature.FeatureRendererContext;
import net.minecraft.client.render.entity.model.PlayerEntityModel;
import net.minecraft.client.render.entity.state.PlayerEntityRenderState;
import net.minecraft.client.util.math.MatrixStack;

/**
 * Draws the equipped head/face/back cosmetics on the LOCAL player only (compared by entity id), attached to the head or body bone,
 * so they follow head rotation, sneaking and the gliding pose. Other players are never touched.
 * Added as an additional feature layer, no vanilla rendering code is replaced.
 */
public class CosmeticFeatureRenderer extends FeatureRenderer<PlayerEntityRenderState, PlayerEntityModel> {
	private static final Slot[] ORDER = {Slot.BACK, Slot.HEAD, Slot.FACE};
    private final VanillaElytraCosmetic vanillaElytra = new VanillaElytraCosmetic();

	public CosmeticFeatureRenderer(FeatureRendererContext<PlayerEntityRenderState, PlayerEntityModel> context) {
		super(context);
	}

	// COMPAT: signature verified against yarn 1.21.11 (EndermanBlockFeatureRenderer): (MatrixStack, OrderedRenderCommandQueue, int, state, float, float).
	@Override
	public void render(MatrixStack matrices, OrderedRenderCommandQueue queue, int light, PlayerEntityRenderState state, float yaw, float pitch) {
		MinecraftClient mc = MinecraftClient.getInstance();
		if (mc.player == null || state.id != mc.player.getId() || state.invisible) return;

		for (Slot slot : ORDER) {
			String id = ClientCosmeticState.get(slot);
			if (id.isEmpty()) continue;
            if (slot == Slot.BACK && VanillaElytraCosmetic.ID.equals(id)) {
                vanillaElytra.render(matrices, queue, light, state);
                continue;
            }
			WearableSet set = WearableRegistry.get(id);
			if (set == null || set.slot() != slot) continue;
			WearableMeshes.Mesh mesh = WearableMeshes.get(set);
            ModelPart part = mesh == null ? WearableModels.get(set) : null;
            if (mesh == null && part == null) continue;

			matrices.push();
			// Back uses the torso bone; head and face track the head bone.
			if (slot == Slot.BACK) getContextModel().body.applyTransform(matrices);
			else getContextModel().head.applyTransform(matrices);
			if (slot == Slot.HEAD) matrices.translate(0f, -ClientCosmeticState.height(id) / 64f, 0f);
            if (mesh != null) mesh.submit(matrices, queue, light);
            else queue.submitModelPart(part, matrices, RenderLayers.entityTranslucent(set.texture()), light, OverlayTexture.DEFAULT_UV, null);
			matrices.pop();
		}
	}
}
