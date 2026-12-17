# Cherry Cosmetics — Sakura Edition 1.1.0

Eine rein clientseitige Fabric-Mod für Minecraft 1.21.11 mit 14 Capes und 16 eigenen 3D-Cosmetics. Originales pinkes Cherry-Menü mit Kirschblüten, den Tabs Capes, Head, Face, Back und Sakura. Nur du siehst die Designs, es ist keine Server-Mod erforderlich.

## Installation und Benutzung
- Der vorhandene GitHub-Actions-Workflow baut die Mod. Lade nach dem erfolgreichen Build das Artifact herunter. Alternativ: mit JDK 21 und Gradle 9.2.1 im Projektordner `gradle build` ausführen.
- Ergebnis: `build/libs/cherry-cosmetics-1.1.0.jar` (nicht die sources-JAR). Minecraft vorher beenden und die vorherige Mod-Version aus dem Mods-Ordner verschieben.
- Fabric API für Minecraft 1.21.11 erforderlich. Im NoRisk Client den Mods-Ordner des verwendeten Profils verwenden.
- K öffnet bzw. schließt das Menü. Auswählen und ausrüsten/ablegen; die Haut-, Gesichts-, Rücken- und Cape-Auswahl wird in `config/cherrycosmetics.json` gespeichert.
- Sakura ist eine thematische Sammlung; die dort angebotenen Modelle verwenden dieselben Slots wie Head, Face und Back.
- Beim Cherry-Cape bleibt die Elytra bei der normalen Minecraft-Textur.

## Modelle
Unter `src/main/resources/assets/cherrycosmetics`:
`wearables/<id>.json` enthält Modellquader mit optionalem Pivot und Rotation in Grad, `textures/wearables/<id>.png` die UV-Textur, `textures/gui/previews/wear_<id>.png` eine 128x128-Vorschau. Die Einträge stehen in `wearables.json` mit Slot head/face/back und dem optionalen Sakura-Flag. Alle generierten Modelle und Bilder sind bereits enthalten; Python wird nicht zum Bauen benötigt.

Weitere Informationen und Testliste unter **SAKURA_UPDATE.md**. Die älteren COMPAT_NOTES und TESTING sind historische Notizen zur vorigen 1.0-Version.
