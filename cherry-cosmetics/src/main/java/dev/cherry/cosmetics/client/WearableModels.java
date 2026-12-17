package dev.cherry.cosmetics.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.cherry.cosmetics.WearableSet;
import java.io.Reader;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.model.Dilation;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.resource.Resource;

/**
 * Builds a ModelPart from wearables/<id>.json (list of cuboids in head space: x right/left, y negative = up, z negative = front).
 * No EntityModelLayer registration needed; the model is baked directly and cached.
 */
public final class WearableModels {
	private static final Map<String, ModelPart> CACHE = new HashMap<>();
	private static final Map<String, Boolean> FAILED = new HashMap<>();

	private WearableModels() {}

	public static synchronized ModelPart get(WearableSet set) {
		ModelPart cached = CACHE.get(set.id());
		if (cached != null) return cached;
		if (FAILED.containsKey(set.id())) return null;
		try {
			ModelPart built = build(set);
			CACHE.put(set.id(), built);
			return built;
		} catch (Exception e) {
			FAILED.put(set.id(), true);
			System.err.println("[cherrycosmetics] could not build model '" + set.id() + "': " + e);
			return null;
		}
	}

	/** Forget cached models (call after a resource reload). */
	public static synchronized void clear() {
		CACHE.clear();
		FAILED.clear();
	}

    /** Optional local pivot and Euler angles (degrees) for individual cuboids. */
    private static ModelTransform transform(JsonObject o) {
        if (!o.has("pivot") && !o.has("rotation")) return ModelTransform.NONE;
        JsonArray p = o.getAsJsonArray("pivot"), r = o.getAsJsonArray("rotation");
        return ModelTransform.of(component(p, 0), component(p, 1), component(p, 2),
            (float) Math.toRadians(component(r, 0)), (float) Math.toRadians(component(r, 1)),
            (float) Math.toRadians(component(r, 2)));
    }

    private static float component(JsonArray values, int index) {
        return values == null ? 0f : values.get(index).getAsFloat();
    }

	private static ModelPart build(WearableSet set) throws Exception {
		Optional<Resource> res = MinecraftClient.getInstance().getResourceManager().getResource(set.spec());
		if (res.isEmpty()) throw new IllegalStateException("missing " + set.spec());
		try (Reader reader = res.get().getReader()) {
			JsonObject root = JsonParser.parseReader(reader).getAsJsonObject();
			JsonArray ts = root.getAsJsonArray("texture_size");
			ModelData data = new ModelData();
			ModelPartData parent = data.getRoot();
			int i = 0;
			for (JsonElement el : root.getAsJsonArray("cuboids")) {
				JsonObject o = el.getAsJsonObject();
				JsonArray uv = o.getAsJsonArray("uv"), from = o.getAsJsonArray("from_"), size = o.getAsJsonArray("size");
				float dil = o.has("dilation") ? o.get("dilation").getAsFloat() : 0f;
				parent.addChild("c" + i++,
					ModelPartBuilder.create().uv(uv.get(0).getAsInt(), uv.get(1).getAsInt()).cuboid(
						from.get(0).getAsFloat(), from.get(1).getAsFloat(), from.get(2).getAsFloat(),
						size.get(0).getAsFloat(), size.get(1).getAsFloat(), size.get(2).getAsFloat(), new Dilation(dil)),
					transform(o));
			}
			return TexturedModelData.of(data, ts.get(0).getAsInt(), ts.get(1).getAsInt()).createModel();
		}
	}
}
