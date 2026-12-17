# Cherry Cosmetics (Fabric, Minecraft 1.21.11) – rein clientseitig

Cosmetics-Menü mit den Tabs „Caps“ (14 Cape+Elytra-Paare), „Head“ (Straw Hat, Sombrero, Axolotl Hat) und „Face“ (Monocle, 3D Glasses), rosa Kirschblüten-Effekt.
**Nur du siehst deine Designs.** Die Mod sendet keine Pakete, braucht keine Server-Unterstützung und verändert keine anderen Spieler.

## Bauen (Windows, einfachster Weg)
Doppelklick auf **BAUEN.bat** (Details in LIES_MICH_ZUERST.txt). Das Skript installiert bei Bedarf Java 21, lädt Gradle selbst und legt die fertige Jar in den Ordner `FERTIG`.
Hinweis: `gradlew.bat` ist ein eigener Build-Starter und **nicht** der offizielle Gradle-Wrapper (dessen `gradle-wrapper.jar` konnte ich ohne Internet nicht erzeugen). Er funktioniert ohne diese Datei.
Manuell: JDK 21 installieren, dann `gradlew.bat build`; Ergebnis `build/libs/cherry-cosmetics-1.0.0.jar` (nicht `-sources.jar`).
Mit **Fabric API** (für 1.21.11) in den `mods`-Ordner legen; beim NoRisk Client über die Mod-Verwaltung des Launchers.

## Benutzen
- Taste **K** (Standard) öffnet/schließt das Menü; ändern unter Optionen > Steuerung > Tasten > „Cherry Cosmetics“. Konflikte markiert Minecraft selbst rot.
- Design anklicken > „Ausrüsten“ (oder Doppelklick); „Ablegen“ stellt Vanilla-/Launcher-Cape wieder her. Auswahl: `config/cherrycosmetics.json`.
- Die Elytra des Designs erscheint, wenn du eine Elytra trägst.

## Hüte und Brillen (Head / Face)
Werden als 3D-Modell am Kopf deines Spielers angezeigt (folgt Kopfdrehung, Schleichen, Elytra-Flug), nur für dich. Ausrüsten/Ablegen pro Tab; Auswahl wird in `config/cherrycosmetics.json` gespeichert.
Neues Teil: `wearables/<id>.json` (Modell als Liste von Quadern), `textures/wearables/<id>.png`, `textures/gui/previews/wear_<id>.png` (96x96) und eine Zeile in `wearables.json` (`slot`: `head` oder `face`).
Die Modelle und Texturen sind von mir selbst gebaut und nach deinen Screenshots nachempfunden, nicht daraus kopiert.

## Neues Design (3 PNGs + 1 Zeile)
Unter `src/main/resources/assets/cherrycosmetics/`: `textures/cosmetics/capes/<id>.png` (64x32), `textures/cosmetics/elytras/<id>.png` (64x32), `textures/gui/previews/<id>.png` (96x56) und in `cosmetics.json` `{ "id": "<id>", "name": "Name" }` (Reihenfolge = Menü-Reihenfolge; id nur `a-z0-9_`).

## Kompatibilität – Stand der Prüfung (siehe auch COMPAT_NOTES.md und TESTING.md)
- Die Mod hat **genau einen Mixin** (Rückgabewert des Skin-Getters des eigenen Spielers) und sonst nur Fabric-API-Events. Kein Eingriff in Chunk-, Shader- oder Spiellogik-Code.
- Die Hüte/Brillen kommen über **einen zusätzlichen Render-Layer** (öffentliches Fabric-API-Event), ohne weiteren Mixin.
- Nicht im Spiel getestet, nicht kompiliert. Details in COMPAT_NOTES.md.

## Grenzen
- Elytra-Texturen sind Näherungen aus der Flugansicht des Videos (Original-PNGs einfach ersetzen). Cape-Texturen sind pixelgenau.
- Kachelnamen sind Platzhalter. Freecam ist nicht enthalten.
