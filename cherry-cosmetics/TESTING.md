# Testplan (bitte nach dem ersten Build durchgehen)

Jede Kombination: Spiel starten > in Welt/Server joinen > Menü öffnen > Design wählen/ausrüsten > wechseln > ablegen > Elytra anlegen und fliegen > Spiel neu starten (Auswahl bleibt?).

| # | Mod-Kombination | Start | Menü (K) | Cape | Elytra | Neustart |
|---|---|---|---|---|---|---|
| 1 | Fabric API + Cherry | | | | | |
| 2 | + Sodium | | | | | |
| 3 | + Sodium + Iris (Shader an) | | | | | |
| 4 | + Lithium | | | | | |
| 5 | NoRisk Client-Profil 1.21.11 + Cherry | | | | | |
| 6 | NoRisk + eigenes NoRisk-Cape aktiv, dann Cherry ausrüsten/ablegen | | | | | |
| 7 | Taste ändern/Konflikt in Steuerung | | | | | |
| 8 | Normaler Server ohne Mod: andere Spieler sehen dein normales Cape | | | | | |

Bei Fehlern: `logs/latest.log` (Suche nach `cherrycosmetics`) an mich schicken.


## Zusätzlich: Hüte und Brillen
- Menü > Head: Straw Hat, Sombrero, Axolotl Hat ausrüsten > in F5 (3. Person) ansehen: sitzt der Hut auf dem Kopf?
- Menü > Face: Monocle (sollte vor dem linken Auge aus Spielersicht des Betrachters sitzen), 3D Glasses > sitzen sie vor den Augen?
- Schleichen, Kopf drehen, Elytra-Flug: bewegt sich alles mit dem Kopf?
- Ablegen: verschwindet das Teil wieder? Neustart: Auswahl bleibt?
- Wenn die Position nicht stimmt: Zahlen in `wearables/<id>.json` anpassen (Einheit = Pixel, y negativ = nach oben, z negativ = nach vorn).
