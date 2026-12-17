package dev.cherry.cosmetics.client;

import dev.cherry.cosmetics.CherryCosmetics;
import dev.cherry.cosmetics.CosmeticSet;
import dev.cherry.cosmetics.client.gui.CosmeticsScreen;
import dev.cherry.cosmetics.client.render.CosmeticFeatureRenderer;
import net.fabricmc.fabric.api.client.rendering.v1.LivingEntityFeatureRendererRegistrationCallback;
import net.minecraft.client.render.entity.PlayerEntityRenderer;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import net.minecraft.entity.player.SkinTextures;
import org.lwjgl.glfw.GLFW;

public class CherryCosmeticsClient implements ClientModInitializer {
	// COMPAT: since 1.21.9 key bindings need a KeyBinding.Category (class exists in yarn 1.21.11).
	public static final KeyBinding.Category CATEGORY = KeyBinding.Category.create(CherryCosmetics.id("main"));
	/** Options > Controls > Key Binds > "Cherry Cosmetics" > "Open Cosmetics Menu". Conflicts are shown by vanilla (red). */
	public static final KeyBinding OPEN_KEY = KeyBindingHelper.registerKeyBinding(new KeyBinding(
		"key.cherrycosmetics.open_menu", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_K, CATEGORY));

	private int ticks;
	private boolean warned;

	@Override
	public void onInitializeClient() {
		ClientCosmeticState.load();
		ClientTickEvents.END_CLIENT_TICK.register(this::onTick);

		// Head/face cosmetics: one extra feature layer on the player renderer (public Fabric API event, no mixin).
		// COMPAT: if this event signature differs in your Fabric API version, adapt only this lambda.
		LivingEntityFeatureRendererRegistrationCallback.EVENT.register((entityType, entityRenderer, helper, context) -> {
			if (entityRenderer instanceof PlayerEntityRenderer<?> playerRenderer) {
				helper.register(new CosmeticFeatureRenderer(playerRenderer));
			}
		});
	}

	private void onTick(MinecraftClient client) {
		// Key bindings are not polled while a screen is open -> never opens while typing in chat/sign/anvil/other mods' menus.
		while (OPEN_KEY.wasPressed()) {
			if (client.currentScreen == null && client.world != null && client.getOverlay() == null) {
				client.setScreen(new CosmeticsScreen());
			}
		}
		selfCheck(client);
	}

	/**
	 * Safety net: if another mod overrides the cape AFTER us, or the hook stopped working after a Minecraft update,
	 * the design would silently not show. Log it once so the problem is visible in latest.log.
	 */
	private void selfCheck(MinecraftClient client) {
		if (warned || client.player == null || ++ticks % 200 != 0) return;
		String sel = ClientCosmeticState.local();
		CosmeticSet set = sel.isEmpty() ? null : CosmeticRegistry.get(sel);
		if (set == null) return;
		SkinTextures skin = client.player.getSkinTextures();
		if (skin.cape() == null || !set.capeTexture().equals(skin.cape().texturePath())) {
			warned = true;
			System.err.println("[cherrycosmetics] Selected cosmetic '" + sel + "' is not applied. Another mod probably overrides the cape after this mod, or the skin hook no longer matches this Minecraft version.");
		}
	}
}
