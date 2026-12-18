package dev.cherry.cosmetics.mixin;

import dev.cherry.cosmetics.CosmeticSet;
import dev.cherry.cosmetics.client.ClientCosmeticState;
import dev.cherry.cosmetics.client.CosmeticRegistry;
import dev.cherry.cosmetics.client.SkinOverride;
import dev.cherry.cosmetics.client.render.VanillaElytraCosmetic;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.entity.PlayerEntityRenderer;
import net.minecraft.client.render.entity.state.PlayerEntityRenderState;
import net.minecraft.entity.PlayerLikeEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Reapply our selected cape to the finished player render state, not just the skin getter. */
@Mixin(value = PlayerEntityRenderer.class, priority = 900)
public abstract class PlayerEntityRendererMixin {
    @Inject(method = "updateRenderState(Lnet/minecraft/entity/PlayerLikeEntity;Lnet/minecraft/client/render/entity/state/PlayerEntityRenderState;F)V",
        at = @At("RETURN"), require = 0)
    private void cherrycosmetics$applyRenderState(PlayerLikeEntity player, PlayerEntityRenderState state, float tickProgress, CallbackInfo ci) {
        MinecraftClient client = MinecraftClient.getInstance();
        if (client.player == null || state.id != client.player.getId() || state.skinTextures == null) return;
        CosmeticSet set = CosmeticRegistry.get(ClientCosmeticState.local());
        if (set != null) state.skinTextures = SkinOverride.apply(state.skinTextures, set);
        if (VanillaElytraCosmetic.selected()) {
            state.capeVisible = false;
            state.skinTextures = SkinOverride.vanillaElytra(state.skinTextures);
        }
    }
}
