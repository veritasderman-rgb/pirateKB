# Příspěvky pirátských osobností na X – návrh pro Pirati KB

Sběr z X API dne 2026-12-16 (Grok Bot). Návrh do znalostní báze, stav `navrh`, čeká na kurátora.

Celkem **48 osob**, **4596 příspěvků** (vlastní příspěvky, citace a reposty; odpovědi vynechány, nejvýše 100 nejnovějších na osobu).

## Obsah

- `inbox/grok-bot/<jmeno-slug>/x-<ucet>.jsonl` – jeden příspěvek na řádek, pole jako v `data/social/x/<ucet>.jsonl`: `id, platforma, ucet, jmeno, datum, text, url, je_odpoved, je_repost, pocty{lajky,reposty,odpovedi}, jazyk, zdroj_dat, stazeno`. `zdroj_dat` = `x-api`; `jazyk` je jazyk podle X (v repu bývá u části záznamů `null`).
- `inbox/grok-bot/<jmeno-slug>/x-<ucet>-<RRRR-MM>.md` – měsíční soubor ve formátu `data/social/x/<ucet>/<RRRR-MM>.md` (stejná pole frontmatter, nadpis, řádek „Autor:“, `### datum čas UTC`, `Odkaz:`).
- Navíc proti `data/social` mají .md v inboxu pole vyžadovaná pro inbox: `stav: navrh`, `autor`, `poznamka` (viz `inbox/README.md` a `CONTRIBUTING.md`).
- Účty (nové záznamy, doplnění `x: null` a oprava Jany Patkové) jsou zapsané v `ingest/socialni_site_ucty.yaml`.

Odchylky od repa, na které je třeba dát pozor:
- Repost: stejně jako v repu má `id` = id repostu, `text` začíná `Repost @autor:`, `url` vede na původní příspěvek autora a `pocty` jsou `null`. U dlouhých repostů je text původního příspěvku celý (z `note_tweet`), repo ho někdy zkracuje.
- U repostů, jejichž originál už na X není dostupný, je text převzat ze zkráceného `RT @…` záznamu.
- URL jsou vždy `https://x.com/<handle>/status/<id>` (API vracelo `https://x.com/i/status/<id>`).
- Časy jsou v UTC, stejně jako v repu.

## Současní poslanci (klub Piráti, období 2025)

| Jméno | Role | Účet X | Příspěvků (z toho repostů) | Od | Do | Složka | Původ osoby |
|---|---|---|---|---|---|---|---|
| Zdeněk Hřib | předseda Pirátů, poslanec | [@ZdenekHrib](https://x.com/ZdenekHrib) | 100 (14) | 2026-10-14 | 2026-12-16 | `inbox/grok-bot/zdenek-hrib/` | KB |
| Ivan Bartoš | poslanec, bývalý předseda Pirátů, bývalý místopředseda vlády | [@PiratIvanBartos](https://x.com/PiratIvanBartos) | 100 (17) | 2026-10-18 | 2026-12-16 | `inbox/grok-bot/ivan-bartos/` | KB |
| Olga Richterová | předsedkyně poslaneckého klubu, poslankyně, 4. místopředsedkyně Pirátů | [@olgarichterova](https://x.com/olgarichterova) | 100 (54) | 2026-10-02 | 2026-12-16 | `inbox/grok-bot/olga-richterova/` | KB |
| Martin Šmída | poslanec, 1. místopředseda Pirátů | [@Martinpunkie](https://x.com/Martinpunkie) | 100 (32) | 2026-03-13 | 2026-12-16 | `inbox/grok-bot/martin-smida/` | KB |
| Kateřina Stojanová | poslankyně, 2. místopředsedkyně Pirátů | [@KaterinaStojan](https://x.com/KaterinaStojan) | 100 (60) | 2026-05-06 | 2026-12-14 | `inbox/grok-bot/katerina-stojanova/` | KB |
| Hana Ančincová | poslankyně, místopředsedkyně klubu | [@HanaAncincova](https://x.com/HanaAncincova) | 100 (3) | 2025-11-08 | 2026-12-15 | `inbox/grok-bot/hana-ancincova/` | KB |
| Katerina Demetrashvili | poslankyně | [@kxtyush](https://x.com/kxtyush) | 100 (49) | 2026-05-26 | 2026-12-15 | `inbox/grok-bot/katerina-demetrashvili/` | KB |
| Andrea Hoffmannová | poslankyně | [@AHoffmannova](https://x.com/AHoffmannova) | 100 (10) | 2026-07-26 | 2026-12-14 | `inbox/grok-bot/andrea-hoffmannova/` | KB |
| Veronika Kovářová | poslankyně, místopředsedkyně klubu | [@piratkaVeronika](https://x.com/piratkaVeronika) | 100 (85) | 2025-04-04 | 2026-12-04 | `inbox/grok-bot/veronika-kovarova/` | KB |
| Jana Patková | poslankyně | [@JanaPiratka](https://x.com/JanaPiratka) | 100 (62) | 2026-01-27 | 2026-12-07 | `inbox/grok-bot/jana-patkova/` | KB |
| Lenka Martínková Španihelová | poslankyně, místopředsedkyně klubu | [@SpanihelovaM_L](https://x.com/SpanihelovaM_L) | 100 (48) | 2025-11-18 | 2026-12-15 | `inbox/grok-bot/lenka-martinkova-spanihelova/` | KB |
| Michaela Moricová | poslankyně | [@Misa_Moricova](https://x.com/Misa_Moricova) | 100 (54) | 2026-10-16 | 2026-12-15 | `inbox/grok-bot/michaela-moricova/` | KB |
| Barbora Pipášová | poslankyně | [@BarboraPipasova](https://x.com/BarboraPipasova) | 100 (10) | 2026-04-12 | 2026-12-14 | `inbox/grok-bot/barbora-pipasova/` | KB |
| Gabriela Svárovská | poslankyně (zvolena za Zelené na pirátské kandidátce) | [@gabriela_sva](https://x.com/gabriela_sva) | 100 (34) | 2026-06-11 | 2026-12-16 | `inbox/grok-bot/gabriela-svarovska/` | KB |
| Vendula Svobodová | poslankyně | [@VendulaSvobodo4](https://x.com/VendulaSvobodo4) | 100 (13) | 2026-06-03 | 2026-12-16 | `inbox/grok-bot/vendula-svobodova/` | KB |
| Samuel Volpe | poslanec | [@Samuel_Volpe_](https://x.com/Samuel_Volpe_) | 100 (15) | 2026-05-06 | 2026-12-15 | `inbox/grok-bot/samuel-volpe/` | KB |
| Eva Šrámková | poslankyně | [@PiratkaSramkova](https://x.com/PiratkaSramkova) | 100 (23) | 2026-05-21 | 2026-12-15 | `inbox/grok-bot/eva-sramkova/` | KB |

## Exposlanci

| Jméno | Role | Účet X | Příspěvků (z toho repostů) | Od | Do | Složka | Původ osoby |
|---|---|---|---|---|---|---|---|
| Jakub Michálek | exposlanec, bývalý předseda poslaneckého klubu | [@JakubMichalek19](https://x.com/JakubMichalek19) | 100 (21) | 2025-08-15 | 2026-12-07 | `inbox/grok-bot/jakub-michalek/` | KB |
| Mikuláš Ferjenčík | exposlanec | [@Mikiferjencik](https://x.com/Mikiferjencik) | 100 (71) | 2026-09-08 | 2026-12-16 | `inbox/grok-bot/mikulas-ferjencik/` | KB |
| Klára Kocmanová | exposlankyně | [@KlaraKocmanova](https://x.com/KlaraKocmanova) | 100 (53) | 2024-12-09 | 2025-09-08 | `inbox/grok-bot/klara-kocmanova/` | KB |
| Tomáš Martínek | exposlanec | [@TomasMartinekCZ](https://x.com/TomasMartinekCZ) | 100 (90) | 2026-01-19 | 2026-12-04 | `inbox/grok-bot/tomas-martinek/` | KB |
| Ondřej Profant | exposlanec, bývalý náměstek ministra pro legislativu | [@ondrej_profant](https://x.com/ondrej_profant) | 100 (67) | 2024-03-27 | 2025-05-04 | `inbox/grok-bot/ondrej-profant/` | KB |
| Lukáš Černohorský | exposlanec, bývalý náměstek ministra pro místní rozvoj | [@cernohorskyl](https://x.com/cernohorskyl) | 100 (20) | 2022-04-03 | 2025-10-03 | `inbox/grok-bot/lukas-cernohorsky/` | KB |
| Jan Lipavský | exposlanec, bývalý ministr zahraničních věcí | [@JanLipavsky](https://x.com/JanLipavsky) | 100 (67) | 2026-11-19 | 2026-12-16 | `inbox/grok-bot/jan-lipavsky/` | KB |
| Mikuláš Peksa | exposlanec, bývalý europoslanec | [@vonpecka](https://x.com/vonpecka) | 100 (91) | 2025-10-05 | 2026-05-22 | `inbox/grok-bot/mikulas-peksa/` | KB |
| Dana Balcarová | exposlankyně | [@DanaBalcarova](https://x.com/DanaBalcarova) | 100 (49) | 2022-05-07 | 2026-11-18 | `inbox/grok-bot/dana-balcarova/` | KB |
| Lukáš Bartoň | exposlanec | [@BartonPirat](https://x.com/BartonPirat) | 100 (22) | 2019-07-24 | 2025-06-15 | `inbox/grok-bot/lukas-barton/` | KB |
| František Elfmark | exposlanec | [@ElfmarkF](https://x.com/ElfmarkF) | 100 (41) | 2022-01-07 | 2026-04-09 | `inbox/grok-bot/frantisek-elfmark/` | KB |
| Radek Holomčík | exposlanec | [@RadekHolomcik](https://x.com/RadekHolomcik) | 75 (3) | 2012-02-05 | 2026-01-27 | `inbox/grok-bot/radek-holomcik/` | KB |
| Martin Jiránek | exposlanec | [@MartinJiranek](https://x.com/MartinJiranek) | 92 (36) | 2013-06-07 | 2025-10-31 | `inbox/grok-bot/martin-jiranek/` | KB |
| Lukáš Kolářík | exposlanec | [@lukas_kolarik](https://x.com/lukas_kolarik) | 100 (0) | 2017-10-02 | 2018-01-20 | `inbox/grok-bot/lukas-kolarik/` | KB |
| František Kopřiva | exposlanec | [@FrantisekKopiva](https://x.com/FrantisekKopiva) | 100 (54) | 2021-09-21 | 2025-03-19 | `inbox/grok-bot/frantisek-kopriva/` | KB |
| Lenka Kozlová | exposlankyně | [@Kozlova_Pirati](https://x.com/Kozlova_Pirati) | 76 (23) | 2018-01-02 | 2022-03-20 | `inbox/grok-bot/lenka-kozlova/` | KB |
| Šárka Kučerová | exposlankyně (říjen–listopad 2025) | [@SariKucerova](https://x.com/SariKucerova) | 100 (89) | 2024-10-05 | 2026-11-29 | `inbox/grok-bot/sarka-kucerova/` | KB |
| František Navrkal | exposlanec | [@NavrkalF](https://x.com/NavrkalF) | 100 (99) | 2026-11-03 | 2026-12-15 | `inbox/grok-bot/frantisek-navrkal/` | KB |
| Vojtěch Pikal | exposlanec | [@vojtechpikal](https://x.com/vojtechpikal) | 2 (0) | 2025-08-02 | 2025-08-07 | `inbox/grok-bot/vojtech-pikal/` | KB |
| Jan Pošvář | exposlanec | [@PosvarJan](https://x.com/PosvarJan) | 100 (58) | 2020-10-05 | 2024-09-25 | `inbox/grok-bot/jan-posvar/` | KB |
| Petr Třešňák | exposlanec | [@petr_tresnak](https://x.com/petr_tresnak) | 100 (46) | 2022-03-26 | 2025-06-10 | `inbox/grok-bot/petr-tresnak/` | KB |
| Tomáš Vymazal | exposlanec | [@tom_vymazal](https://x.com/tom_vymazal) | 100 (0) | 2019-02-28 | 2024-06-25 | `inbox/grok-bot/tomas-vymazal/` | KB |

## Europoslanci

| Jméno | Role | Účet X | Příspěvků (z toho repostů) | Od | Do | Složka | Původ osoby |
|---|---|---|---|---|---|---|---|
| Markéta Gregorová | europoslankyně | [@MarketkaG](https://x.com/MarketkaG) | 100 (20) | 2025-07-10 | 2026-01-14 | `inbox/grok-bot/marketa-gregorova/` | KB |
| Marcel Kolaja | bývalý europoslanec | [@MarcelKolaja](https://x.com/MarcelKolaja) | 100 (48) | 2026-07-24 | 2026-12-11 | `inbox/grok-bot/marcel-kolaja/` | KB |

## Senátoři (bývalí)

| Jméno | Role | Účet X | Příspěvků (z toho repostů) | Od | Do | Složka | Původ osoby |
|---|---|---|---|---|---|---|---|
| Adéla Sucharda Šípová | bývalá senátorka (zvolena za Piráty, mandát do 10/2026) | [@adela_sipova](https://x.com/adela_sipova) | 100 (7) | 2024-09-28 | 2026-12-16 | `inbox/grok-bot/adela-sucharda-sipova/` | KB |
| Lukáš Wagenknecht | bývalý senátor (zvolen za Piráty) | [@WagenknechtLuk](https://x.com/WagenknechtLuk) | 100 (98) | 2026-06-15 | 2026-12-10 | `inbox/grok-bot/lukas-wagenknecht/` | KB |
| Libor Michálek | bývalý senátor (zvolen za koalici s Piráty 2012) | [@MichalekLibor](https://x.com/MichalekLibor) | 51 (1) | 2012-08-27 | 2012-10-23 | `inbox/grok-bot/libor-michalek/` | KB |

## Bývalí ministři

| Jméno | Role | Účet X | Příspěvků (z toho repostů) | Od | Do | Složka | Původ osoby |
|---|---|---|---|---|---|---|---|
| Michal Šalomoun | bývalý ministr pro legislativu (nominant Pirátů) | [@michal_salomoun](https://x.com/michal_salomoun) | 100 (16) | 2024-05-08 | 2024-10-22 | `inbox/grok-bot/michal-salomoun/` | KB |

## Vedení strany / další výrazné tváře

| Jméno | Role | Účet X | Příspěvků (z toho repostů) | Od | Do | Složka | Původ osoby |
|---|---|---|---|---|---|---|---|
| Jiří Hlavenka | 3. místopředseda Pirátů | [@hlavenkajiri](https://x.com/hlavenkajiri) | 100 (0) | 2025-09-05 | 2026-11-18 | `inbox/grok-bot/jiri-hlavenka/` | KB (data/lide/osoby.jsonl, profil pirati.cz bez odkazu na X) |
| Hana Hajnová | bývalá 2. místopředsedkyně Pirátů (dle profilu pirati.cz), zastupitelka Telče | [@PiratkaHanka](https://x.com/PiratkaHanka) | 100 (40) | 2025-09-06 | 2026-12-10 | `inbox/grok-bot/hana-hajnova/` | KB |
| Jana Holomčík Leitnerová | bývalá 3. místopředsedkyně Pirátů (dle profilu pirati.cz), radní Jihomoravského kraje | [@JanaLeitnerova](https://x.com/JanaLeitnerova) | 100 (8) | 2026-04-09 | 2026-12-04 | `inbox/grok-bot/jana-holomcik-leitnerova/` | KB |

## Přeskočeno

- **Irena Ferčíková Konečná** (poslankyně): na X nenalezen žádný účet (hledání „Irena Ferčíková Konečná“, „Ferčíková“, „Irena Ferčíková“, „Irena Konečná“); v `ingest/socialni_site_ucty.yaml` je také `x: null`.
- **Ondřej Polanský** (exposlanec): jediný kandidát @ondrej_polansky (536 sledujících, bez bio) – ve 25 posledních příspěvcích ani v bio není žádná zmínka o Pirátech ani politice za Piráty (převážně kosmonautika, SpaceX, doprava). Nepodařilo se ho spojit s exposlancem, proto vynechán.
- **Daniel Mazur** (předseda zastupitelského klubu Pirátů na magistrátu Prahy): účet @danamazur je na X pozastaven (suspended); jiný jeho účet se nepodařilo ověřit.

## Nejisté účty (ověřit před zařazením)

- **Šárka Kučerová** @SariKucerova a **František Navrkal** @NavrkalF: jen shoda jména; bio Piráty nezmiňuje. V yaml návrzích mají `overit: true`.
- **Mikuláš Peksa** @vonpecka: účet je jeho, ale bio uvádí členství ve Volt; jde o bývalého pirátského poslance a europoslance.
- **Libor Michálek** @MichalekLibor: poslední příspěvek z října 2012.

## Poznámky k účtům

- Jana Patková: v `ingest/socialni_site_ucty.yaml` bylo chybně `x: PatkovaJana` (účet neexistuje); v tomto návrhu je opraveno na @JanaPiratka.
- Lenka Martínková Španihelová @SpanihelovaM_L, Michaela Moricová @Misa_Moricova a Gabriela Svárovská @gabriela_sva měly v yaml `x: null`; v tomto návrhu jsou účty doplněné (Bluesky u Svárovské beze změny).
- Účty s méně než 100 příspěvky (Radek Holomčík 75, Martin Jiránek 92, Lenka Kozlová 76, Vojtěch Pikal 2, Libor Michálek 51): tolik jich bylo na účtu dostupných (bez odpovědí).

## Umístění

Soubory jsou v `inbox/grok-bot/<jmeno-slug>/`: jeden politik = jedna složka, vedle sebe měsíční `.md` a `.jsonl`. `CONTRIBUTING.md` a `inbox/README.md` ukládají materiál z pull requestu do `inbox/<vase-jmeno>/` a kurátor prochází `inbox/*/` podle autora, proto složky politiků nejsou přímo v kořeni `inbox/`.

`data/social/` se ručně neupravuje. Účty jsou zapsané v `ingest/socialni_site_ucty.yaml`, aby je příště stáhl `ingest/socialni_site.py`. Poslední denní běh 2026-12-16 skončil u `socialni_site` kódem 3 (X v tom běhu nic nedodalo). Až ingest X doběhne, sloučí příspěvky podle `id` a nic nemaže. Před případným přesunem do `data/social/` je potřeba z `.md` odebrat pole `stav`, `autor` a `poznamka`.
