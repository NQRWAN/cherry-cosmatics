# Cherry Cosmetics 1.3.0 – Premium Hats

Acht komplett neu gestaltete Hüte und zwei zusätzliche Modelle, mit eigenen Texturen und polygonaler 3D-Geometrie. Alle Assets sind enthalten; der Python-Generator ist optional.

- Golden Straw: Flechtstruktur, breite Krempe, rotes Stoffband und Blütenbrosche
- Sunwoven Hat: breite geflochtene Krempe und blaues Stoffband
- Amber / Ivory / Ink Kasa: geformte konische Hüte mit Rippen, eingefassten Krempen und abgestuften Farben
- Sakura Kasa (neu): rosa Kasa, Blüte und Anhänger
- Azure Ray: modellierte Flossen, Details im Gesicht und blaue Schuppen
- Autumn Fox: modellierte Ohren und Fellstruktur
- Coral Axolotl: geformte Kiemenäste und rosafarbene Schuppen
- Moon Kabuto (neu): dunkler japanisch inspirierter Helm, Goldzierrat und Nackenschutz

Der Slot und die IDs der bisherigen Hüte bleiben erhalten. Die in 1.2.0 eingeführte Höhenverstellung pro Hut (−4 bis +4 Modellpixel in Viertelschritten) und alle bisherigen Einstellungen bleiben erhalten. Die beiden neuen Hüte sind in Head und Sakura verfügbar. Die Elytra verwendet weiterhin die reguläre Minecraft-Textur.

## Test nach Installation
1. GitHub Actions muss erfolgreich sein, dann die 1.3.0-JAR im Fabric-1.21.11-Profil installieren. Alle alten Cherry-JARs vorher aus dem Modordner verschieben.
2. Minecraft starten, K, Head oder Sakura öffnen. Jeden neuen und überarbeiteten Hut anziehen, F5 drücken und den Kopf in beide Richtungen drehen.
3. Höhe in beide Richtungen verändern, Menü schließen und erneut öffnen. Einstellung nach Neustart kontrollieren; Reset setzt auf 0.
4. Normale Elytra, Capes, Gesicht und Rücken kontrollieren.
5. Bei Problemen latest.log prüfen und die genaue Meldung sichern.

Die Vorschau ist ein externes Rendering der tatsächlichen Mesh- und Texturdaten, kein Screenshot aus Minecraft. Die Ressourcenstruktur und Java-Syntax wurden lokal geprüft. Vollständigen Fabric-Build und Ingame-Test noch in GitHub Actions bzw. Minecraft durchführen.
