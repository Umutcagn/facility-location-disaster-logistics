# populations.csv — sources and checks

Columns: `plate,name,pop_2025,pop_2022` (81 rows, plate 1..81).

## pop_2025 — TÜİK ADNKS, 31 Dec 2025 (released 9 Feb 2026)
- Primary: Turkish Wikipedia "Türkiye'nin illeri", the main table column "Nüfus (2025)". It was fetched with the MediaWiki API:
  `https://tr.wikipedia.org/w/api.php?action=parse&page=T%C3%BCrkiye%27nin%20illeri&prop=wikitext&format=json&formatversion=2`
  (fetched 2026-12-03). That column cites TÜİK at https://veriportali.tuik.gov.tr/tr/press/53899 (archived https://web.archive.org/web/20260214200610/https://veriportali.tuik.gov.tr/tr/press/53899).
- Plate codes come from the "Plaka kodu" column of the same table.
- **Sum of the 81 rows: 86,092,168**, which exactly equals the published national total.
- Second table: Turkish Wikipedia "Nüfusuna göre Türkiye'nin illeri", 2025 column (cites https://nip.tuik.gov.tr/). All 81 values match the primary table exactly. Its 2024 column sums to 85,664,944, which also matches the national total. This table comes from the same encyclopedia, so it is not fully independent.
- Checked against sources outside Wikipedia:
  | Province | CSV 2025 | External figure | Source |
  |---|---|---|---|
  | İstanbul | 15,754,053 | 15,754,053 | caller-supplied TÜİK figure; news coverage of the 9 Feb 2026 release |
  | Ankara | 5,910,320 | 5,910,320 | caller-supplied TÜİK figure |
  | Bayburt / Tunceli / Ardahan | 82,836 / 85,083 / 90,392 | same | caller-supplied TÜİK figures |
  | Bursa | 3,263,011 | 3,263,011 | https://www.haberturk.com/bursa-haberleri/116530789-bursa-nufusu-binde-7-5-artarak-3-milyon-263-bini-gecti |
  | Konya | 2,343,409 | 2,343,409 | Habertürk, as reported in web-search results |
  | Antalya | 2,777,677 | 2,777,677 | 2026 news coverage of the release (web search) |
  | İzmir | 4,504,185 | 4,504,185 | 2026 news coverage (Sözcü, web search) |

  Note: one news site (gazetebirlik.com) printed a list that mixes 2024 and 2025 values, for example Konya 2,330,024. The CSV ignores it.

## pop_2022 — TÜİK ADNKS, 31 Dec 2022 (released 6 Feb 2023, before the earthquake)
- Source: a frozen past version of Turkish Wikipedia "Nüfusuna göre Türkiye'nin illeri", revision 29553342 (2023-04-07):
  `https://tr.wikipedia.org/w/index.php?oldid=29553342`
  (fetched with `action=parse&oldid=29553342`). Every row in that version is labelled with the year 2022, and the article cites the TÜİK bulletin https://data.tuik.gov.tr/Bulten/Index?p=Adrese-Dayali-Nufus-Kayit-Sistemi-Sonuclari-2022-49685.
- **Sum of the 81 rows: 85,279,553**, which exactly equals the published national total.
- Why this version was chosen: a later version (oldid 31185713, Jan 2024) sums to 85,286,553, which is 7,000 too many. The only difference is Van: 1,135,749 there versus 1,128,749 here. 1,128,749 is correct, because Van's 2021 figure of 1,141,015 (from the old "Türkiye'nin illeri" table, revision 31056892) minus the reported 2022 drop of 12,266 (https://www.habergazetesi.com.tr/van-ilinin-nufusu-ne-kadar) gives 1,128,749. An earlier version (oldid 29234231) mixed some 2021 values into the table and was rejected.
- Checked against sources outside Wikipedia (web search of 2022 release news, e.g. https://www.gazetevatan.com/galeri/turkiyenin-2022-yili-rakamlari-aciklandi-iste-nufusu-en-az-ve-en-kalabalik-olan-illeri-2084347 and https://www.dunya.com/gundem/istanbulun-nufusu-15-milyon-907-bin-951-kisiye-ulasti-haberi-685071):
  İstanbul 15,907,951; Bayburt 84,241; Tunceli 84,366; Ardahan 92,481; Gümüşhane 144,544; Kilis 147,919. All six match the CSV.

## Caveats
- No TÜİK table was downloaded directly, because the data portal pages could not be fetched as plain tables. Each column is still tied to TÜİK by three checks: the national total matches exactly, it matches a second table, and at least 6 provinces match sources outside Wikipedia.
- Hakkâri is written "Hakkari", the spelling TÜİK uses.
