package dev.cherry.cosmetics.client;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import java.io.Reader;
import java.io.Writer;
import java.nio.file.Files;
import java.nio.file.Path;
import dev.cherry.cosmetics.Slot;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.MinecraftClient;

/** Own selection only, persisted in config/cherrycosmetics.json. Nothing is ever sent to a server. */
public final class ClientCosmeticState {
	private static final Gson GSON = new Gson();
	private static final Path FILE = FabricLoader.getInstance().getConfigDir().resolve("cherrycosmetics.json");
	private static final Map<Slot, String> SELECTED = new EnumMap<>(Slot.class);
    public static final int MAX_HEIGHT_STEPS = 16;
    private static final Map<String, Integer> HEIGHTS = new HashMap<>();

	private ClientCosmeticState() {}

	public static void load() {
		try {
			if (Files.exists(FILE)) {
				try (Reader r = Files.newBufferedReader(FILE)) {
					JsonObject o = GSON.fromJson(r, JsonObject.class);
					if (o != null) {
						if (o.has("selected")) SELECTED.put(Slot.CAPS, o.get("selected").getAsString());
						if (o.has("head")) SELECTED.put(Slot.HEAD, o.get("head").getAsString());
						if (o.has("face")) SELECTED.put(Slot.FACE, o.get("face").getAsString());
						if (o.has("back")) SELECTED.put(Slot.BACK, o.get("back").getAsString());
                        if (o.has("heights") && o.get("heights").isJsonObject()) {
                            for (var entry : o.getAsJsonObject("heights").entrySet()) {
                                try { HEIGHTS.put(entry.getKey(), clampHeight(entry.getValue().getAsInt())); }
                                catch (RuntimeException ignored) { /* ignore only malformed height entries */ }
                            }
                        }
					}
				}
			}
		} catch (Exception e) {
			System.err.println("[cherrycosmetics] could not read config: " + e);
		}
	}

	private static void save() {
		try (Writer w = Files.newBufferedWriter(FILE)) {
			JsonObject o = new JsonObject();
			o.addProperty("selected", get(Slot.CAPS));
			o.addProperty("head", get(Slot.HEAD));
			o.addProperty("face", get(Slot.FACE));
			o.addProperty("back", get(Slot.BACK));
            JsonObject heights = new JsonObject();
            HEIGHTS.forEach((id, height) -> heights.addProperty(id, height));
            o.add("heights", heights);
			GSON.toJson(o, w);
		} catch (Exception e) {
			System.err.println("[cherrycosmetics] could not save config: " + e);
		}
	}

	public static String get(Slot slot) {
		return SELECTED.getOrDefault(slot, "");
	}

	public static void set(Slot slot, String id) {
		SELECTED.put(slot, id == null ? "" : id);
		save();
	}

	/** Height in quarter-model-pixel steps. Positive values lift the cosmetic. */
    public static int height(String id) { return HEIGHTS.getOrDefault(id, 0); }
    private static int clampHeight(int height) {
        return Math.max(-MAX_HEIGHT_STEPS, Math.min(MAX_HEIGHT_STEPS, height));
    }
    public static void setHeight(String id, int height) {
        if (id == null || id.isEmpty()) return;
        int clamped = clampHeight(height);
        if (clamped == height(id)) return;
        if (clamped == 0) HEIGHTS.remove(id);
        else HEIGHTS.put(id, clamped);
        save();
    }

    /** Cape shortcut used by the skin hook. */
	public static String local() {
		return get(Slot.CAPS);
	}

	public static void setLocal(String id) {
		set(Slot.CAPS, id);
	}

	/** Cosmetic id for this player, or null. Only the local player ever gets one, so other players are never touched. */
	public static String selectedForLocalPlayer(UUID player) {
		MinecraftClient mc = MinecraftClient.getInstance();
		String local = local();
		if (mc == null || mc.player == null || local.isEmpty()) return null;
		return mc.player.getUuid().equals(player) ? local : null;
	}
}
