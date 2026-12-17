# Kompatibilität und bekannte Unsicherheiten

## Wie die Mod eingreift
- **1 Mixin:** `AbstractClientPlayerEntityMixin` ändert nur den *Rückgabewert* von `getSkinTextures()` und nur für den lokalen Spieler.
  `require = 0` (Spielstart bricht nicht ab, falls die Methode umbenannt wurde), Mixin-`priority` 1100 (läuft nach anderen Mods).
- Sonst nur Fabric-API: `ClientTickEvents`, `KeyBindingHelper`. Eigener `Screen`, keine Mixins in Rendering/HUD/Eingabe.
- Keine Netzwerk-Klassen, kein Server-Entrypoint (`"environment": "client"`).
- Selbsttest: Wird das Design nicht angewendet (z. B. anderer Mod überschreibt danach), steht eine Warnung in `latest.log`.

## Hüte/Brillen (Head/Face)
- Zusätzlicher `FeatureRenderer` auf dem Spieler-Renderer, registriert über das Fabric-Event `LivingEntityFeatureRendererRegistrationCallback` (kein Mixin). Gezeichnet nur, wenn `state.id` die Entity-ID des eigenen Spielers ist.
- Geprüft in den yarn-1.21.11-Docs: `FeatureRenderer.render(MatrixStack, OrderedRenderCommandQueue, int, state, float, float)`, `PlayerEntityRenderState` (Feld `id`, `invisible`), `PlayerEntityRenderer implements FeatureRendererContext<PlayerEntityRenderState, PlayerEntityModel>`, `submitModelPart(ModelPart, MatrixStack, RenderLayer, int, int, Sprite)` (Docs 1.21.9).
- Nicht geprüft: ob das Fabric-Event in der 1.21.11-Fabric-API unverändert existiert, ob `PlayerEntityModel.head` öffentlich ist, ob `RenderLayer.getEntityTranslucent(Identifier)` und `ModelTransform.NONE` unverändert sind.
- Aussehen (Position der Quader auf dem Kopf) ist nur berechnet und im 2D-Vorschaubild geprüft, nicht im Spiel.

## Was ich anhand von Quellen geprüft habe
| Punkt | Quelle | Ergebnis |
|---|---|---|
| `SkinTextures(body, cape, elytra, model, secure)` | yarn 1.21.9/1.21.11 Javadoc | passt, Paket `net.minecraft.entity.player` |
| `AssetInfo.TextureAssetInfo(Identifier id, Identifier texturePath)` | yarn 1.21.11+build.1/.4 Javadoc | passt |
| `getSkinTextures` an `AbstractClientPlayerEntity` | mappings.dev (Historie 1.21.11) | vorhanden |
| Klassen `Click`, `KeyInput`, `KeyBinding.Category` | yarn 1.21.11+build.4 Klassenliste | vorhanden (Methodennamen daran nicht einzeln geprüft) |
| `drawTexture(RenderPipelines.GUI_TEXTURED, …)` mit Region | Fabric-Docs für 1.21.8 | passt für 1.21.8, für 1.21.11 nicht separat geprüft |
| Versionen 1.21.11: Loom 1.14, Loader ≥0.18.1, Yarn build.4, Fabric API 0.141.1 | Fabric-Migrationshinweis, öffentliche Projekte | übernommen |
| NoRisk Client: Fabric-Basis, 1.21.11-Profil mit Loader 0.17.3 | Drittquelle (CraftControl, Okt. 2026) | nur Sekundärquelle |
| Sodium 0.8.x / Iris 1.10.x für 1.21.11 | Issue-Berichte | existieren |

## Nicht geprüft / nicht getestet
- Es wurde **nichts kompiliert und nichts im Spiel gestartet** (kein Zugriff auf Minecraft-Dateien/Netzwerk-Build).
- Der Quellcode des NoRisk-Cape-Mods, dessen Tastenbelegung und ob Fabric API mitgeliefert wird, wurden **nicht eingesehen**.
- Mit Sodium, Iris, Lithium und HUD-Mods wurde **nicht** getestet; die Aussage beruht nur darauf, dass die Mod deren Zielklassen nicht anfasst.
- Bekannte mögliche Konflikte: Ein anderer Cape-Mod, der ebenfalls spät im selben Getter eingreift, kann sich mit Cherry um das Ergebnis streiten (Warnung im Log).

## Falls der Build Fehler meldet (wahrscheinlichste Stellen)
| Datei | Stelle |
|---|---|
| `client/gui/CosmeticsScreen` | `mouseClicked(Click,…)`, `keyPressed(KeyInput)`, `click.x()/y()/button()`, `OPEN_KEY.matchesKey(input)` |
| `client/gui/BlossomEffect` | `ctx.getMatrices()` (`pushMatrix/popMatrix/translate/rotate/scale`) |
| `client/render/CosmeticFeatureRenderer` | `getContextModel().head`, `RenderLayer.getEntityTranslucent`, `submitModelPart` |
| `client/CherryCosmeticsClient` | `LivingEntityFeatureRendererRegistrationCallback` Lambda |
| `client/WearableModels` | `ModelPartBuilder`, `Dilation`, `ModelTransform.NONE`, `TexturedModelData` |
| `client/gui/Gfx` | 13-Argument-`drawTexture` mit Farbe |
| `client/CherryCosmeticsClient` | `KeyBinding.Category.create`, `client.getOverlay()` |
Schick mir die Gradle-Ausgabe, dann passe ich genau diese Stelle an.
