# Strauss Jura — Pilotage IR, caissons ESP32 (dual)

Caissons paramétriques imprimables 3D pour un système de pilotage d'un poêle
**Strauss Jura** par émission infrarouge, avec mesure de température
intérieure **et** extérieure (lien sans fil ESP-NOW entre les deux boîtiers).

![Vue d'ensemble dual indoor/outdoor](renders/dual_overview.png)

---

## Architecture matérielle

| | INDOOR (salon) | OUTDOOR (façade) |
|---|---|---|
| Rôle | Maître IR + IHM | Esclave capteur extérieur |
| MCU | ESP32 DevKit-C | ESP32 DevKit-C |
| Capteur T° / HR | DHT22 (aspiration interne) | DHT22 (sous casquette anti-pluie) |
| Émetteur IR | LED IR 940 nm, ⌀5 mm (face avant) | — |
| IHM | LCD 16×2 (fenêtre 72×26 mm) + 2 boutons ⌀12 mm + LED état ⌀5 mm | — |
| Liaison | ESP-NOW maître ↔ esclave | ESP-NOW vers indoor |
| Alimentation | USB micro (face arrière) | USB micro (face latérale, à étanchéifier) |
| Cible IP | IP54 (indoor) | **IP65** (extérieur, joint EPDM renforcé) |

Côté firmware : `esp_now.h` côté ESP32, `OnDataRecv()` côté indoor pour
recevoir la T° extérieure, `IR_LED_PIN = 23` côté indoor pour piloter le poêle.

---

## Dimensions externes

| | L (W) | P (D) | H | Épaisseur paroi |
|---|---|---|---|---|
| INDOOR  | 105 mm | 32 mm | 80 mm | 2,5 mm |
| OUTDOOR |  70 mm | 40 mm | 50 mm | 3,0 mm |
| Cap (capot vissé) | adapté au boîtier | — | 5 mm | — |

Joint EPDM logé dans une gorge périphérique. Le capot se ferme avec :
- INDOOR  : **4 vis M3 × 8** sur inserts laitons taraudés ⌀5,5 mm.
- OUTDOOR : **6 vis M3 × 8** (4 angles + 2 milieux des longueurs) — étanchéité IP65.

---

## Spécificités outdoor (IP65)

- Gorge joint **5 × 2 mm** + lèvre périphérique.
- Grille DHT22 = **3 fentes horizontales** sous une **casquette pluie**
  (overhang 6 × 2 mm) — labyrinthe air/eau.
- 2 oreilles de fixation murale (vis ⌀4 mm, entraxe 5 mm depuis le bord haut).
- L'USB micro doit être bouché (presse-étoupe ou silicone neutre) en service.

![6 vues outdoor](renders/outdoor_6views.png)

---

## Nomenclature (BOM)

| Réf | Qté | Description |
|---|---|---|
| MCU-01 | 2 | ESP32 DevKit-C (30 broches) |
| SEN-01 | 2 | DHT22 (température + HR) |
| OPT-01 | 1 | LED IR 940 nm, ⌀5 mm (TSAL6400 ou équivalent) — indoor |
| OPT-02 | 1 | Résistance limitation IR (≈ 100 Ω, à valider selon LED) |
| DSP-01 | 1 | LCD 1602 caractères (ouverture 72 × 26 mm) — indoor |
| BTN-01 | 2 | Bouton poussoir ⌀12 mm (façade indoor) |
| LED-01 | 1 | LED témoin ⌀5 mm (centre façade indoor) |
| INS-01 | 10 | Insert laiton M3 chauffant ⌀5,5 mm × 4 mm (4 indoor + 6 outdoor) |
| SCR-01 | 10 | Vis M3 × 8 mm tête cylindrique |
| SEA-01 | 2 | Joint EPDM ⌀3 mm, longueur selon périmètre |
| GLA-01 | 1 | Presse-étoupe M8 ou silicone neutre — outdoor USB |

Câblage / firmware ESP32 : voir dépôt séparé du firmware Strauss (à venir).

---

## Paramètres d'impression 3D recommandés

| | INDOOR | OUTDOOR |
|---|---|---|
| Matière | PLA ou PETG | **PETG** (UV + thermique) |
| Hauteur de couche | 0,20 mm | 0,20 mm |
| Murs | 3 périmètres | 4 périmètres |
| Remplissage | 25 % gyroïde | 35 % gyroïde |
| Supports | uniquement sur fentes DHT22 si imprimé orienté façade vers le haut | idem + casquette pluie |
| Adhérence | Brim 5 mm | Brim 8 mm |
| Orientation | Fond sur le plateau | Fond sur le plateau |
| Post-traitement | aucun | brossage gorge joint, vérifier pose EPDM |

> **Astuce** : poser les inserts laitons à la panne fer à souder T° 220 °C,
> sans forcer, jusqu'à fleur de surface.

---

## Fichiers fournis

```
cao/
├── strauss_indoor_v4.FCStd    # FreeCAD éditable
└── strauss_outdoor_v4.FCStd
stl/
├── strauss_indoor_v4.stl      # prêt à imprimer
├── strauss_outdoor_v4.stl
└── strauss_cap_v4.stl         # capot générique 4-vis (variante 6-vis à finaliser)
renders/
├── dual_overview.png
└── outdoor_6views.png
src/
└── generate_dual.py           # script générateur FreeCAD headless
```

---

## Régénérer la CAO depuis la source

```bash
# Pré-requis : FreeCAD ≥ 0.21 (ou AppImage 1.x extraite)
# Adapter FREECAD_LIB si freecad n'est pas sur le PATH système
export FREECAD_LIB=/usr/lib/freecad-python3/lib   # ou chemin de l'AppImage extraite
freecadcmd src/generate_dual.py
```

Les fichiers sont écrits dans `/tmp/v4_indoor.*` et `/tmp/v4_outdoor.*`
(à recopier dans `cao/` et `stl/` si vous souhaitez les versionner).

Tous les paramètres dimensionnels sont en haut du script
(`W, D, H, WALL, LIP_W, LIP_H`, etc.) — modifiez-les puis relancez.

---

## Statut & roadmap

- [x] Boîtier indoor v4 (volume utile validé pour ESP32 + LCD + DHT22)
- [x] Boîtier outdoor v4 (gorge IP65, casquette pluie, oreilles fixation)
- [x] STL prêts à imprimer
- [ ] Cap dédié 6-vis pour outdoor (le cap fourni est la variante 4-vis)
- [ ] Validation imprimée + test étanchéité (douche 10 min, IP65)
- [ ] Mise à jour du firmware ESP-NOW dans un repo séparé

---

## Licence

- **CAO et code générateur** (`cao/`, `stl/`, `src/`, `renders/`) : **MIT**
  (voir [LICENSE](LICENSE)).
- **FreeCAD** lui-même est distribué sous **LGPL-2.1+**. Ce dépôt ne
  redistribue pas FreeCAD ; il fournit uniquement des fichiers générés
  avec FreeCAD et un script Python qui l'utilise. Voir
  <https://www.freecadweb.org/> pour télécharger FreeCAD.

---

## Contribuer

Issues et PRs bienvenues — en particulier pour :
- variantes dimensionnelles (autres LCDs, autres ESP32),
- cap 6-vis outdoor,
- retours d'impression réelle (réglages slicer testés).
