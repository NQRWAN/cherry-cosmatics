# Cherry Cosmetics 1.4.0 – Artisan

Alle zehn Hüte wurden erneut modelliert: klarere Pixeltexturen statt starker Wiederholungen,
blockigere, niedrigere Kronen, handwerkliche geflochtene Krempen, gröbere Naturmaterialien,
breitere und flachere Kasa-Hüte mit einzelnen ausgefransten Rändern, detailreichere Tierformen.
Monokel, Bambusstab und Sakura-Pin wurden unverändert beibehalten.

## Vanilla-Elytra
Im Tab Back ist jetzt die Vanilla Elytra auswählbar. Sie verwendet Minecrafts eigenes,
bereits installiertes ElytraEntityModel samt Minecraft-Textur und Item-Vorschau.
Die Auswahl ist rein optisch: kein neuer Gegenstand, keine Änderung an Inventar, Rüstung,
Serverpaketen oder Flugfähigkeit. Der Cape-Slot bleibt gespeichert, der sichtbare Cape wird
bei ausgewählten Flügeln ausgeblendet. Trägt man eine echte Elytra, rendert das Spiel diese
wie gewohnt, ohne zusätzliche Kopie. Nach Ablegen der optischen Elytra erscheint das Cape wieder.

## Test
1. GitHub-Action ausführen und nur die neue 1.4.0-JAR im Fabric-1.21.11-Profil installieren.
2. K > Head/Sakura: alle Hüte kontrollieren, auch von hinten und beim Schleichen. Höhenregler
   verändern und nach Neustart kontrollieren.
3. K > Back > Vanilla Elytra > Ausrüsten > F5, ohne Brustausrüstung und mit Brustplatte;
   später echte Elytra ausrüsten. Keine zweite Flügelkopie. Ohne echte Elytra ist kein Flug möglich.
4. Cape aktivieren, mit kosmetischer Elytra ausblenden, nach deren Ablegen wieder zeigen.
5. Alte Gesichts- und Rücken-Cosmetics kontrollieren.
6. Bei Konflikten mit dem NoRisk-Client die genaue Fehlermeldung und latest.log sichern.

Die Vorschau stammt aus denselben Meshes und Pixeltexturen, ist aber kein Minecraft-Screenshot.
Lokal wurden alle 18 Java-Dateien erfolgreich mit Java 21 gegen den auf Yarn 1.21.11+build.4
umbenannten originalen Minecraft-Client und die angegebenen Fabric-API-/Loader-Bibliotheken
kompiliert; die Ressourcen und Mixin-Zielsignaturen wurden geprüft. Der vollständige Loom-/Gradle-Build
und der Live-Test im NoRisk Client bleiben noch aus.
