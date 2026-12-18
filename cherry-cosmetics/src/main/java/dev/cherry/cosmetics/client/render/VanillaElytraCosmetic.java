package dev.cherry.cosmetics.client.render;

import dev.cherry.cosmetics.Slot;
import dev.cherry.cosmetics.client.ClientCosmeticState;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.RenderLayers;
import net.minecraft.client.render.command.OrderedRenderCommandQueue;
import net.minecraft.client.render.entity.model.ElytraEntityModel;
import net.minecraft.client.render.entity.state.PlayerEntityRenderState;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.item.Items;
import net.minecraft.util.Identifier;

/** Renders Minecraft's own model and texture. No change to equipment or game mechanics. */
public final class VanillaElytraCosmetic {
    public static final String ID = "vanilla_elytra";
    public static final Identifier TEXTURE = Identifier.ofVanilla("textures/entity/equipment/wings/elytra.png");
    private final ElytraEntityModel model = new ElytraEntityModel(ElytraEntityModel.getTexturedModelData().createModel());

    public static boolean selected() {
        return ID.equals(ClientCosmeticState.get(Slot.BACK));
    }

    /** Render from the normal entity origin, just like the vanilla feature, not from the body bone. */
    public void render(MatrixStack matrices, OrderedRenderCommandQueue queue, int light, PlayerEntityRenderState state) {
        if (!selected() || state.invisible || (state.equippedChestStack != null && state.equippedChestStack.isOf(Items.ELYTRA))) return;
        matrices.push();
        try {
            // Same back offset as the vanilla wing feature, plus normal model pose from render state.
            matrices.translate(0.0f, 0.0f, 0.125f);
            queue.submitModel(model, state, matrices, RenderLayers.entityCutoutNoCull(TEXTURE),
                light, OverlayTexture.DEFAULT_UV, 0, null);
        } finally {
            matrices.pop();
        }
    }
}
