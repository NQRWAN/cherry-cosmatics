package dev.cherry.cosmetics.mixin;

import dev.cherry.cosmetics.CosmeticSet;
import dev.cherry.cosmetics.client.ClientCosmeticState;
import dev.cherry.cosmetics.client.CosmeticRegistry;
import dev.cherry.cosmetics.client.SkinOverride;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.entity.player.SkinTextures;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * The single hook of this mod: it only post-processes the RETURN VALUE of the skin getter (pure data, no rendering code).
 * It does nothing for any player except the local one, so other players are never modified.
 * require = 0: if a future update renames the method, the game still starts (selfCheck() then logs a warning).
 */
@Mixin(AbstractClientPlayerEntity.class)
public abstract class AbstractClientPlayerEntityMixin {
	@Inject(method = "getSkinTextures", at = @At("RETURN"), cancellable = true, require = 0)
	private void cherrycosmetics$override(CallbackInfoReturnable<SkinTextures> cir) {
		AbstractClientPlayerEntity self = (AbstractClientPlayerEntity) (Object) this;
		String selected = ClientCosmeticState.selectedForLocalPlayer(self.getUuid());
		if (selected == null) return;
		CosmeticSet set = CosmeticRegistry.get(selected);
		if (set == null) return;
		cir.setReturnValue(SkinOverride.apply(cir.getReturnValue(), set));
	}
}
