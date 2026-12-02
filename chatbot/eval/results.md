# Ask AgriBot - evaluation on the combined corpus

Corpus: 118 notes, 260 chunks. Threshold = 0.48. No LLM (free extractive mode).

| module | questions | Hit@3 | Answered | Off-topic refused | Grounded |
|---|---|---|---|---|---|
| ipm | 52 | 0.96 | 0.98 | - | 0.79 |
| soil | 32 | 0.91 | 1.0 | - | 0.81 |
| water | 30 | 0.93 | 1.0 | - | 0.8 |
| climate | 30 | 1.0 | 1.0 | - | 0.9 |
| off-topic | 10 | - | - | 9/10 | 0.9 |
| ALL | 154 | 0.95 | 0.99 | 9/10 | 0.82 |

## Threshold sweep (top hybrid score of each question)

Highest off-topic score: 0.626. Lowest answerable score: 0.478. Answerable questions below the highest off-topic score: 59.

| threshold | answered (answerable) | refused (off-topic) |
|---|---|---|
| 0.4 | 1.0 | 5/10 |
| 0.42 | 1.0 | 6/10 |
| 0.44 | 1.0 | 7/10 |
| 0.46 | 1.0 | 8/10 |
| 0.47 | 1.0 | 8/10 |
| 0.48 | 0.99 | 9/10 |
| 0.5 | 0.99 | 9/10 |
| 0.52 | 0.97 | 9/10 |
| 0.55 | 0.93 | 9/10 |

## Answerable questions not grounded (26)

| module | question | expected_doc_ids | answer_keyword | hit | answered |
|---|---|---|---|---|---|
| ipm | How should I scout my field for pests? | ipm03_economic_threshold | zig-zag | True | True |
| ipm | How was pink bollworm eradicated in the United States? | ipm29_pbw_usa|ipm11_pbw_management | sterile | True | True |
| ipm | What damage does pink bollworm cause in cotton bolls? | ipm10_pbw_biology | rosette | True | True |
| ipm | What is Trichogramma and how does it work? | ipm17_biocontrol_agents|ipm05_rice_stem_borer|ipm14_esb_management | Trichogramma | True | False |
| ipm | worms eating my maize | ipm47_maize_pests_overview|ipm07_faw_identification|ipm08_faw_management|ipm09_faw_karnataka|ipm26_faw_africa | armyworm|borer | True | True |
| ipm | insects in sugarcane | ipm48_sugarcane_pests_overview|ipm13_esb_biology|ipm14_esb_management | borer | True | True |
| ipm | when should I spray insecticide | ipm38_when_to_spray|ipm03_economic_threshold | threshold | True | True |
| ipm | what is neem oil | ipm40_neem | azadirachtin | True | True |
| ipm | my plant leaves have silver streaks | ipm32_thrips | thrips | False | True |
| ipm | cotton leaf edges turning red and curling | ipm34_jassids | jassid|leafhopper | True | True |
| ipm | is there an organic way to kill caterpillars | ipm42_bt|ipm40_neem | neem|thuringiensis|bt | False | True |
| soil | What is the Soil Health Card scheme? | soil01_soil_health_card | 12 parameters | True | True |
| soil | what does low organic carbon mean on my soil card | soil02_reading_soil_test|soil06_organic_matter | 0.5 | False | True |
| soil | nitrogen is low in soil report what to do | soil02_reading_soil_test|soil11_fertilizer_by_soil_test | increased|split | True | True |
| soil | How should I take a soil sample? | soil03_soil_sampling | V-shaped|zig-zag | True | True |
| soil | how to increase organic carbon in soil | soil06_organic_matter|soil09_green_manure|soil07_compost | manure|compost | False | True |
| soil | my topsoil is washing away in rain | soil15_soil_erosion|soil16_conservation_agriculture | bund|slope | False | True |
| water | does all the rain reach my crop | water03_effective_rain | effective | False | True |
| water | drip lines getting blocked | water06_drip_irrigation | clog|filter | True | True |
| water | What is alternate wetting and drying? | water10_awd_rice | 15 cm | True | True |
| water | how to keep rain water in my field | water14_in_situ_conservation|water15_mulching | compartment|ridges | True | True |
| water | my borewell is drying up | water21_groundwater | recharge | True | True |
| water | leaves rolling in afternoon heat irrigation | water04_when_to_irrigate|water05_critical_stages | stress|wilting | False | True |
| climate | too much rain in Shivamogga paddy | clim06_shivamogga_plan|clim18_excess_rain | drain | True | True |
| climate | too hot during rice flowering | clim15_heat_stress_rice | 35 | True | True |
| climate | no rain for 3 weeks crop wilting | clim17_dry_spell|water05_critical_stages|clim03_mandya_plan | protective irrigation|mulching | True | True |
