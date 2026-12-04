# JBM Systems: hemsida (jbmsystems.se)

Konsultbolaget JBM Systems AB (org.nr 559394-4274, Stockholm/Haninge). Fyra utvecklare
(Malik Musovic, Bari Hisham, Johan Marbinah och sedan 2026-12-01 Sylwester Liljegren, AI-ingenjör / dataingenjör) med 4–7 års
erfarenhet från bland annat Tietoevry, HiQ, Softronic och Forefront. Målet är att vinna uppdrag som underkonsult via konsultmäklare och
ramavtalsleverantörer, framför allt mot offentlig sektor. Kontakt: kontakt@jbmsystems.se.
Alla fyra är svenska medborgare, kan säkerhetsprövas och jobbar hybrid eller på plats (bekräftat 2026-11-28 för
Malik, Bari och Johan, 2026-12-01 för Sylwester).
Johan och Sylwester har AI-102 (Microsoft Certified: Azure AI Engineer Associate).
Det står i "Fakta för avrop" (raderna Säkerhet, Certifiering och Plats och språk) och i profilerna (rutan "Säkerhet och plats").
Antal års erfarenhet visas per person på teamkorten (`team.y`, samma text som `years` i profilerna; beslut 2026-12-01,
ersätter beslutet 2026-11-30 att inte visa det). Alltid generellt "X+ års erfarenhet", och kompetensområdena på raden under
(`team.c`, samma text som `focus` i profilerna, t.ex. "Data / AI"). Inga årstal i hero eller som stora tal.

## Struktur

- `src/template.html`: **källan**. All HTML, CSS och JS ligger i en fil. Redigera bara den här.
- `src/404.html`: sidan som GitHub Pages visar för adresser som saknas (absoluta sökvägar). `src/static/`: `robots.txt` och
  `sitemap.xml`, kopieras som de är.
- `src/assets/*.jpg`: porträtt (600 px, kvadratiska, svartvita på mörk bakgrund), källa för profil-PDF:erna. Genereras av
  `scripts/portraits_bw.py` från originalfotona i `src/assets/original/`: frilägger med rembg och rensar kanten, gör
  svartvitt med samma ljus och kontrast i ansiktet, skalar och placerar så att ansiktena blir lika stora och sitter på samma
  ställe (ansiktsrutan per person står i `FACE`, mät om med `--detect`), lägger alla på samma mörka bakgrund med
  röd/bärnstensglöd och tonar ut kroppen mot botten på samma höjd. Där originalet är beskuret vid halsen (Sylwester, Bari)
  förlängs kroppen inne i övertoningen. Omgjort 2026-12-04 på Johans begäran ("lite ojämna").
  Bari har en mjukare ton (`SOFT`: mer rött i gråskalan, lägre kontrast, ljusare skuggor och ljusare runt ögonen; samma
  bakgrund som de andra), beslut 2026-12-04, Johan: han såg "lite evil" ut. Namn efter skriptet gör bara de porträtten
  (`python3 scripts/portraits_bw.py bari`). Alla fyra gjorda ljusare 2026-12-04 kväll (Johan: "lite för mörkt"; ljusare
  skuggor och mellantoner i `TONE`, övertoningen `FADE` börjar längre ned), med samma bakgrund som förut.
  `src/assets/*.webp`: samma porträtt i 520 px för sidan (genereras av `scripts/portraits.py`). Kör båda och sedan
  `scripts/profiles.py` om ett foto byts. `src/assets/azure.png`: Azure-loggan i färg (128 px).
  `src/assets/logo.svg`, `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`: loggan och ikonerna (genereras av `scripts/logo.py`).
  `src/assets/og.png`: delningsbilden 1200 × 630 (genereras av `scripts/og.py`; kör den om rubriken i hero eller loggan ändras).
- `scripts/build.py`: bygger hela sajten till `dist/` (ignoreras av git): `index.html` med loggan som SVG-kod (`{{LOGO}}`,
  färg via currentColor) och `azure.png` som base64, `404.html`, `img/*.webp`, `fonts/`, ikonerna, `og.png`, `robots.txt`,
  `sitemap.xml` och `profiler/`. Porträtten och typsnitten är egna filer sedan 2026-12-03 (sidan gick från 660 till 110 kB).
- `scripts/logo.py`: bygger loggan av glyferna i `src/fonts` (kräver `pip install fonttools brotli playwright`) och skriver
  filerna i `src/assets` och `brand/`. Kör den om loggan ändras; rita inte om loggan för hand.
- `brand/`: loggfiler att använda utanför sidan: `jbm-logo-svart.svg`/`-vit.svg` (ljus/mörk bakgrund), `jbm-systems-*.svg`
  (med SYSTEMS, för anbud, CV-mallar och mejlsignatur), `jbm-ikon.svg`/`-512.png` och `jbm-profilbild.png`/`jbm-avatar-200.png`
  (LinkedIn).
- **Loggan** (beslut 2026-12-03, förslag B, ersätter `jbm.` med röd punkt): "jbm" i Hanken Grotesk 600 där pricken över j:et
  är en röd kvadrat (#e5352b), ingen punkt efter. Ikonen/favicon är j:et med röd prick på en mörk ruta (#151515). Loggan
  står i menyn, sidfoten (liten och stor) och i profil-PDF:erna.
- `profiler/*.pdf`: ensidiga konsultprofiler per person, på svenska och engelska. Genereras från
  `src/profiles.json` med `python3 scripts/profiles.py` (kräver Playwright) och checkas in.
  `src/fonts/` har typsnitten (OFL) som bäddas in i PDF:erna.

Efter varje ändring: `python3 scripts/build.py`, sedan `python3 -m http.server -d dist 8000` och öppna http://localhost:8000
(direkt från fil laddar webbläsaren inte typsnitten). Kontrollera både ljust och mörkt läge samt SV/EN, och mobil.

## Hur sidan fungerar

- **Design:** "Paneler" (2026-11-30, upplägget inspirerat av modulai.io, inte deras text, bilder eller utseende).
  Mörk hero i full bredd och full skärmhöjd (inga marginaler eller rundade hörn, 2026-12-01; sidfoten likadant, kant i kant, 2026-12-03) med röd/bärnstensglöd, stora rubriker i Hanken Grotesk 400 med tät spärr, etiketter i JetBrains Mono
  (utan röd ruta och utan nummer, beslut 2026-12-03: den röda kvadraten hör till loggan; referensbladen är inte heller numrerade längre), sektioner byggda av rundade paneler (12 px radie och mellanrum), knappar med 8 px radie.
  Mörka ytor (hero, referensbladen, bokningen, sidfoten) är svarta i båda lägena.
  Innehållet ligger i `.wrap` med maxbredd 1440 px och 4vw marginal (bredare sedan 2026-12-01). Sektionerna har `padding-block:clamp(56px,6vw,96px)`.
  Accentfärg röd `#e5352b` för interaktion (hover, fokus, bokningen), i loggan, för punkterna i listorna under Anlita oss
  och för understrykningen på textlänkarna (`.cvl`). Små rubriker (`.eb`) och värdena efter "Gjort för" är röda med
  text-tokenen `--red` (#c42b22 ljust, #f25a4f mörkt; `--dkred` #f25a4f på svarta ytor), eftersom #e5352b inte klarar AA
  som liten text (färgvariant 1, beslut 2026-12-03 kväll; ersätter beslutet samma dag att inte ha röd text). Grå text (`--grey` #66665f ljust, #8e8e88 mörkt) klarar WCAG AA; axe-core ger 0 fel i ljust, mörkt och mobil.
  Rubriker h2 `clamp(34px,4.2vw,60px)`, max 22ch. En taggstil överallt (`.tags`, mono versaler med 1 px ram och 4 px radie).
  Copy: rubrik på 3–8 ord och högst två korta meningar per sektion.
- **Menyn** (2026-12-01, beteendet hämtat från modulai.io): en flytande halvgenomskinlig ruta centrerad
  överst (`.pill`, mörk med 50 % täckning, blur och mättnad, som frostat glas; beslut 2026-12-03 kväll, variant A, ersätter 90 %
  och 66 %. Texten i menyn är vit med en svag skugga (`text-shadow`) så att den klarar AA även över vita ytor; gå inte under 50 %.
  Valt språk har ljusare bakgrund) med loggan, länkar i JetBrains Mono versaler, SV/EN, temaknapp och "Kontakta oss" (EN "Contact us"). Alla andra knappar och länkar till bokningen säger "Boka introsamtal"
  (EN "Book an intro call"), en och samma text (beslut 2026-12-03).
  Alla kontroller i menyn har samma höjd (42 px) och radie (6 px) och inga egna ramar. "Kontakta oss" är en ljus, fylld knapp utan röd ruta (beslut 2026-12-03).
  Överst och när man scrollar uppåt syns hela menyn. Scrollar man nedåt förbi hero fälls den ihop till bara
  loggan (klassen `min`, `.pfold` animeras med `grid-template-columns`); hover eller tangentbordsfokus fäller ut
  den igen. Under 900 px: loggan och knappen "Meny", som öppnar en panel med länkarna; scrollar man nedåt glider hela
  rutan undan och kommer tillbaka när man scrollar uppåt. "Meny" ligger före länkarna i DOM:en så att tabbordningen blir
  rätt. Fokusringen i menyn ritas innanför kontrollerna (annars klipps den). Första tabbstoppet är "Hoppa till innehållet".
- **Hero** (omgjord 2026-12-04 på Johans begäran, mindre text, upplägget inspirerat av modulai.io men egen bakgrund):
  bara rubriken (stor som hos modulai: `clamp(48px,10.4vw,176px)`, beslut 2026-12-04), en rad i mono under (`hline`, "Fyra utvecklare i Stockholm. Uppdrag som underkonsult eller direkt.")
  och till höger på samma rad knapparna "Boka introsamtal" och "Se referenser". Ingen etikett ovanför rubriken
  ("JBM Systems AB · Stockholm" togs bort), ingen ingress och inga faktarader (säkerhetsprövning, AI-102, plats och
  "Fakta för avrop ↓" togs bort; det står i Fakta för avrop). Inga årstal här.
  Bakgrunden är ett **datalandskap** i `<canvas class="hgrid">`: ett rutnät av små kvadrater (som pricken i loggan) på ett
  plan i perspektiv, lutat så att det stiger åt höger, där höjden kommer från brus som rullar mot betraktaren. Topparna och
  rutorna nära glöden blir bärnstensfärgade, enstaka rutor röda, och var tolfte sekund sveper en ljusare våg genom fältet.
  Landskapet reser sig ur mörkret när sidan laddas, följer musen lite och är svagare nere till vänster där texten står.
  Bakom landskapet ligger en **rutnätshimmel** (beslut 2026-12-04, Johan: "mer kongruent med det till höger"; ersätter
  datastoftet med lösa prickar som liknade stjärnorna hos modulai): ett glest rutnät av samma små kvadrater som landskapet,
  med raderna i samma lutning, där ljuset följer ett långsamt drivande brus som moln av data. Enstaka punkter tänds och
  slocknar (bärnsten nära glöden) och korta datapaket löper längs raderna. Starkare åt höger mot glöden, svagare nedåt.
  Samma landskap och himmel finns i **sidfoten** (`.fland`, lägre, bakom den stora loggan) och reser sig när sidfoten
  syns första gången, med en glöd nere till höger (`.fglow`). Koden är en funktion, `scape(canvas, foot)`.
  Ritas bara när hero (eller sidfoten) syns och fliken är aktiv (högst 30 bilder/s, glesare rutnät om enheten inte klarar 16 bilder/s).
  Med `prefers-reduced-motion` ritas en stillbild; utan JS syns bara glöden.
  Glöden (`.hglow`, röd och bärnsten) tonas och växer fram när sidan laddas (`glowIn`: från 0 till full täckning och från 35 % storlek,
  2,4 s easeOutExpo, bärnstenen 0,35 s efter den röda; beslut 2026-12-03, Johan) och driver sedan långsamt (`drift`). Ingen animering med `prefers-reduced-motion`.
- **Sektioner i ordning:** hero, teknikbandet (statiskt vitt band i full bredd med tolv loggor och namn), Tjänster ("Från data till drift.", fyra kort: AI och språkmodeller, Data och integration, Systemutveckling, Plattform och DevOps.
  Korten (beslut 2026-12-04, inspirerat av modulai.io/offering men egna färger och motiv) ligger 2 × 2 (en kolumn under 760 px),
  är låga (`min-height:clamp(300px,24vw,360px)`, lägre under 1100 och 760 px; sänkta 2026-12-04, Johan: för mycket luft)
  och har ett kornigt färgsken från högerkanten som zoomas in när kortet syns (`.sg`, 2,2 s, 120 ms mellan korten). Fyra
  himlakroppar: AI = förmörkelse (mörk kärna, ring av eld), data = sol, systemutveckling = röd glöd, plattform = grå planet
  med bärnstensring. Färgstoppen står i `SG`, kortens bakgrund i `--s1`–`--s4` per läge och skenets styrka i `--sgo`
  (svagare i mörkt läge). Skenen ritas i canvas (brus i övergångarna) när besökaren närmar sig Tjänster. Överst roller,
  sedan rubrik med lite luft emellan, och längst ned text och "Gjort för" (mörkare röd `--sred` så att det klarar AA på de
  ljusa korten; beställarna med stor bokstav, "Statlig myndighet, A-kassa", beslut 2026-12-04).
  Tjänsten heter "Plattform och DevOps", inte "Plattform och drift" (beslut 2026-12-03): vi driftar som konsulter i kundens team,
  men erbjuder inte drift och förvaltning som bolag med jour, SLA eller hosting. "Går i drift" i hero betyder i produktion), Teamet (före referenserna så att CV:na syns tidigt), Konsultreferenser (fyra referensblad,
  ett per person, + Fler uppdrag), Anlita oss (tre lika kort med samma upplägg: för vem, en lista över vad som ingår och en rad + länk längst ned, alltid med pilen →;
  underleverantör först, AI-förstudie med fast pris, team; beslut 2026-12-03 + "Fakta för avrop" (`#fakta`), Kontakt med bokning.
- **Fakta för avrop** (omtag 2026-12-03): ett datablad med ram på sidans bakgrund, inte en fjärde panel. Till vänster rubrik
  och en rad (knappen "Kopiera som text" togs bort 2026-12-03 kväll, beslut av Johan).
  Till höger rader med etikett och värde som på referensbladen; en kolumn under 1100 px. Ordning:
  Roller (konturtaggar `.roles`), Bolag (namn, org.nr och "Stockholm", inte Haninge),
  Säkerhet, Certifiering, Plats och språk, Profiler och CV, Kontakt. Säte och Avtal är inte egna rader längre (avtalen står
  under "Som underleverantör").
- **Scrollanimering** (2026-12-03, beteendet hämtat från modulai.io på Johans begäran, egen kod): rubrikerna (h1, h2)
  glider upp ord för ord bakom en mask (`.rw`, 0,85 s, easeOutCirc `cubic-bezier(.075,.82,.165,1)`, 50 ms mellan orden),
  små rubriker i mono (`.eb`) och raden under rubriken i hero (`.hline`) tonas fram tecken för tecken (`.rc`, 0,1 s, 10 ms mellan tecknen; den riktiga
  texten ligger kvar i `.sr` för skärmläsare), och knappar, kort och paneler glider upp (`.rb`, 0,8 s, korten 80 ms
  efter varandra). Allt står pausat tills elementet syns (`.rv` får `.in` av en IntersectionObserver; i hero direkt). `reveal()` körs efter
  varje `setLang`, eftersom språkbytet skriver om texterna. Ingen animering med `prefers-reduced-motion`, vid utskrift eller utan JS.
- **Omladdning** (beslut 2026-12-03, Johan): sidan börjar alltid överst när den laddas om. `history.scrollRestoration` är
  `manual`, och vid omladdning tas ankaret i adressen bort (utom `#en`), så att webbläsaren inte hoppar ned till där man var
  eller till `#teamet`. En ny länk med ankare (t.ex. `/#fakta`) hoppar som vanligt.
- **Tema:** ljust/mörkt via `body[data-mode]` med explicita CSS-variabler (inte bara
  `prefers-color-scheme`). Valet sparas i localStorage inom try/catch.
- **Språk:** svenska är standard. Engelska ligger i objektet `EN` (nycklar = `data-t`-attribut).
  Svenska texter läses från DOM:en till `SV`. Ny text: lägg `data-t="nyckel"` på elementet och
  lägg till nyckeln i `EN`. Språkbytet byter också sidans titel och menyns etikett. Språkvalet sparas bara när någon
  klickar på SV/EN (inte vid sidladdning), så sidan behöver ingen kakbanner.
- **Typsnitt:** Hanken Grotesk och JetBrains Mono från `src/fonts` (ligger i `dist/fonts`), inte från Google Fonts, så att
  besökarnas IP-adresser inte skickas till Google.
- **Sökning och delning:** titel "JBM Systems | Konsulter inom AI, data och plattform i Stockholm", beskrivning,
  canonical, Open Graph och Twitter-kort med `og.png`, JSON-LD (Organization med org.nr), favicon som filer,
  `robots.txt`, `sitemap.xml` och en egen 404-sida.
- **Innehåll som data:** `svc` (tjänster, `r` = roller som avrop brukar skrivas med, visas som "Offereras som",
  EN "Roles", `g` = vilka beställare vi gjort det för, hämtat ur referenserna, "Gjort för", EN "Delivered for"), `BAND` (teknikbandet:
  statiskt band under hero med etiketten "Teknik vi arbetar med", vitt i ljust läge och grått i mörkt. Tolv
  loggor med namnet bredvid (Java, React och Power BI ska synas för mäklare som söker på nyckelord; Google Cloud ersatte Spring Boot 2026-12-01 så att det blir tolv; Docker ersatte Kafka 2026-12-03, beslut av Johan; AWS står kvar på hans begäran, fast AWS ännu inte står i någon profil), alltid i
  varumärkesfärg (färgvariant 1, 2026-12-03; tidigare i textfärg med färg vid hover) (`COL`; Java har Javas orange). Fullständiga tekniklistor står i profilerna, inte på sidan (inga långa buzzword-listor). Ingen karusell (beslut 2026-12-01).
  `ICONS` har SVG-banorna och `COL` varumärkesfärgerna, bara för loggorna i `BAND`), `cases` (fyra konsultreferenser, en per person, som
  referensblad, som i ett anbud: `d` = en mening om uppdraget (beslut 2026-12-03, detaljerna står i profilerna), `b` = beställare anonymiserad som i profilen, `w`/`r` = konsult och roll, 
  `per` = period ("2024–" visas som "Sedan 2024"), `res` = resultat bara där profilen säger något, `k` = teknik, `s` = profilens filnamn för knappen
  "Johans profil (PDF)"), `more` (Fler uppdrag: en tabell med kolumnerna Beställare, Uppdrag, Konsult (litet runt
  porträtt och förnamn) och Period under en rubrik i Hanken; under 1100 px står beställaren ovanför uppdraget och under 760 px
  blir varje rad ett litet kort; beslut 2026-12-04). Alla är hämtade ur profilerna. Inga stora tal; siffrorna
  står i texten. `team` (`y` = år av erfarenhet, `o` = en rad om personen). Uppdragen gjordes av oss som anställda hos arbetsgivarna, inte i
  JBM Systems, och det står under rubriken tillsammans med att referenser med kontaktpersoner lämnas på begäran.
- **Porträtt:** WebP-filer i `img/` (laddas lazy, en gång, och återanvänds i bokningen). Visas mindre (max 260 px,
  kvadratiska; under 600 px liggande teamkort med 88 px porträtt). Svartvita, frilagda och på samma mörka bakgrund med
  röd/bärnstensglöd, även i profil-PDF:erna (beslut 2026-12-04, Johan; ersätter färgporträtten från 2026-12-03, eftersom
  originalfotona har helt olika bakgrunder).
- **CV:** varje person i teamet har knappen "Profil (PDF)" (konturknapp, så att bara bokningen har fyllda knappar), som
  laddar ner den publika profilen (språk följer SV/EN), och bredvid den en ikonknapp till personens LinkedIn (`team.li`,
  öppnas i ny flik). Länken "Begär fullständigt CV" är borttagen (beslut 2026-12-03); att fullständiga CV lämnas på
  begäran står i Fakta för avrop. LinkedIn-länkarna står bara på sidan, inte i profil-PDF:erna.
  Profilerna har inga personliga kontaktuppgifter och inga slutkundsnamn utöver de som redan
  står på sidan. Fullständiga CV:n med kunder och referenser skickas bara på begäran.
- **Bokning:** `CAL_LINK = 'jbmsystems/introsamtal'` bäddar in Cal.com inline i `#calembed`. Cal.com laddas först när
  besökaren närmar sig Kontakt (900 px före), klickar på en bokningslänk eller kommer till `#kontakt` direkt.
  Om Cal.com inte laddat efter 8 s visas ett eget reservkort (kalender + tider) som skickar
  förfrågan via mailto. Reservkortet ska spegla Cal.com: 30 min, Cal Video, tider enligt `WIN`
  (samma veckoschema som i Cal.com) och `OVR` (samma date overrides; dagar utan tider går inte att välja), 90 dagar framåt, tidszon Europe/Stockholm.

## Cal.com (konto jbmsystems)

- Event "Introsamtal", 30 min, plats Cal Video. Tillgänglighet varierar per veckodag med luckor och kvällstider
  (mån 9–11, 13–16, 18–21; tis 10–12, 14–17, 19–21; ons 9–10:30, 13:30–16:30, 18:30–20:30;
  tors 9:30–11:30, 14–16, 17:30–20; fre 9–12, 13:30–15; lör 10–12, 17–19; sön 13–15, 18–20:30), Europe/Stockholm.
  Date overrides (slumpade 2026-11-28) för 30 nov–20 dec: 1 och 9 dec helt stängda, enstaka tider borttagna
  30 nov, 4, 6, 10, 14, 18 och 20 dec. Efter 20 dec gäller bara veckoschemat. Lägg in nya overrides
  i Cal.com och i `OVR` i template.html samtidigt.
  ingen gräns för hur långt fram man kan boka. 24-timmarsformat, veckan börjar på måndag.
- Kalender: one.com via CalDAV, krockkontroll aktiv. Bokningar hamnar i one.com-kalendern.
- Teams: beskrivningen säger att kunden kan skicka en Teams-inbjudan till kontakt@jbmsystems.se.

## Deploy

- GitHub Pages via `.github/workflows/deploy.yml`: kör `scripts/build.py` och publicerar `dist/`.
- Varje push till `main` går live på https://jbmsystems.se/ (kopplad 2026-12-01).
  `www.jbmsystems.se` och https://jbmsystems.github.io/ skickar vidare dit.
- Domänen: DNS ligger hos one.com (DNS-inställningar → DNS-post). Egna poster: fyra A-poster för
  `jbmsystems.se` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`,
  CNAME `www` → `jbmsystems.github.io` och TXT `_github-pages-challenge-jbmsystems` (domänen är
  verifierad under organisationens Settings → Pages, så ingen annan kan använda den på GitHub).
  one.coms standardposter för A stängdes av automatiskt. MX, DKIM (`*._domainkey`), SPF (TXT `jbmsystems.se`) och
  DMARC (TXT `_dmarc.jbmsystems.se`) är one.coms standardposter för mejlen: rör dem inte. SPF och DMARC slogs på
  2026-12-03 så att mejlen inte hamnar i skräpposten.
- Custom domain `jbmsystems.se` och Enforce HTTPS (påslaget 2026-12-02, http skickas till https) är satta
  under repots Settings → Pages. Ingen CNAME-fil behövs i repot, eftersom sidan publiceras med GitHub Actions.
- Repot är publikt (krav för gratis GitHub Pages). Lägg aldrig in lösenord, tokens eller
  interna anteckningar här.

## Regler för innehåll och copy

- Ton: rak, personlig, från riktiga människor. **Inte säljig, inte "cringe".**
- Skriv aldrig att bolaget är "litet".
- Kunder anonymiseras på sidan (beslut 2026-12-03): beställare som bransch eller typ ("Statlig myndighet", "Bank"),
  inga detaljer som pekar ut vem det är, och ingen arbetsgivare på referensbladen eller i "Fler uppdrag" (bara år).
  Arbetsgivarna står kvar som bakgrund i hero och på teamkorten, och i profil-PDF:erna som i ett vanligt CV.
- Priser: inga priser och inget "gratis" eller "rabatterat" på sidan (beslut 2026-12-03). Förstudien säger
  "Fast pris, offert efter ett första samtal" och introsamtalet kallas kostnadsfritt. Rabatt på en första pilot ges i offerten.
- Inga påhittade siffror, kunder eller citat. Allt ska gå att stå för.
- **Loggor:** bandet visar teknikloggor från Simple Icons (beslut 2026-11-28). Azure är den officiella
  färgloggan som ägarna skickade (`src/assets/azure.png`, visas via `IMG` i template.html; i färg även
  i bandet). AWS, Power BI,
  Azure DevOps, OpenAI (för Azure OpenAI) och LinkedIn (teamkorten) är hämtade från `simple-icons@10.0.0`, eftersom de är
  borttagna i senare versioner. Javas kaffekopp är hämtad från `simple-icons@6.23.0` av samma skäl
  (inte Duke-maskoten från `openjdk`, beslut 2026-12-03). Docker är hämtad från `simple-icons@10.0.0` (färg #2496ED). Klartecken för Microsoft- och AWS-loggorna finns enligt ägarna.
  Rita inte egna versioner av varumärkesloggor, hämta dem från ett ikonbibliotek eller officiell källa.
- Sidan riktar sig främst till mäklare och ramavtalsleverantörer: "Som underleverantör" står först under
  Anlita oss. Skriv inte "Inga mellanhänder" och länka inte till frilansare (underleverantörer får ofta inte
  anlita egna underleverantörer).
- Medvetet borttaget, lägg inte tillbaka: sidolinjal med siffror, ez.gg, AI-flödesexemplet,
  "Hämtat från våra uppdrag, inte från en önskelista.", "Calm on the surface, order under the hood",
  tjänsten "AI i utvecklingsteamet" och eldriftsanalysen för lastbilsflottor (båda borttagna 2026-11-30),
  den rullande logokarusellen i hero (ersatt av det statiska bandet 2026-12-01), sektionen Arbetssätt och
  teknikpanelen under Tjänster (båda borttagna 2026-12-03: de upprepade AI-förstudien och teknikbandet), panelen
  "I korthet" under bandet (borttagen 2026-12-03: allt står i Fakta för avrop och i AI-förstudien), etiketten
  "JBM Systems AB · Stockholm", ingressen och faktaraderna i hero (borttagna 2026-12-04).

## Att göra

- Byt den gamla loggan (`jbm.` med röd punkt) där den finns kvar utanför sidan, t.ex. profilbilderna på GitHub och
  LinkedIn. Använd `brand/jbm-profilbild.png`. (Cal.com är bytt 2026-12-03.)
- Nya porträtt tagna på samma sätt (samma avstånd, ljus och vinkel, med axlarna med), körda genom `scripts/portraits_bw.py`.
  Dagens porträtt är jämnade, men Malik (långt bort, förstorat) och Sylwester (beskuren vid halsen, kroppen förlängd)
  bygger på svaga original.
- Johans AI-102-badge (Credly) när den finns.
