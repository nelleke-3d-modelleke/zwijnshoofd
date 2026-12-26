# Café & Vestzaktheater Het Zwijnshoofd – FreeCAD-model

<a href="https://nelleke-3d-modelleke.github.io/zwijnshoofd/"><img src="https://raw.githubusercontent.com/nelleke-3d-modelleke/.github/main/profile/beeld/logo.png" align="right" width="130" alt="Nelleke 3D Modelleke"></a>

**[Vlieg rond dit model in je browser](https://nelleke-3d-modelleke.github.io/zwijnshoofd/)**

![Café & Vestzaktheater Het Zwijnshoofd](renders/geheel.png)

Café en vestzaktheater Het Zwijnshoofd, Moeregrebstraat 18 in Bergen op Zoom. Een wit gepleisterd, breed voorhuis met okergele lijsten, een inrijpoort en daarboven een zwijnskop. De familie Denissen runt het café sinds 1880; achter het voorhuis kwam in 2008 het vestzaktheater, aan een binnenplaats met galerij en een achtkantig traptorentje. Het model toont de buitenkant met de binnenplaats. Het interieur zit er niet in.

- `model/Zwijnshoofd.FCStd` – mm, x = oost, y = noord, z = 0 = NAP +6,22 m (straat bij de poort), oorsprong = hart van de BAG-omtrek.
- `scripts/`: `bouw.sh`, `inkleuren.py`, `renders.sh`.

## Bronnen
Foto's van de straatgevel, de poort en de binnenplaats (bekeken en opgemeten, niet opgenomen), laserhoogte, luchtfoto's en het gebouwenregister. De volledige lijst met makers, licenties en ophaaldatum staat in [`referentie/RECHTEN.md`](referentie/RECHTEN.md).

## Maten
- Omtrek: gebouwenregister (BAG). Dakvorm en hoogten: laserhoogte (AHN).
- Straatgevel: foto en luchtfoto samen teruggerekend. Reken op ongeveer 5 cm; aan de lijsten en dakkapellen op 10 cm.
- Daken, tuinmuur en parasols: luchtfoto's van 2021 tot en met 2026.
- Poort, lijst, letters, zwijnskop en doorrit: foto's van de poort. Reken op ongeveer 5 cm, in de doorrit op 10 cm.
- Zijgevel met lijst, rond raam en muurgedicht: een foto vanaf de straat, teruggerekend op ongeveer 10 cm. De topgevel ligt volgens de laserhoogte ongeveer 25 cm terug.
- Torentje, zaalgevel, galerij en achtergevel van het voorhuis: twee foto's van de binnenplaats, teruggerekend op ongeveer 5 cm. De hoogte van de windvaan klopt met de laserhoogte.

## Aangenomen
- De cafédeur aan de straat en de indeling van de ramen; op de foto zijn die maar schuin te zien.
- De gevel van de zaal aan de steeg en de zijden van het torentje die op geen foto staan.
- De maten en plaats van de lage ramen en panelen achter in de galerij, op ongeveer 25 cm.
- De luiken van de zaal staan in het model open. Op de foto zijn ze dicht. Dat ze naar binnen draaien is een aanname.
- De vergulde kop op het torentje is op de foto klein. De vorm is benaderd.
- De tafels en parasols; een van de twee parasols is ingeklapt om de galerij te laten zien.
- De rechterwand van de doorrit staat op geen foto en is leeg gelaten. Reclameborden zijn weggelaten. Het schilderij in de doorrit is alleen aangeduid.
- Het paneel boven de poort heeft dezelfde onderwerpen als het echte: speelkaarten, schapen, een stel, twee trekpaarden, trapgevels, een biljart en een boek. Het is nagetekend met `scripts/schildering.py` en geen foto van het origineel. Het origineel is het werk van de maker, van wie de naam ons niet bekend is. Weet je het? Laat het weten.
- De diepte van de kabelkast aan de zijgevel en het deel van de zijgevel dat buiten de foto valt.
- De biernaam op het ovale uithangbord is weggelaten. Er staat hier Café Zwijnshoofd.

## Licentie
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.nl): vrij te gebruiken en aan te passen met naamsvermelding (*nelleke-3d-modelleke*), niet commercieel. Gemaakt met hulp van Claude.

Het muurgedicht 'de stad spreekt' op de zijgevel is van Jabik Veenbaas en het paneel boven de poort is naar het werk van een ons onbekende maker. Ze staan in het model omdat ze op straat te zien zijn en vallen niet onder deze licentie.

Uitgezonderd zijn ook gegevens van anderen, die hun eigen voorwaarden houden: hoogtekaart AHN en BAG (open data), luchtfoto's van Beeldmateriaal.nl via PDOK (CC BY 4.0, uitsnede) en buurpanden 3DBAG (CC BY 4.0, 3D geoinformation / 3DGI). Foto's van anderen zijn niet opgenomen.

## Bijwerken
Het FreeCAD-bestand in `model/` is de bron. Na een push leest GitHub het opnieuw in en werkt het de [pagina op de site](https://nelleke-3d-modelleke.github.io/zwijnshoofd/) bij. De beelden in `renders/` maak je zelf opnieuw met de [tooling](https://github.com/nelleke-3d-modelleke/tooling). Let op: `bouw` maakt het model opnieuw uit de scripts en overschrijft wijzigingen die met de hand in FreeCAD zijn gedaan.
