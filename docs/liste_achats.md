# Liste d'achats — Fast line tracker (à jour au 30 novembre 2026)

## Déjà en main
Nano ESP32, TB6612FNG (remplacé une fois), 2 moteurs TT + roues, 5 capteurs de ligne Keyestudio,
HC-SR04, matrice de DEL 8x8 Keyestudio (HT16K33, I2C), modules Keyestudio **potentiomètre**, **bouton** et **LED RGB**
(résistances déjà sur le module), batterie externe USB (power bank), breadboard demi-format, imprimante 3D Bambu Lab (plateau 256 x 256 mm).

## À acheter / à récupérer
| Qté | Pièce | Pourquoi | Où |
|---|---|---|---|
| 1 | Roue folle à bille (15 à 25 mm de haut) | 3e appui du robot ; cale à imprimer ensuite | Amazon.ca, Abra |
| 1 | Condensateur 470 µF (≥ 16 V) — facultatif mais conseillé | Entre VM et GND du TB6612 (évite que le Nano redémarre quand les moteurs démarrent) | Local du cégep |
| 2 | Condensateurs 0,1 µF — facultatifs | Bornes des moteurs (parasites) | Local du cégep |
| 1 lot | Fils Dupont femelle-mâle 30 cm (~15) + 20-25 cm (~10) | Modules et matrice de la console arrière (passent sous la plaque) et capteurs | Local / Amazon.ca |
| 1 | TB6612FNG de rechange (conseillé) | Le canal B a déjà lâché | Abra, Mouser, Amazon.ca |
| 2 | Résistances 1 kΩ + 2 kΩ | Seulement si le HC-SR04 doit passer en 5 V (diviseur ECHO) | Local du cégep |

## Visserie (châssis v3.2)
Les entretoises sont taraudées : **pas besoin de M3 x 40**. Toute la visserie tient dans 2 kits :
- **Kit M3** avec au moins les longueurs 10 et 12 mm, écrous et rondelles (ex. : kit de 420 vis M3 x 6/8/10/12/16/20/25 mm sur Amazon.ca).
- **Kit M2** qui va jusqu'à **25 mm** (ex. : Kalote 541 pièces M2 x 4/6/8/10/12/16/20/25 mm sur Amazon.ca). La plupart des kits M2 s'arrêtent à 20 mm : vérifier que le 25 mm est inclus. Sinon, un petit sachet de M2 x 25 ou M2 x 30 à part.

Des vis M3 ordinaires se vissent directement dans les trous de 2,8 mm imprimés (le PLA se taraude tout seul) : pas besoin de vis autotaraudeuses spéciales.

| Qté | Vis | Écrous / rondelles | Où | Calcul |
|---|---|---|---|---|
| 4 | **M2 x 25** (ou x 30) | 4 écrous M2 | Moteurs sur leurs supports | support 4 + moteur 19 + écrou 1,6 = 24,6 mm |
| 4 | M2 x 8 (facultatif, sinon serre-câbles) | 4 écrous M2 | Circuit du HC-SR04 sur son support | support 3 + circuit 1,6 + écrou 1,6 |
| 4 | **M3 x 12** | 2 rondelles | Entretoises de la barre : 2 par le dessus de la plaque, 2 par le dessous de la barre (avec rondelle) | vissées directement dans l'entretoise |
| 12 | **M3 x 10** | 12 écrous | Capteurs sur la barre (10), support HC-SR04 sur la plaque (2) | barre 5 + circuit 1,6 + écrou 2,4 = 9 mm |
| 4 | **M3 x 12** | 6 écrous | Pattes de la console (2) ; matrice sur la console (2, avec 1 écrou de plus chacune comme entretoise) | patte 4 + plaque 4 + écrou 2,4 = 10,4 mm |
| 3 | **M3 x 10** | 3 rondelles | Modules bouton, potentiomètre et RGB (vissés dans la console) | La rondelle est nécessaire : le trou des modules (~4,8 mm) est presque aussi large que la tête de vis |
| 4 | **M3 x 10** | — | Cale de roue folle : 2 dans la plaque, 2 pour la roue folle (à confirmer selon ses trous) | |

**Total :** 4 x M2 x 25, (4 x M2 x 8), 19 x M3 x 10, 8 x M3 x 12, environ 18 écrous M3, 4 à 8 écrous M2, 5 rondelles M3. Prévoir quelques vis de réserve.

| Autre | Usage |
|---|---|
| 1 paquet de petits serre-câbles | Fils des moteurs, câble de la batterie, fils sous la plaque |
| 1 bande de velcro adhésif | Batterie externe |

## Plus nécessaire
Batterie 2S 18650 + boîtier + chargeur, interrupteur séparé, buck 5 V, diviseur de batterie, barre WS2812B, écran OLED, relais,
LED RGB 5 mm et ses résistances 220 Ω / 100 Ω (remplacées par le module LED RGB Keyestudio), vis M3 x 40 (entretoises taraudées).

## Liens trouvés
- Kit M3 420 pièces (6 à 25 mm) : https://www.amazon.ca/-/fr/Kit-420-assortiment-boulons-%C3%A9crous/dp/B0GTKB7BGR
- Kits M2 avec 25 mm (ex. Kalote 541 pièces) : https://www.amazon.ca/m2-bolt/s?k=m2+bolt
- M2 x 30 à part (uxcell, 20 vis + écrous) : https://www.amazon.ca/M2x30mm-Socket-Knurled-Screws-Bolts/dp/B015A31EVK
- Abra Electronics (Montréal) : https://abra-electronics.com
