# AFAD context: how Türkiye's disaster logistics is organised, and what it means for this model

This note sets the depot-location model against how AFAD (Afet ve Acil Durum Yönetimi Başkanlığı, the national Disaster and Emergency Management Authority) actually runs relief logistics. Every claim has a source. Anything we could not check against a primary document is marked **[unverified]**. The research was done on 3 December 2026.

The depot list behind this note is [`data/afad_depots_verified.csv`](../data/afad_depots_verified.csv).

---

## (a) How AFAD disaster logistics is organised

### The response plan (TAMP)

The national response framework is the **Türkiye Afet Müdahale Planı (TAMP)**. It was put into force by Presidential Decision No. 6053 (*Resmî Gazete* 31954, 15 September 2022). The official text is at <https://www.resmigazete.gov.tr/eskiler/2022/09/20220915-28.pdf>. AFAD publishes a text version at <https://www.afad.gov.tr/kurumlar/afad.gov.tr/e_Kutuphane/Planlar/TAMP.pdf>, which uses the post-2021 ministry names. The page numbers below refer to that AFAD PDF.

- **Four services** (p. 23–25). Response is organised into the Operations, Information and Planning, Logistics and Maintenance, and Finance and Administration services.
- **Logistics and Maintenance Service** (p. 25). It has three working groups:
  - **Ayni Bağış, Depo Yönetimi ve Dağıtım Grubu** (in-kind donations, warehouse management and distribution). The lead partner is the Ministry of Family and Social Services. The group sets distribution criteria, collects donations in pre-designated warehouses, sets up forward distribution points and runs aid distribution centres (p. 50).
  - **Teknik Destek ve İkmal Grubu** (technical support and supply). The lead partner is the Ministry of Transport and Infrastructure, covering heavy machinery, fuel and repairs (p. 50).
  - **Uluslararası Destek ve İşbirliği Grubu** (international support and cooperation). AFAD leads it (p. 51).
- **Shelter and food sit in the Operations Service, not in logistics.** AFAD leads the **Afet Barınma Grubu** (shelter group) and the Turkish Red Crescent (Kızılay) leads the **Afet Beslenme Grubu** (food group) (p. 24 organisation chart). AFAD's own relief stock (tents, blankets, kitchen sets) serves the shelter function.
- **72-hour self-sufficiency.** At response levels 2–4, deployed teams must be self-sufficient for at least 72 hours in personnel, vehicles, shelter, food and hygiene (p. 25).
- **Response levels** (p. 19–20):
  - S1: local means suffice.
  - S2: first-group support provinces mobilise.
  - S3: first- and second-group provinces plus national capacity.
  - S4: international support is also requested.
- **Support-province table (Ek-2, p. 59 onward).** Every province has a pre-assigned "1st group" (regional and neighbouring) and "2nd group" list of support provinces. These provinces move to the disaster area without waiting for instructions. This table is AFAD's own answer to "who serves whom", so it is a natural benchmark for the model's allocation.

### The depot network (as of end-2025)

AFAD's 2025 activity report is at <https://www.afad.gov.tr/kurumlar/afad.gov.tr/e_Kutuphane/Kurumsal-Raporlar/2026/AFAD_2025-I%CC%87dare-Faaliyet-Raporu.pdf>. Note that the filename uses a decomposed "İ" and only this encoded URL works.

**Network size.** The report gives *"27 adet lojistik depo ve 56 cep/destek depo"* (printed p. 59). Figure 6, "AFAD Lojistik Depoları", maps both kinds.

**Responsible unit.** The depots are run by the **Geçici Barınma ve Lojistik Depo Yönetimi Dairesi Başkanlığı** (Temporary Shelter and Logistics Depot Management Department), under the General Directorate of Recovery.

**History.**
- **2013 plan.** AFAD planned 27 depots, choosing provinces by hazard, expected damage, transport access and population (AA via Son Dakika, 25.10.2013: <https://www.sondakika.com/guncel/haber-afet-malzemeleri-27-ilde-depolanacak-5215437/>). This is the source of the 27-province list the project used until now.
- **2019.** Rize depot completed. "Cep" (pocket/support) depots were set up in every province without a regional depot (2019 report, p. 58: <https://www.afad.gov.tr/kurumlar/afad.gov.tr/e_Kutuphane/Kurumsal-Raporlar/AFAD-2019-Idare-Faaliyet-Raporu1.pdf>).
- **10 February 2021.** İstanbul depot opened, bringing the regional count to 27 (2021 report, p. 77: <https://www.afad.gov.tr/kurumlar/afad.gov.tr/e_Kutuphane/Kurumsal-Raporlar/2021-idare-faaliyet-raporu.pdf>).

**Current 27 regional depots.** We read these from the icons on Figure 6 of the 2025 report and Figure 9 of the 2024 report. The two maps agree:

Adana, Adıyaman, Afyonkarahisar, Aksaray, Ankara, Antalya, Balıkesir, Bursa, Denizli, Diyarbakır, Düzce, Elazığ, Erzincan, Erzurum, İstanbul, Kahramanmaraş, Kastamonu, Kırıkkale, Manisa, Muğla, Muş, Rize, Samsun, Sivas, Tekirdağ, Van, Yalova.

**Difference from the secondary list.**
- İstanbul and Rize are in the official list but not in the 2013 list.
- Hatay and Kocaeli are in the 2013 list but appear only as cep/support depots on the official maps.
- The Yalova/Kocaeli assignment comes from a low-resolution map and is the least certain entry.
- No public document lists depot addresses or capacities. The map icon is the only official per-province evidence we found.

**Targets** (indicator "Lojistik depo sayısı (kümülatif)", which counts regional and support depots together):
- 81 at end-2025.
- Target 90 for 2026, 93 for 2027 and 96 for 2028 (2026 Performance Programme, p. 33: <https://www.afad.gov.tr/kurumlar/afad.gov.tr/e_Kutuphane/Kurumsal-Raporlar/2026/2026-Program-Bu%CC%88tc%CC%A7e-Performans-Programi-Son.pdf>).
- The 2025 target of 90 was not reached; zero depots were added in 2025 (2025 report, PDF p. 103 and p. 123).
- Note the internal inconsistency: 27 + 56 = 83, but the indicator reports 81.

**Post-2023 expansion, concentrated in Marmara** (2025 report, PDF p. 58 and 123). Five regional depots are in design or construction:
- İstanbul Yeşilköy
- İstanbul Airport "Lojistik Üst Merkezi" (logistics hub)
- Edirne
- Kırklareli
- Mersin

Extra depot buildings were completed in Denizli, Bitlis and Van. Erzurum was 80% complete and Erzincan 35% at end-2025. Tenders were started in Mersin, Muğla and Samsun.

---

## (b) Relief-item planning norms usable in a capacity model

### Sphere Handbook 2018

Source: Sphere Association, *The Sphere Handbook*, 4th edition, 2018. We used the UNICEF-hosted copy at <https://www.unicef.org/media/61556/file>. Page numbers are PDF pages.

| Item | Sphere key indicator | PDF page |
|---|---|---|
| Water | Minimum **15 L/person/day** for drinking and domestic hygiene; adjust by context and phase | 131 |
| Water points | 250 people per tap (at 7.5 L/min); 500 per hand pump; 400 per open well | 131 |
| Toilets | Shared toilets **minimum 1 per 20 people** (medium-term ratio) | 141–142 |
| Covered living space | **Minimum 3.5 m²/person**; 4.5–5.5 m² in cold climates or urban settings with indoor cooking or bathing | 289 |
| Site area | **45 m²/person** in camp-type settlements including household plots; 30 m² if communal services are provided elsewhere | 285 |
| Food energy | Planning figure **2,100 kcal/person/day** | 228 |
| Bedding | Minimum **one blanket and bedding set per person**; more in cold climates | 294 |

The cold-climate figures matter for Türkiye: the February 2023 earthquakes struck in winter.

### AFAD public stock figures

These are network totals from the activity reports. No per-depot figures are published.

| Year-end | Depots | Tents | Blankets | Pillow/sheet sets | Kitchen sets | Stoves | Fill rate | Source |
|---|---|---|---|---|---|---|---|---|
| 2019 (22.01.2020) | regional + support | 76,885 | 163,338 | 63,671 | 19,840 | – (98,323 beds) | – | 2019 report PDF p. 53 (section 1.2.1) |
| 2023 | 27 + 54 | 419,991 | 219,971 | 12,207 | 29,031 | 12,315 | 77% | 2023 report p. 47 (<https://www.afad.gov.tr/kurumlar/afad.gov.tr/e_Kutuphane/Kurumsal-Raporlar/2023--AFAD-faaliyet-rapor/2023-idare-faaliyet-raporu_son_web.pdf>) |
| 2024 | 27 + 54 | 570,547 | 214,144 | 21,168 | 23,189 | 9,020 | 78% | 2024 report PDF p. 60 (<https://www.afad.gov.tr/kurumlar/afad.gov.tr/e_Kutuphane/Kurumsal-Raporlar/2024/AFAD_2024-I%CC%87dare-Faaliyet-Raporu.pdf>) |
| 2025 | 27 + 56 | 514,593 | 206,933 | 20,391 | 21,403 | 7,511 | 96% | 2025 report printed p. 59 (PDF p. 60) |

The 2023 report also lists 85,234 pillows.

**Stock renewal indicator.** "Lojistik depolardaki malzemelerin yenilenme ve tamamlanma oranı" (the renewal and completion rate of depot stock) was 62.4% in 2022, with targets of 85 / 90 / 95% for 2024–26. Source: 2024 Performance Programme, <https://afad.gov.tr/kurumlar/afad.gov.tr/e_Kutuphane/Kurumsal-Raporlar/2024-Program-Butce-Performans-Programi.pdf>.

**Shelter capacity (2025 report, printed p. 59):**
- Nationally: 169,990 shelter facilities with capacity for 3,593,225 people.
- Marmara shelter plan for 7 provinces: 1,199,650 people planned for tent cities and 1,760,099 for container cities.
- İstanbul alone: 141 temporary shelter sites, of which 159,260 people are planned for tent cities.

**How to turn these into model inputs.** People needing shelter → tents (tent occupancy is an **assumption**; we found no AFAD figure), blankets (≥1 per person), water (15 L/person/day) and food (2,100 kcal/person/day).

Even a rough check shows why capacity matters. ~515k tents at an assumed 4–5 people per tent covers roughly 2.1–2.6 million people. That is close to the 2.5 million people AFAD reports sheltering in tent cities after 6 February 2023 (2023 report, p. 4). A single extreme event can therefore use most of the national stock.

---

## (c) Documented logistics lessons from the 6 February 2023 earthquakes

1. **The whole national stock was drawn down.** "6 Şubat … depremler sonucunda depolardaki tüm malzemeler ivedilikle deprem bölgesine sevk edilmiştir" (after the earthquakes, all material in the depots was sent to the disaster area at once). Refill reached only 77% by end-2023 and 78% by end-2024. Sources: AFAD 2023 report PDF p. 47 and p. 92; 2024 report PDF p. 96.
   - **Implication:** the real system pooled all 27 + 54 depots. A model that serves each province only from its nearest surviving depot understates how much the network acts as one pool. It also ignores that stock is finite.
2. **The scale exceeded tents alone.** 350 tent cities sheltered 2.5 million people. About 700,000 people moved to 414 container cities before the first winter. Source: AFAD 2023 report p. 4.
   - AFAD then bought 3,373 freight containers to restock depots and cep depots (2023 report p. 92).
3. **Road access was the binding constraint in week 1.** Three causes are documented: earthquake damage to roads, overpasses and underpasses; snow and cold; and private vehicles from outside the zone congesting the routes. Air transport supplemented roads.
   - Source: Yilmaz, S. (2023), "Transportation model utilized in the first week following the Kahramanmaraş earthquakes in Turkey – transport health centers", *Scand J Trauma Resusc Emerg Med* 31:40, doi:10.1186/s13049-023-01108-7, <https://pmc.ncbi.nlm.nih.gov/articles/PMC10464331/>.
   - See also Tatliparmak & Ak (2023), *SJTREM* 31:47, doi:10.1186/s13049-023-01113-w, and Yilmaz (2023), *SJTREM* 31:66, doi:10.1186/s13049-023-01129-2.
   - These are short correspondence-type articles focused on health transport, not relief-item logistics.
4. **Agility and visibility over static capacity.** Kaneberg, Cura & Demir (2025) combined a review of 23 papers with expert interviews and best-worst multi-criteria analysis. They rank responsiveness and agility as the core challenges. The key capabilities they identify are organisational learning, visibility, information flow, robustness, delivery reliability and speed.
   - Source: "Overcoming Logistics Challenges in Large-Scale Disruptions: Dynamic Capabilities in Türkiye's Earthquake Response", *Journal of Transportation and Logistics*, doi:10.26650/JTL.2025.1586941, <https://harisportal.hanken.fi/en/publications/overcoming-logistics-challenges-in-large-scale-disruptions-dynami/>.
5. **Economic scale.** The official damage and needs assessment is the Presidency of Strategy and Budget (SBB) report, March 2023, at <https://www.sbb.gov.tr/wp-content/uploads/2023/03/2023-Kahramanmaras-ve-Hatay-Depremleri-Raporu.pdf>; an English version is linked from <https://www.sbb.gov.tr/?p=47770>.
   - It puts the total burden at about 2 trillion TL (≈ US$103.6 billion, ≈ 9% of 2023 GDP), as reported consistently by the press (e.g. Bloomberg HT, <https://www.bloomberght.com/depremlerin-maliyeti-aciklandi-2327187>).
   - **[unverified]** The PDFs are 40 MB (Turkish) and 17.6 MB (English), so we did not open them.
   - A search summary says the SBB report cites "27 regional disaster logistics warehouses and 54 support depots" plus 35 Kızılay warehouses. This is **[unverified]** and needs checking against page text before quoting.
6. **AFAD's own revealed lesson.** Almost all post-2023 depot investment is in Marmara: five new regional depots, the İstanbul second and third depot plans, and the Marmara shelter plan. AFAD also announced a Kayseri international search-and-rescue logistics base (Interior Ministry, 1 March 2026, via <https://www.haberturk.com/kayseri-haberleri/116806471-turkiyede-ilk-olacak-projeyi-bakanlik-paylasti-kayseriye-uluslararasi-arama-kurtarma>).
   - A model result that says "the network is thin where the next big earthquake is most likely" would match AFAD's own direction. A result that contradicts this direction needs a very clear explanation.

**Not found:** a peer-reviewed study of AFAD depot *performance* in 2023, such as which depots were damaged, dispatch times or stock-outs. We also found no public report on what happened to the Hatay depot. The Sayıştay (Court of Accounts) AFAD audit reports for 2023–2024 may contain findings, but their download links did not resolve for us.

---

## (d) What an AFAD planner would likely ask of this model

These are our inferences from the documents above, not statements by AFAD.

1. **"Which network did you compare against?"** Use the current 27 regional depots plus the one-depot-per-province cep layer, not the 2013 plan. With 81 provinces already holding *some* stock, the useful question is how much *regional* capacity to put where, and how much stock to pre-position at each site. Siting alone is a weaker question.
2. **"Where are the capacities?"** The model is uncapacitated. A planner will ask how many tents, blankets and kitchen sets each site would need under each scenario, compared with the ~515k tents nationally. Sphere ratios (section b) allow a first, transparent conversion.
3. **"How does this fit TAMP's support-province groups (Ek-2)?"** Compare the model's assignments with the 1st- and 2nd-group support provinces, and show where they differ.
4. **"Single event or the whole system?"** In 2023 all stock went to one region. Report what fraction of national stock a scenario consumes and how long replenishment takes. The 2023 fill rate was 77% after nearly a year.
5. **"What about Marmara?"** Test an İstanbul/Marmara scenario explicitly and include the planned depots (Yeşilköy, Airport, Edirne, Kırklareli, Mersin). Ask whether the model would have chosen them.
6. **"Roads after the quake?"** Use post-earthquake travel times, not normal ones: damaged links, winter conditions and congestion near the affected area. Air bridges also matter (İstanbul, Ankara and İzmir airports were used as hubs in 2023).
7. **"Other hazards?"** AFAD depots also serve floods, fires and the 2025 Balıkesir earthquake (2025 report Table 17). An earthquake-only network may be wrong for the Black Sea flood belt, where Rize was added in 2019.
8. **"What decision does it support, at what cost?"** Express results as "adding or moving N depots changes affected-person-km or late-coverage by X%". Tie this to the indicator AFAD already tracks (number of depots, target 90–96 by 2028).

---

## Sources opened for this note

- AFAD İdare Faaliyet Raporu (activity reports) 2019, 2021, 2023, 2024, 2025 and Performance Programmes 2024, 2026. All are listed at <https://www.afad.gov.tr/kurumsal-raporlar>.
- TAMP (AFAD PDF above). The *Resmî Gazete* scan (21 MB) was not used.
- Sphere Handbook 2018 (UNICEF copy).
- PMC articles PMC10464331, PMC10503023 and PMC10619220 (metadata and text).
- Hanken repository page for Kaneberg et al. 2025.
- Yeni Şafak 01.02.2025 and 08.02.2025; Son Dakika/AA 25.10.2013; Habertürk 01.03.2026.
