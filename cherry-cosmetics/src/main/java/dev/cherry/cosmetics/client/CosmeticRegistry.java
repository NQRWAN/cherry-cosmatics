package dev.cherry.cosmetics.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.cherry.cosmetics.CherryCosmetics;
import dev.cherry.cosmetics.CosmeticSet;
import java.io.Reader;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.client.MinecraftClient;
import net.minecraft.resource.Resource;

/**
 * Reads assets/cherrycosmetics/cosmetics.json. The ORDER in that file is the order in the menu
 * (cape first, its matching elytra is bundled in the same entry).
 */
public final class CosmeticRegistry {
	private static Map<String, CosmeticSet> byId;

	private CosmeticRegistry() {}

	public static synchronized List<CosmeticSet> all() {
		ensureLoaded();
		return byId == null ? List.of() : Collections.unmodifiableList(new ArrayList<>(byId.values()));
	}

	public static synchronized CosmeticSet get(String id) {
		ensureLoaded();
		return byId == null ? null : byId.get(id);
	}

	/** Call after a resource reload if you want cosmetics.json to be read again. */
	public static synchronized void invalidate() {
		byId = null;
	}

	private static void ensureLoaded() {
		if (byId != null) return;
		MinecraftClient mc = MinecraftClient.getInstance();
		if (mc == null || mc.getResourceManager() == null) return;
		Optional<Resource> res = mc.getResourceManager().getResource(CherryCosmetics.id("cosmetics.json"));
		if (res.isEmpty()) return;
		Map<String, CosmeticSet> map = new LinkedHashMap<>();
		try (Reader reader = res.get().getReader()) {
			JsonObject root = JsonParser.parseReader(reader).getAsJsonObject();
			for (JsonElement el : root.getAsJsonArray("caps")) {
				JsonObject o = el.getAsJsonObject();
				String id = o.get("id").getAsString();
				String name = o.has("name") ? o.get("name").getAsString() : id;
				map.put(id, new CosmeticSet(id, name));
			}
		} catch (Exception e) {
			System.err.println("[cherrycosmetics] could not read cosmetics.json: " + e);
			return;
		}
		if (!map.isEmpty()) byId = map;
	}
}
