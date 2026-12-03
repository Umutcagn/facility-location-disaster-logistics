# Literature review

This note places the project (*facility location for disaster-relief depots across Türkiye's 81 provinces*) within the operations research literature. It is short on purpose. It covers the models the project uses, the disaster-specific work those models build on, and the limits of what this project claims. Every reference in Section 6 was checked against a publisher, RePEc/IDEAS, or institutional repository record. DOIs are listed only where a record confirmed them.

## 1. Classical location models

Network location theory begins with **Hakimi (1964)**. That paper defines the *absolute median* of a graph, which minimises total weighted distance, and the *absolute center*, which minimises the maximum distance. It also shows that an optimal median can always be found at a vertex. This vertex-optimality result lets the project restrict candidate depots to the 81 province centres without losing optimality for the median objective. **ReVelle & Swain (1970)** gave the p-median its standard integer-programming formulation. **Church & ReVelle (1974)** introduced the **maximal covering location problem (MCLP)**, which places *p* facilities to maximise the demand reached within a service distance. **Daskin (1995)** brings these models (median, center, set and maximal covering) together, with algorithms, in one textbook.

These three objectives encode different values. The p-median favours efficiency (average access), the p-center favours worst-case equity, and the MCLP favours a service standard. They often recommend noticeably different networks, which is the reason this project compares all three side by side rather than reporting one "optimal" map.

## 2. Humanitarian and disaster facility location

**Van Wassenhove (2006)** framed humanitarian logistics as a supply-chain problem that differs from commercial logistics in three ways: urgency, uncertainty, and the absence of a profit objective. Several reviews map the optimisation work that followed:

- **Caunhye, Nie & Pokharel (2012)** review emergency-logistics optimisation models.
- **Galindo & Batta (2013)** review OR/MS work in disaster operations management.
- **Anaya-Arenas, Renaud & Ruiz (2014)** review relief distribution networks.
- **Boonmee, Arimura & Asada (2017)** review facility location in emergency humanitarian logistics.
- **Dönmez et al. (2021)** critically review humanitarian facility location *under uncertainty*.

**Balcik & Beamon (2008)** is the canonical *pre-disaster* model. It is a maximal-covering variant that chooses the number and location of distribution centres and the inventory held there, under budget limits.

Uncertainty is usually handled with scenario-based **two-stage stochastic programming**. Locations (and often stock) are fixed before the disaster, and distribution is decided after a scenario is revealed. Three examples:

- **Rawls & Turnquist (2010)** pre-position supplies under uncertain disaster location, demand, and post-event road availability.
- **Mete & Zabinsky (2010)** locate medical-supply warehouses against earthquake scenarios in the Seattle area.
- **Noyan (2012)** adds a risk-averse CVaR objective to the two-stage facility and stock model.

**Duran, Gutierrez & Keskinocak (2011)** is a widely cited real-world application: a pre-positioning network chosen for CARE International. **Holguín-Veras et al. (2013)** argue that post-disaster models should minimise *social cost* (logistics cost plus deprivation cost) rather than distance or unmet-demand proxies. That critique applies directly to the distance-based objectives used here.

## 3. Facility disruption and reliability

Classical models assume every opened facility survives. **Snyder & Daskin (2005)** formulated *reliability* versions of the p-median and UFLP. In those models, facilities fail with a given probability and customers are reassigned to backup facilities, and the objective is the expected cost over failure states. This project's "depots inside the damaged area are lost" rule is a scenario-specific, deterministic version of that idea. Failures come from historical earthquake footprints rather than independent failure probabilities, so they are spatially correlated. This is closer to the correlated-damage view in **Salman & Yücel (2015)**, who model dependent road-link failures in Istanbul.

## 4. Türkiye-specific studies

Turkish OR groups have produced much of the earthquake facility-location literature:

- **Görmez, Köksalan & Salman (2011)** locate disaster-response facilities in Istanbul with a two-tier, multi-objective model. The objectives cover average and maximum distance under a distance limit.
- **Döyen, Aras & Barbarosoğlu (2012)** propose a two-echelon stochastic facility location model for humanitarian relief, tested on Istanbul earthquake scenarios.
- **Salman & Yücel (2015)** maximise expected coverage of emergency facilities when the road network is randomly damaged, again for Istanbul.
- **Kılcı, Kara & Bozkaya (2015)** locate temporary shelter areas with real data from Kartal (Istanbul) and the 2011 Van earthquake.

The 6 February 2023 Kahramanmaraş earthquakes hit 11 provinces. The official damage-and-needs assessment is the **Presidency of Strategy and Budget (2023)** report. The national response framework is AFAD's **Türkiye Disaster Response Plan (TAMP)**, put into force by Presidential Decision No. 6053 (*Resmî Gazete* 31954, 15 September 2022). Peer-reviewed analyses of the 2023 response so far are mostly descriptive. **Sarı (2025)** examines the government's disaster management in terms of crisis communication, response capacity, and crisis management. We did not find a peer-reviewed, nationwide *depot-location* study that uses the 2023 event as a test scenario. This gap is what the project targets, and we state it with appropriate caution.

## 5. Positioning of this project and honest gaps

**What it does.** The project solves p-median, p-center, MCLP, and a scenario-based p-median on 81 province nodes. The scenario model has two criteria: *expected* (the deterministic equivalent of a two-stage stochastic p-median, with equally weighted historical scenarios) and *worst case* (minimise the largest scenario cost, a min-max rather than min-max-regret criterion). Instances are solved exactly with HiGHS and, for the many re-solves in validation and sensitivity runs, with the vertex-substitution heuristic of **Teitz & Bart (1968)**; the heuristic matches the exact optimum on every instance checked. Earthquake footprints come from the magnitude–rupture-length regression of **Wells & Coppersmith (1994)**, calibrated on the official 2023 and 1999 province lists. Distances are road distances from OSRM (**Luxen & Vetter, 2011**) rather than straight-line distances. Each network is then stress-tested against historical Turkish earthquake footprints: depots inside a damaged area are removed and demand rises in affected provinces. The project also runs **leave-one-earthquake-out** validation, in which a network is optimised without a given event and then scored on it. This guards against fitting the network to known history. AFAD's publicly reported network of about 27 logistics depots is evaluated under the same metrics as a reference point. This evaluation is not a judgement of AFAD's actual operational performance.

**What it does NOT do.** These are deliberate scope limits, and each one maps onto a strand of the literature above:

| Not modelled | Literature that does model it |
|---|---|
| Inventory and stock levels | Balcik & Beamon 2008; Rawls & Turnquist 2010; Noyan 2012 |
| Depot capacity | Döyen et al. 2012; capacitated variants in Daskin 1995 |
| Fleet and vehicle routing after the disaster | Mete & Zabinsky 2010 (routing subproblem) |
| District-level (sub-provincial) demand | Görmez et al. 2011; Kılcı et al. 2015 (neighbourhood-level) |
| Post-earthquake road damage and travel times | Salman & Yücel 2015; Rawls & Turnquist 2010 |
| Deprivation or social cost objective | Holguín-Veras et al. 2013 |

Two consequences follow. First, provincial aggregation hides access differences *within* a province, which can be large in mountainous eastern provinces. Second, the OSRM distances describe the undamaged pre-event network, so post-event travel times are underestimated, especially inside the damage footprint. Results should be read as a **comparison of network designs under a common, simplified yardstick**, not as an operational plan.

## 6. References

DOIs marked ✔ were confirmed against a publisher, RePEc/IDEAS, or institutional repository record.

- Anaya-Arenas, A. M., Renaud, J., & Ruiz, A. (2014). Relief distribution networks: a systematic review. *Annals of Operations Research*, 223(1), 53–79. https://doi.org/10.1007/s10479-014-1581-y ✔
- Balcik, B., & Beamon, B. M. (2008). Facility location in humanitarian relief. *International Journal of Logistics: Research and Applications*, 11(2), 101–121. https://doi.org/10.1080/13675560701561789 ✔
- Boonmee, C., Arimura, M., & Asada, T. (2017). Facility location optimization model for emergency humanitarian logistics. *International Journal of Disaster Risk Reduction*, 24, 485–498. https://doi.org/10.1016/j.ijdrr.2017.01.017 ✔
- Caunhye, A. M., Nie, X., & Pokharel, S. (2012). Optimization models in emergency logistics: A literature review. *Socio-Economic Planning Sciences*, 46(1), 4–13. https://doi.org/10.1016/j.seps.2011.04.004 ✔
- Church, R., & ReVelle, C. (1974). The maximal covering location problem. *Papers of the Regional Science Association*, 32, 101–118. https://doi.org/10.1007/BF01942293 ✔
- Daskin, M. S. (1995). *Network and Discrete Location: Models, Algorithms, and Applications*. New York: Wiley. ISBN 978-0-471-01897-1. (DOI not confirmed.)
- Dönmez, Z., Kara, B. Y., Karsu, Ö., & Saldanha-da-Gama, F. (2021). Humanitarian facility location under uncertainty: Critical review and future prospects. *Omega*, 102, 102393. https://doi.org/10.1016/j.omega.2021.102393 ✔
- Döyen, A., Aras, N., & Barbarosoğlu, G. (2012). A two-echelon stochastic facility location model for humanitarian relief logistics. *Optimization Letters*, 6, 1123–1145. https://doi.org/10.1007/s11590-011-0421-0 ✔
- Duran, S., Gutierrez, M. A., & Keskinocak, P. (2011). Pre-positioning of emergency items for CARE International. *Interfaces*, 41(3), 223–237. https://doi.org/10.1287/inte.1100.0526 ✔
- Galindo, G., & Batta, R. (2013). Review of recent developments in OR/MS research in disaster operations management. *European Journal of Operational Research*, 230(2), 201–211. https://doi.org/10.1016/j.ejor.2013.01.039 ✔
- Görmez, N., Köksalan, M., & Salman, F. S. (2011). Locating disaster response facilities in Istanbul. *Journal of the Operational Research Society*, 62(7), 1239–1252. https://doi.org/10.1057/jors.2010.67 ✔
- Hakimi, S. L. (1964). Optimum locations of switching centers and the absolute centers and medians of a graph. *Operations Research*, 12(3), 450–459. https://doi.org/10.1287/opre.12.3.450 ✔
- Holguín-Veras, J., Pérez, N., Jaller, M., Van Wassenhove, L. N., & Aros-Vera, F. (2013). On the appropriate objective function for post-disaster humanitarian logistics models. *Journal of Operations Management*, 31(5), 262–280. https://doi.org/10.1016/j.jom.2013.06.002 ✔
- Kılcı, F., Kara, B. Y., & Bozkaya, B. (2015). Locating temporary shelter areas after an earthquake: A case for Turkey. *European Journal of Operational Research*, 243(1), 323–332. https://doi.org/10.1016/j.ejor.2014.11.035 ✔
- Luxen, D., & Vetter, C. (2011). Real-time routing with OpenStreetMap data. In *Proceedings of the 19th ACM SIGSPATIAL International Conference on Advances in Geographic Information Systems* (pp. 513–516). https://doi.org/10.1145/2093973.2094062 ✔
- Mete, H. O., & Zabinsky, Z. B. (2010). Stochastic optimization of medical supply location and distribution in disaster management. *International Journal of Production Economics*, 126(1), 76–84. https://doi.org/10.1016/j.ijpe.2009.10.004 ✔
- Noyan, N. (2012). Risk-averse two-stage stochastic programming with an application to disaster management. *Computers & Operations Research*, 39(3), 541–559. https://doi.org/10.1016/j.cor.2011.03.017 ✔
- Rawls, C. G., & Turnquist, M. A. (2010). Pre-positioning of emergency supplies for disaster response. *Transportation Research Part B: Methodological*, 44(4), 521–534. (DOI not confirmed.)
- ReVelle, C. S., & Swain, R. W. (1970). Central facilities location. *Geographical Analysis*, 2(1), 30–42. (DOI not confirmed.)
- Salman, F. S., & Yücel, E. (2015). Emergency facility location under random network damage: Insights from the Istanbul case. *Computers & Operations Research*, 62, 266–281. https://doi.org/10.1016/j.cor.2014.07.015 ✔
- Sarı, B. (2025). Disaster management following the great Kahramanmaraş earthquakes in 2023, Türkiye. *Natural Hazards and Earth System Sciences*, 25, 2031–2043. https://doi.org/10.5194/nhess-25-2031-2025 ✔
- Snyder, L. V., & Daskin, M. S. (2005). Reliability models for facility location: The expected failure cost case. *Transportation Science*, 39(3), 400–416. https://doi.org/10.1287/trsc.1040.0107 ✔
- Teitz, M. B., & Bart, P. (1968). Heuristic methods for estimating the generalized vertex median of a weighted graph. *Operations Research*, 16(5), 955–961. https://doi.org/10.1287/opre.16.5.955 ✔
- Van Wassenhove, L. N. (2006). Humanitarian aid logistics: supply chain management in high gear. *Journal of the Operational Research Society*, 57(5), 475–489. https://doi.org/10.1057/palgrave.jors.2602125 ✔

- Wells, D. L., & Coppersmith, K. J. (1994). New empirical relationships among magnitude, rupture length, rupture width, rupture area, and surface displacement. *Bulletin of the Seismological Society of America*, 84(4), 974–1002. (DOI not confirmed.)
**Official documents**

- T.C. Cumhurbaşkanlığı Strateji ve Bütçe Başkanlığı [Presidency of Strategy and Budget] (2023). *2023 Kahramanmaraş ve Hatay Depremleri Raporu* [2023 Kahramanmaraş and Hatay Earthquakes Report]; an English version is linked from the same page. https://www.sbb.gov.tr/2023-Kahramanmaras-ve-hatay-depremleri-raporu/
- AFAD (2022). *Türkiye Afet Müdahale Planı (TAMP)* [Türkiye Disaster Response Plan]. Put into force by Presidential Decision No. 6053, *Resmî Gazete* No. 31954, 15 September 2022.
