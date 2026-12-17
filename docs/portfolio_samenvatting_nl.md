# GeoChange NL: AI-ondersteunde veranderingsdetectie van gebouwen uit luchtfoto's

*GeoAI-project gericht op het detecteren van veranderingen aan gebouwen, het beoordelen van ruimtelijke
datakwaliteit en het ondersteunen van vastgoedinformatiebeheer. De volledige Engelstalige documentatie staat in de
[README](../README.md).*

## Doel

Organisaties die gebouwen beheren hebben actuele en volledige registergegevens nodig. Nieuwe luchtfoto's met de
hand naast een register leggen kost veel tijd. In dit project doet AI de eerste ronde en neemt een mens het
besluit. Ik zoek veranderingen aan gebouwen op twee manieren:

- door luchtfoto's uit 2022 en 2026 met elkaar te vergelijken;
- door AI-detecties te vergelijken met de Basisregistratie Adressen en Gebouwen (BAG).

Het resultaat is een geprioriteerde lijst kandidaten voor menselijke validatie. Het model neemt geen besluiten.

## Gebied en data

- Studiegebied: Leeuwesteyn, Leidsche Rijn (Utrecht), 250 × 250 m, EPSG:28992.
- Luchtfoto's: PDOK Luchtfoto 2022 en 2026, 8 cm (Beeldmateriaal Nederland, CC BY 4.0). De opnamedatum is alleen
  bekend als landelijk opnamevenster (januari–juni).
- BAG-panden: snapshot van 11 december 2026 (Kadaster, via PDOK).

## Aanpak

1. Segmentatie met SAM 3 (tekstprompt "building roof", zonder training en zonder BAG als invoer). Het model vond
   29 AI-dakinstanties in 2022 en 34 in 2026.
2. Veranderingsdetectie 2022 → 2026. Objecten worden gekoppeld met 2 m tolerantie voor het "omvallen" van daken,
   in groepen van het type n:m. Een onafhankelijke beeldvergelijking dient als extra bewijs.
3. BAG-vergelijking. De koppeling is veel-op-veel, met aparte velden voor ruimtelijke overeenkomst en BAG-status.
   Een gemiste detectie wordt nooit als "gesloopt" aangemerkt.
4. Typologie. Elke veranderingsgroep valt in één domein: fysieke verandering met footprintmutatie, fysieke
   verandering zonder footprintmutatie (bouwvoortgang), tijdelijk bouwwerk, onzeker, segmentatiefout of geen
   verandering. De BAG-status staat daar als aparte context naast.
5. Kwaliteitsborging. Checksums bewaken alle eerdere resultaten. Automatische classificatie, voorlopige
   interpretatie en menselijke validatie staan in gescheiden velden.

## Resultaten (automatische kandidaten)

Van de 40 veranderingsgroepen zijn er 9 een fysieke verandering met footprintmutatie, waaronder de sloop van een
gebouw van 2.457 m², die wordt bevestigd door het BAG-record "Pand gesloopt". Verder zijn er 4 voltooiingen
zonder footprintmutatie, 2 tijdelijke bouwwerken, 6 segmentatiefouten, 6 onzekere objecten en 13 ongewijzigde
groepen.

Van de 331 BAG-panden komen er 117 goed overeen met de AI-detecties. 134 zijn niet gedetecteerd, waarvan 105
kleiner dan 30 m²; dat is een beperking van het model, geen BAG-fout. 66 hebben de status "Bouw gestart" en zijn
nog niet als dak zichtbaar.

Voor de grote veranderingen (sloop G1, nieuwbouw G8) bevatte de BAG-snapshot al de bijbehorende registraties.
Een AI-score is geen nauwkeurigheidsmaat, en zolang er geen gevalideerde referentieset is, rapporteer ik geen
nauwkeurigheid.

## Menselijke validatie

Ik heb 18 van de 81 reviewitems zelf beoordeeld. Daarbij vergeleek ik de luchtfoto's van 2022 en 2026, de
SAM 3-detecties en de BAG-geometrie en -status in QGIS en op de interactieve kaart. Mijn oordelen staan in de
CSV-export van de reviewtool, die als bron geldt. Ze zijn ongewijzigd overgenomen in de QGIS-laag, na een back-up
en met een logboek; niets is aangevuld of verbeterd.

Items zijn geen onafhankelijke bevindingen, omdat sommige hetzelfde object of perceel beschrijven. De 18 items
beslaan 17 fysieke objecten op 13 locaties: P001 ligt binnen de rij woningen G2; G8, P008 en P009 zijn drie
bouwwerken op één "Bouw gestart"-pand; G5, G7 en G18 liggen op één bouwterrein.

Inhoud (items / objecten / locaties):

- Fysieke veranderingen: 13 / 13 / 11, waarvan nieuwbouw of uitbreiding 11 / 11 / 9 en sloop of verwijdering
  2 / 2 / 2 (waaronder G1).
- Tijdelijke bouwwerken: 2 / 2 / 1 (bouwketen op één bouwterrein).
- AI-omissies: 4 / 3 / 3. Eén rij woningen die SAM 3 in 2022 wel en in 2026 niet vond (P001 en G2 zijn dezelfde
  rij), en 2 nieuwe panden die het model ook miste. Een ontbrekende detectie betekent dus geen sloop.
- Valse detecties: 0.
- Niet te bepalen uit luchtfoto's: 1 object (P002).

De BAG was bij 14 items (11 locaties) consistent met het luchtbeeld van 2026. Bij 17 items (12 locaties) is geen
registeractie nodig. Alleen voor P002 is de actie "bestaan/registratie controleren", via BGT, AHN of een
veldbezoek. Een BAG-fout heb ik niet vastgesteld.

Vergeleken met de automatische kandidaten was ik het 13 keer eens, loste ik 2 keer een "onzekere" kandidaat op,
legde ik 2 keer een ander aspect vast (nieuwbouw die ook door het model werd gemist), liet ik 1 item open en sprak
ik het automatische resultaat 0 keer tegen. Dit zijn tellingen van een doelgerichte, geprioriteerde selectie,
die ik als enige beoordelaar heb gemaakt terwijl ik het automatische resultaat kon zien. Het is geen
nauwkeurigheidsschatting van het model of van de BAG; daarvoor is een aselecte, onafhankelijk gevalideerde
steekproef nodig.

De automatische tekst bij P001, "ook in 2022 niet gedetecteerd", is een drempeleffect: de AI-dekking in 2022 is
0,787 bij een drempel van 0,8. Bij een drempel van 0,75 of lager zou de tekst "ook in 2022 gedetecteerd" luiden.
De prioriteit (Hoog) verandert niet: die kwam uit de lage beeldgelijkenis (r = 0,32), terwijl het gebouw volgens
mijn beoordeling in beide jaren staat.

Enkele mogelijke inconsistenties heb ik voor mijn eigen controle gemarkeerd, zonder iets te wijzigen: lege velden
voor beoordelaar en datum, P002 ("niet te bepalen" naast een beschrijving van een nieuw object), G5 (koppeling met
een "Bouw gestart"-pand) en nog niet beoordeelde items die hetzelfde object of pand delen met beoordeelde items,
zoals de rest van de rij woningen van P001.

Casussen:

1. G1: sloop, bevestigd door mijn beoordeling en door het BAG-record "Pand gesloopt".
2. G8, P008 en P009: nieuwbouw op een perceel met de status "Bouw gestart". De BAG liep in de pas met de
   werkelijkheid.
3. P001 en G2: een kandidaat met hoge prioriteit bleek een AI-omissie, geen registerfout.
4. G10 en G40: "onzekere" kleine objecten bleken nieuwe bijgebouwen.
5. P002: een zichtbaar object zonder BAG-pand. Luchtfoto's alleen zijn hier niet genoeg.

## Toepassing

Voor GIS-werk laat het project een reproduceerbare keten zien van AI-kandidaat naar geprioriteerde review, met
voor/na-beeld, vaste keuzelijsten, stabiele ID's en een audittrail. De keten werkt in QGIS, in de browser en in
een spreadsheet.

Voor vastgoedinformatiebeheer zit de waarde vooral in het bevestigen dat het register actueel is, in het uit
elkaar houden van fysieke verandering, bouwvoortgang, tijdelijke bouwwerken en modelfouten (zodat een modelfout
nooit tot een registermutatie leidt) en in het richten van inspectietijd op de enkele objecten die een andere
bron nodig hebben.

Een organisatie met een grote vastgoedportefeuille zou zo'n keten kunnen gebruiken voor een eerste selectie bij
elke nieuwe luchtfotojaargang, onder vier voorwaarden: AI dient als triage en niet als besluit; de menselijke
stap is ingebouwd; de nauwkeurigheid wordt gemeten op een aselecte steekproef; en de keten wordt aangevuld met de
eigen vastgoedregistraties.

## Opgeleverd

- Een reproduceerbaar Jupyter-notebook (fase 1–6) en een Colab-notebook voor de GPU-segmentatie.
- Een interactieve kaart met beide beeldjaren, AI-detecties, BAG-status, veranderingskandidaten en
  voor/na-uitsneden.
- Een reviewtool voor de menselijke validatie van 81 items, met CSV-export.
- Een QGIS-project met een bewerkbare validatielaag; de 18 beoordeelde items zijn daar en op de kaart herkenbaar
  gemarkeerd.
- Een validatiesynthese: vergelijking met de automatische kandidaten, samenvattende tabellen, twee figuren en
  vijf casussen.
- Een samenvattende figuur, de README en een overzicht van bronnen en licenties.

## Licenties

Mijn eigen code valt onder MIT, mijn eigen teksten, figuurontwerp en handmatige oordelen onder CC BY 4.0. De
luchtfoto's (CC BY 4.0, naamsvermelding "Beeldmateriaal.nl") en de BAG (Public Domain Mark 1.0) houden hun eigen
licentie. Voor de met SAM 3 gemaakte AI-dakinstanties verleen ik geen eigen licentie, omdat de status van
modeluitvoer onder de SAM License van Meta niet vaststaat; een kopie van die licentie staat in `licenses/`. Er
zitten geen modelgewichten in de repository. Openstaande licentievragen staan in [LICENSES.md](../LICENSES.md).

## Transparantie

Ik heb de code en documentatie ontwikkeld met hulp van een AI-codeerassistent (Claude, Anthropic). Ik bepaalde de
doelen, ontwerpkeuzes en randvoorwaarden en heb de resultaten gecontroleerd. Alle resultaten komen uit
daadwerkelijk uitgevoerde code. De handmatige validatie heb ik zelf gedaan; de assistent heeft mijn oordelen
alleen geverifieerd, samengevat en mogelijke inconsistenties gemarkeerd.
