package dev.cherry.cosmetics.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.cherry.cosmetics.CherryCosmetics;
import dev.cherry.cosmetics.WearableSet;
import java.io.Reader;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.RenderLayers;
import net.minecraft.client.render.command.OrderedRenderCommandQueue;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.resource.Resource;
import net.minecraft.util.Identifier;

/** Optional original textured meshes. All coordinates use model pixels (sixteen per block).
 *  Mesh data is immutable and cached; the existing cuboid model remains available as a fallback.
 */
public final class WearableMeshes {
    private static final Map<String, Optional<Mesh>> CACHE = new HashMap<>();
    private WearableMeshes() {}

    private record Vertex(float x, float y, float z, float u, float v) {}
    private record Quad(List<Vertex> vertices, float nx, float ny, float nz) {}
    public static final class Mesh {
        private final List<Quad> quads;
        private final Identifier texture;
        private Mesh(List<Quad> quads, Identifier texture) {
            this.quads = List.copyOf(quads);
            this.texture = texture;
        }
        public void submit(MatrixStack matrices, OrderedRenderCommandQueue queue, int light) {
            queue.submitCustom(matrices, RenderLayers.entityCutoutNoCull(texture), (entry, consumer) -> {
                for (Quad quad : quads) {
                    for (Vertex v : quad.vertices()) {
                        consumer.vertex(entry, v.x() / 16f, v.y() / 16f, v.z() / 16f)
                            .color(255, 255, 255, 255)
                            .texture(v.u(), v.v())
                            .overlay(OverlayTexture.DEFAULT_UV)
                            .light(light)
                            .normal(entry, quad.nx(), quad.ny(), quad.nz());
                    }
                }
            });
        }
    }

    public static synchronized Mesh get(WearableSet set) {
        return CACHE.computeIfAbsent(set.id(), WearableMeshes::load).orElse(null);
    }

    public static synchronized void clear() { CACHE.clear(); }

    private static Optional<Mesh> load(String id) {
        try {
            var resources = MinecraftClient.getInstance().getResourceManager();
            Identifier model = CherryCosmetics.id("meshes/" + id + ".json");
            Identifier texture = CherryCosmetics.id("textures/wearables/mesh_" + id + ".png");
            Optional<Resource> res = resources.getResource(model);
            if (res.isEmpty() || resources.getResource(texture).isEmpty()) return Optional.empty();
            try (Reader reader = res.get().getReader()) {
                JsonObject root = JsonParser.parseReader(reader).getAsJsonObject();
                List<Quad> quads = new ArrayList<>();
                for (JsonElement element : root.getAsJsonArray("quads")) {
                    JsonObject object = element.getAsJsonObject();
                    JsonArray normal = object.getAsJsonArray("normal");
                    JsonArray points = object.getAsJsonArray("vertices");
                    if (points.size() != 4) throw new IllegalArgumentException("Expected 4 mesh vertices");
                    List<Vertex> vertices = new ArrayList<>(4);
                    for (JsonElement point : points) {
                        JsonArray v = point.getAsJsonArray();
                        vertices.add(new Vertex(v.get(0).getAsFloat(), v.get(1).getAsFloat(), v.get(2).getAsFloat(),
                            v.get(3).getAsFloat(), v.get(4).getAsFloat()));
                    }
                    quads.add(new Quad(List.copyOf(vertices), normal.get(0).getAsFloat(),
                        normal.get(1).getAsFloat(), normal.get(2).getAsFloat()));
                }
                if (quads.isEmpty()) return Optional.empty();
                return Optional.of(new Mesh(quads, texture));
            }
        } catch (Exception e) {
            System.err.println("[cherrycosmetics] detailed mesh unavailable for " + id + "; using cuboid model: " + e);
            return Optional.empty();
        }
    }
}
