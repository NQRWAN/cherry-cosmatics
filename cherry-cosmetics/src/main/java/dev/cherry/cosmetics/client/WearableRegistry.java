package dev.cherry.cosmetics.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.cherry.cosmetics.CherryCosmetics;
import dev.cherry.cosmetics.Slot;
import dev.cherry.cosmetics.WearableSet;
import java.io.Reader;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.client.MinecraftClient;
import net.minecraft.resource.Resource;

/** Reads assets/cherrycosmetics/wearables.json (order = menu order). */
public final class WearableRegistry {
	private static Map<String, WearableSet> byId;

	private WearableRegistry() {}

	public static synchronized List<WearableSet> all() {
		ensureLoaded();
		return byId == null ? List.of() : Collections.unmodifiableList(new ArrayList<>(byId.values()));
	}

	public static synchronized WearableSet get(String id) {
		ensureLoaded();
		return byId == null ? null : byId.get(id);
	}

	private static void ensureLoaded() {
		if (byId != null) return;
		MinecraftClient mc = MinecraftClient.getInstance();
		if (mc == null || mc.getResourceManager() == null) return;
		Optional<Resource> res = mc.getResourceManager().getResource(CherryCosmetics.id("wearables.json"));
		if (res.isEmpty()) return;
		Map<String, WearableSet> map = new LinkedHashMap<>();
		try (Reader reader = res.get().getReader()) {
			JsonObject root = JsonParser.parseReader(reader).getAsJsonObject();
			for (JsonElement el : root.getAsJsonArray("wearables")) {
				JsonObject o = el.getAsJsonObject();
				Slot slot = Slot.fromKey(o.get("slot").getAsString());
				if (slot == null || slot == Slot.CAPS) continue;
				String id = o.get("id").getAsString();
				map.put(id, new WearableSet(id, o.has("name") ? o.get("name").getAsString() : id, slot, o.has("sakura") && o.get("sakura").getAsBoolean()));
			}
		} catch (Exception e) {
			System.err.println("[cherrycosmetics] could not read wearables.json: " + e);
			return;
		}
		if (!map.isEmpty()) byId = map;
	}
}
