# GeoChange NL — AI-ondersteunde mutatiedetectie van gebouwen uit luchtfoto's

*Onafhankelijk GeoAI-portfolioproject over veranderingsdetectie van gebouwen, ruimtelijke datakwaliteit en
vastgoedinformatiebeheer. De volledige Engelstalige documentatie staat in de [README](../README.md).*

## Doel
Laten zien hoe GeoAI het beheer van **geo-informatie** over gebouwen kan ondersteunen. Het project zoekt
mutaties door:
- luchtfoto's uit twee jaren te vergelijken (2022 en 2026);
- AI-detecties te vergelijken met de Basisregistratie Adressen en Gebouwen (BAG).

Het resultaat is een geprioriteerde lijst kandidaten voor **menselijke validatie**. Het model neemt geen
besluiten.

## Gebied en data
- **Studiegebied:** Leeuwesteyn, Leidsche Rijn (Utrecht), 250 × 250 m, EPSG:28992.
- **Luchtfoto's:** PDOK Luchtfoto 2022 en 2026, 8 cm (Beeldmateriaal Nederland, CC BY 4.0). De opnamedatum is
  alleen bekend als landelijk opnamevenster (januari–juni).
- **BAG-panden:** snapshot van 11 december 2026 (Kadaster, via PDOK).

## Aanpak
1. **Luchtfotoanalyse met SAM 3** (tekstprompt "building roof", zonder training en zonder BAG als invoer). Het
   model vond 29 AI-dakinstanties in 2022 en 34 in 2026.
2. **Mutatiedetectie 2022 → 2026.** Objecten worden gekoppeld met 2 m tolerantie voor het "omvallen" van daken,
   met groepen van het type n:m. Een onafhankelijke beeldvergelijking dient als extra bewijs.
3. **BAG-vergelijking.** De koppeling is veel-op-veel, met aparte velden voor ruimtelijke overeenkomst en
   BAG-status. Een gemiste detectie wordt nooit als "gesloopt" aangemerkt.
4. **Typologie van veranderingen:**
   - fysieke verandering mét footprintmutatie;
   - bouwvoortgang zonder footprintmutatie;
   - administratieve statusverandering;
   - tijdelijke bouwwerken;
   - segmentatiefouten.
5. **Kwaliteitsborging.** Checksums bewaken alle eerdere resultaten. Automatische classificatie, voorlopige
   interpretatie en menselijke validatie staan in gescheiden velden.

## Resultaten (automatische kandidaten)
- **40 veranderingsgroepen:**
  - 9 fysieke veranderingen met footprintmutatie, waaronder de sloop van een gebouw van 2.457 m². Dat wordt
    bevestigd door het BAG-record "Pand gesloopt".
  - 4 voltooiingen zonder footprintmutatie.
  - 2 tijdelijke bouwwerken.
  - 6 segmentatiefouten.
  - 6 onzekere objecten.
  - 13 ongewijzigde groepen.
- **331 BAG-panden:**
  - 117 komen goed overeen met de AI-detecties.
  - 134 zijn niet gedetecteerd, waarvan 105 kleiner dan 30 m² (een beperking van het model, geen BAG-fout).
  - 66 hebben de status "Bouw gestart" en zijn nog niet als dak zichtbaar.
- **Datakwaliteit:** voor de grote mutaties (sloop G1, nieuwbouw G8) bevatte de BAG-snapshot al de bijbehorende
  registraties. Een AI-score is geen nauwkeurigheidsmaat. Er wordt bewust geen nauwkeurigheid gerapporteerd
  zolang er geen gevalideerde referentieset is.

## Menselijke validatie (fase 6)
Ik heb **18 van de 81 reviewitems** zelf beoordeeld. Daarbij vergeleek ik de luchtfoto's van 2022 en 2026, de
SAM 3-detecties en de BAG-geometrie en -status in QGIS en op de interactieve kaart.
- **Herkomst van de oordelen.** Mijn oordelen staan in de CSV-export van de reviewtool. Die geldt als bron. De
  oordelen zijn ongewijzigd overgenomen in de QGIS-laag, na een back-up en met een logboek. Niets is aangevuld
  of verbeterd.
- **Items zijn geen onafhankelijke bevindingen.** Sommige items beschrijven hetzelfde object of perceel. De 18
  items beslaan **17 fysieke objecten op 13 locaties**: P001 ligt binnen de rij woningen G2; G8, P008 en P009 zijn
  drie bouwwerken op één "Bouw gestart"-pand; G5, G7 en G18 liggen op één bouwterrein.
- **Inhoud** (items / objecten / locaties):
  - **Fysieke veranderingen: 13 / 13 / 11.** Nieuwbouw of uitbreiding 11 / 11 / 9; sloop of verwijdering
    2 / 2 / 2, waaronder G1.
  - **Tijdelijke bouwwerken: 2 / 2 / 1** (bouwketen op één bouwterrein).
  - **AI-omissies: 4 / 3 / 3.** Eén rij woningen die SAM 3 in 2022 wel en in 2026 niet vond (P001 en G2 zijn
    dezelfde rij), en 2 nieuwe panden die het model ook miste. Een ontbrekende detectie betekent dus geen sloop.
  - **0 valse detecties.**
  - **1 object waarvan de aard uit luchtfoto's niet te bepalen is** (P002).
- **BAG.** De BAG was bij **14 items (11 locaties) consistent** met het luchtbeeld van 2026. Bij **17 items
  (12 locaties) is geen registeractie nodig**. Alleen voor P002 is de actie *bestaan/registratie
  controleren*, via BGT, AHN of een veldbezoek. Een BAG-fout is niet vastgesteld.
- **Vergeleken met de automatische kandidaten:**
  - 13 keer eens;
  - 2 keer een "onzekere" kandidaat opgelost;
  - 2 keer een ander aspect vastgelegd (nieuwbouw die ook door het model werd gemist);
  - 1 keer open gelaten;
  - 0 keer tegengesproken.
- **Wat dit niet zegt.** Dit zijn **tellingen van een doelgerichte, geprioriteerde selectie**, die ik als enige
  beoordelaar heb gemaakt terwijl ik het automatische resultaat kon zien. Het is **geen
  nauwkeurigheidsschatting** van het model of van de BAG. Daarvoor is een aselecte, onafhankelijk gevalideerde steekproef nodig.
- **Drempelgevoeligheid P001.** De automatische tekst "ook in 2022 niet gedetecteerd" is een drempeleffect:
  de AI-dekking in 2022 is 0,787 bij een drempel van 0,8. Bij een drempel van 0,75 of lager zou de tekst "ook in
  2022 gedetecteerd" luiden. De prioriteit (Hoog) verandert niet: die kwam uit de lage beeldgelijkenis
  (r = 0,32), terwijl het gebouw volgens mijn beoordeling in beide jaren staat.
- **Open aandachtspunten.** Mogelijke inconsistenties zijn gemarkeerd voor mijn eigen controle, zonder iets te
  wijzigen: lege velden voor beoordelaar en datum, P002 ("niet te bepalen" naast een beschrijving van een nieuw
  object), G5 (koppeling met een "Bouw gestart"-pand) en nog niet beoordeelde items die hetzelfde object of pand
  delen met beoordeelde items, zoals de rest van de rij woningen van P001.

**Casussen:**
1. **G1:** sloop, bevestigd door mijn beoordeling en door het BAG-record "Pand gesloopt".
2. **G8, P008 en P009:** nieuwbouw op een perceel met de status "Bouw gestart". De BAG liep in de pas met de
   werkelijkheid.
3. **P001 en G2:** een kandidaat met hoge prioriteit bleek een AI-omissie, geen registerfout.
4. **G10 en G40:** "onzekere" kleine objecten bleken nieuwe bijgebouwen.
5. **P002:** een zichtbaar object zonder BAG-pand. Luchtfoto's alleen zijn hier niet genoeg.

## Operationele relevantie
- **Voor GIS-professionals:** een reproduceerbare keten van AI-kandidaat naar geprioriteerde review, met
  voor/na-beeld, vaste keuzelijsten, stabiele ID's en een audittrail. De keten werkt in QGIS, in de browser en
  in een spreadsheet.
- **Voor vastgoedinformatiebeheer:** de waarde zit vooral in drie dingen:
  - bevestigen dat het register actueel is;
  - fysieke verandering, bouwvoortgang, tijdelijke bouwwerken en modelfouten uit elkaar houden, zodat een
    modelfout nooit tot een registermutatie leidt;
  - inspectietijd richten op de enkele objecten die een andere bron nodig hebben.
- **Voor organisaties met een grote vastgoedportefeuille:** zo'n keten kan een eerste selectie maken bij elke
  nieuwe luchtfotojaargang, onder vier voorwaarden:
  - AI dient als triage, niet als besluit;
  - de menselijke stap is ingebouwd;
  - de nauwkeurigheid wordt gemeten op een aselecte steekproef;
  - de keten wordt aangevuld met de eigen vastgoedregistraties.

## Opgeleverd
- **Reproduceerbaar Jupyter-notebook (fase 1–6)** en een Colab-notebook voor GPU-segmentatie.
- **Interactieve kaart** met beide beeldjaren, AI-detecties, BAG-status, veranderingskandidaten en
  voor/na-uitsneden.
- **Reviewtool** voor de menselijke validatie van 81 items, met CSV-export.
- **QGIS-project** met een bewerkbare validatielaag. Beoordeelde items (18) zijn gemarkeerd met ✓, ook op de
  interactieve kaart.
- **Validatiesynthese:** een vergelijking met de automatische kandidaten, samenvattende tabellen, twee figuren en
  vijf casussen.
- **Samenvattende figuur, README en bronvermelding**, inclusief licenties.

## Wat dit laat zien
- **Geo-informatie en GeoAI:** het combineren van open geodata (PDOK, BAG, luchtfoto's) met een modern
  segmentatiemodel.
- **Wetenschappelijke zorgvuldigheid:** omgaan met onzekerheid, datums, tolerantie en de verschillen tussen een
  dak en een geregistreerde omtrek.
- **Mens-in-de-lus:** AI als triage, gevolgd door menselijke validatie en registeractie. Dat sluit aan bij
  actualisatie, kwaliteitscontrole en vastgoedbeheer in de publieke sector.

*Licenties:* mijn eigen code valt onder MIT, mijn eigen teksten, figuurontwerp en handmatige oordelen onder
CC BY 4.0. De luchtfoto's (CC BY 4.0, naamsvermelding "Beeldmateriaal.nl") en de BAG (Public Domain Mark 1.0)
houden hun eigen licentie. Voor de met SAM 3 gemaakte AI-dakinstanties verleen ik geen eigen licentie, omdat de
status van modeluitvoer onder de SAM License van Meta niet vaststaat; een kopie van die licentie staat in
`licenses/`. Er zitten geen modelgewichten in de repository. Zie [LICENSES.md](../LICENSES.md).

*Transparantie:* ik heb de code en documentatie ontwikkeld met hulp van een AI-codeerassistent (Claude,
Anthropic). Ik bepaalde de doelen, ontwerpkeuzes en randvoorwaarden en heb de resultaten gecontroleerd. Alle
resultaten komen uit daadwerkelijk uitgevoerde code. De handmatige validatie heb ik zelf gedaan; de assistent
heeft mijn oordelen alleen geverifieerd, samengevat en mogelijke inconsistenties gemarkeerd.
