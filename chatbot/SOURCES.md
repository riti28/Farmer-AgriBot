# Sources of the Ask AgriBot notes

Every note in `chatbot/corpus/` is written **in our own words** from the page in its `URL:` line
(the 49 IPM notes are copied unchanged from `ipm/corpus/`). We link the exact page or PDF where we could find one.

**Status column**
- *OK (loads)*: the link opened (HTTP 200) when we checked it with a script on 2026-12-02.
- *OK in browser*: the site blocks scripts, so we opened it in a normal browser.
- *VERIFY content*: a team member must still open the page and check that every fact in the note is on it.

**Links we had to replace while building the corpus:** the FAO Soils Portal pages on acid and salt-affected soils and
the FAO Climate-Smart Agriculture Sourcebook web pages now show "Page not found"; they were replaced by an ICAR acid-soils
report, an ICAR-CSSRI gypsum page and the FAO CSA Sourcebook PDF. `myscheme.gov.in/schemes/shc` turned out to be the
Uttarakhand state scheme, so the national Soil Health Card portal is cited instead. Two Vikaspedia pages had moved.
The teammate's zip cited `yuvakanaja.in` pages (an unofficial site) for Krishi Bhagya and Ganga Kalyana; we used the
MANAGE compendium of Karnataka schemes instead.

| doc_id | Module | Title | Organisation | URL | Status |
|---|---|---|---|---|---|
| clim01_nicra | Climate | NICRA: climate resilient agriculture in villages | ICAR-CRIDA: Experience of NICRA Technology Demonstration Component | https://krishi.icar.gov.in/jspui/bitstream/123456789/7344/1/Experience%20of%20NICRA-TDC.pdf | Did not load from our network (slow server) - VERIFY in a browser |
| clim02_delayed_monsoon | Climate | What to do if the monsoon is late (contingency crop plan) | ICAR-CRIDA and UAS Raichur: Raichur district agriculture contingency plan | https://www.icar-crida.res.in/CP/Karnataka/UAS,%20Raichur/KA10-Raichur%203.2.2011.pdf | OK (loads) - VERIFY content |
| clim03_mandya_plan | Climate | Mandya district: drought and contingency measures | ICAR-CRIDA and UAS Bengaluru: Mandya district agriculture contingency plan | https://www.icar-crida.res.in/CP/Karnataka/GKVK,%20Bangalore/KAR16-MANDYA%2031.03.2011.pdf | OK (loads) - VERIFY content |
| clim04_dharwad_plan | Climate | Dharwad district: contingency plan for the northern transition zone | ICAR-CRIDA and UAS Dharwad: Dharwad district agriculture contingency plan | https://www.icar-crida.res.in/CP/Karnataka/UAS,%20Dharward/KA7-Dharwad%203.2.2011.pdf | OK (loads) - VERIFY content |
| clim05_belagavi_plan | Climate | Belagavi district: contingency plan | ICAR-CRIDA and UAS Dharwad: Belgaum district agriculture contingency plan | https://www.icar-crida.res.in/CP/Karnataka/UAS,%20Dharward/KAR21-%20Belgaum%2031.05.2011.pdf | OK (loads) - VERIFY content |
| clim06_shivamogga_plan | Climate | Shivamogga and Malnad: excess rain and flooding | ICAR-CRIDA and UAS Bengaluru: Shimoga district agriculture contingency plan | https://icar-crida.res.in/CP/Karnataka/GKVK,%20Bangalore/KAR17-SHIMOGA%2031.03.2011.pdf | OK (loads) - VERIFY content |
| clim07_kalaburagi_plan | Climate | Kalaburagi district: drought-prone north-east dry zone | ICAR-CRIDA and UAS Raichur: Gulbarga district agriculture contingency plan | https://icar-crida.res.in/CP/Karnataka/UAS,%20Raichur/KA8-Gulbarga%203.2.2011.pdf | OK (loads) - VERIFY content |
| clim08_imd_rain_categories | Climate | Rainfall terms used by IMD: normal, deficient, excess | India Meteorological Department (IMD): Glossary | https://imdpune.gov.in/Reports/glossary.pdf | OK (loads) - VERIFY content |
| clim09_monsoon_terms | Climate | Monsoon and heavy rain warnings | India Meteorological Department (IMD) | https://mausam.imd.gov.in/imd_latest/contents/monsoon_activity.php | OK (loads) - VERIFY content |
| clim10_pmfby | Climate | Crop insurance: Pradhan Mantri Fasal Bima Yojana (PMFBY) | Government of India (myScheme): Pradhan Mantri Fasal Bima Yojana | https://www.myscheme.gov.in/schemes/pmfby | OK in browser - VERIFY content |
| clim11_pmfby_claims | Climate | How to report crop loss for insurance claims | Ministry of Agriculture and Farmers Welfare: PMFBY operational guidelines | https://pmfby.gov.in/pdf/Oprational_Guidelines.pdf | OK (loads) - VERIFY content |
| clim12_agromet_advisory | Climate | Weather-based agro advisories (GKMS, Meghdoot app) | India Meteorological Department (IMD): press release on Gramin Krishi Mausam Sewa | https://internal.imd.gov.in/press_release/20220824_pr_1790.pdf | OK (loads) - VERIFY content |
| clim13_ksndmc | Climate | Karnataka weather information: KSNDMC and Varunamitra | Karnataka State Natural Disaster Monitoring Centre (KSNDMC) | https://ksndmc.org/ | OK - home page only (no exact Varunamitra page found) |
| clim14_drought_tolerant_varieties | Climate | Drought-tolerant and short-duration varieties | University of Agricultural Sciences, Bengaluru: Released crop varieties compendium | https://www.uasbangalore.edu.in/wp-content/uploads/2025/10/Varities-Book.pdf | OK (loads) - VERIFY content |
| clim15_heat_stress_rice | Climate | Heat stress in rice | Peer-reviewed review on heat stress in rice (PubMed Central) | https://pmc.ncbi.nlm.nih.gov/articles/PMC9834771/ | OK (loads) - VERIFY content |
| clim16_heat_stress_maize | Climate | Heat stress in maize | CIMMYT scientists: review on heat-tolerant maize (PubMed Central) | https://pmc.ncbi.nlm.nih.gov/articles/PMC7885763/ | OK (loads) - VERIFY content |
| clim17_dry_spell | Climate | Managing a mid-season dry spell | ICAR-CRIDA: District agriculture contingency plans (Karnataka) | https://www.icar-crida.res.in/CP/Karnataka/GKVK,%20Bangalore/KAR16-MANDYA%2031.03.2011.pdf | OK (loads) - VERIFY content |
| clim18_excess_rain | Climate | Too much rain: waterlogging and what to do | ICAR-CRIDA: District agriculture contingency plans (Karnataka) | https://icar-crida.res.in/CP/Karnataka/GKVK,%20Bangalore/KAR17-SHIMOGA%2031.03.2011.pdf | OK (loads) - VERIFY content |
| clim19_climate_smart_agriculture | Climate | Climate-smart agriculture | FAO Climate-Smart Agriculture Sourcebook (2013, PDF) | https://www.fao.org/4/i3325e/i3325e.pdf | OK (loads) - VERIFY content |
| clim20_crop_diversification | Climate | Intercropping and crop diversification to spread risk | UAS Dharwad training module, National Mission on Natural Farming | https://naturalfarming.dac.gov.in/uploads/trainingmodule/Karnataka/UniversityofAgriculturalSciencesDharwadKarnataka.pdf | OK (loads) - VERIFY content |
| clim21_sowing_window | Climate | Adjusting sowing dates to the weather | ICAR: Kharif agro-advisories for farmers 2025 | https://icar.org.in/sites/default/files/Circulars/ICAR-En-Kharif-Agro-Advisories-for-Farmers-2025.pdf | OK (loads) - VERIFY content |
| clim22_climate_stress_model | Climate | How AgriBot rates climate stress (Low, Medium, High) | India Meteorological Department (IMD) categories; ICAR-CRIDA dry spell guidance | https://imdpune.gov.in/Reports/glossary.pdf | OK (loads) - VERIFY content |
| clim23_seed_fodder_banks | Climate | Community seed banks and fodder banks | ICAR-CRIDA: Experience of NICRA Technology Demonstration Component | https://krishi.icar.gov.in/jspui/bitstream/123456789/7344/1/Experience%20of%20NICRA-TDC.pdf | Did not load from our network (slow server) - VERIFY in a browser |
| ipm01_what_is_ipm | IPM | What Integrated Pest Management means | FAO | https://www.fao.org/pest-and-pesticide-management/ipm/integrated-pest-management/en/ | see ipm/corpus/SOURCES.md |
| ipm02_ipm_in_india | IPM | IPM as the national plant protection policy in India | Directorate of Plant Protection, Quarantine & Storage (Govt. of India) | https://ppqs.gov.in/ | see ipm/corpus/SOURCES.md |
| ipm03_economic_threshold | IPM | Economic threshold level (ETL) and field scouting | Directorate of Plant Protection, Quarantine & Storage (Govt. of India) | https://ppqs.gov.in/ | see ipm/corpus/SOURCES.md |
| ipm04_rice_bph | IPM | Brown planthopper in rice: signs and management | ICAR-Indian Institute of Rice Research (IIRR) | https://www.icar-iirr.org/ | see ipm/corpus/SOURCES.md |
| ipm05_rice_stem_borer | IPM | Yellow stem borer in rice | ICAR-Indian Institute of Rice Research (IIRR) | https://www.icar-iirr.org/ | see ipm/corpus/SOURCES.md |
| ipm06_rice_other_pests | IPM | Leaf folder and gall midge in rice | ICAR-Indian Institute of Rice Research (IIRR) | https://www.icar-iirr.org/ | see ipm/corpus/SOURCES.md |
| ipm07_faw_identification | IPM | Identifying fall armyworm in maize | ICAR-Indian Institute of Maize Research (IIMR) | https://iimr.res.in/ | see ipm/corpus/SOURCES.md |
| ipm08_faw_management | IPM | Managing fall armyworm on maize with IPM | FAO (FAW guide for farmer field schools) | https://openknowledge.fao.org/handle/20.500.14283/i8665en | see ipm/corpus/SOURCES.md |
| ipm09_faw_karnataka | IPM | Fall armyworm advisory for maize farmers (example from Karnataka, India) | University of Agricultural Sciences (UAS), Bengaluru | https://www.uasbangalore.edu.in/ | see ipm/corpus/SOURCES.md |
| ipm10_pbw_biology | IPM | Pink bollworm in cotton: biology and monitoring | ICAR-Central Institute for Cotton Research (CICR) | https://cicr.org.in/ | see ipm/corpus/SOURCES.md |
| ipm11_pbw_management | IPM | Pink bollworm management practices | ICAR-Central Institute for Cotton Research (CICR) | https://cicr.org.in/ | see ipm/corpus/SOURCES.md |
| ipm12_cotton_raichur | IPM | Cotton IPM in India (example from north Karnataka) | University of Agricultural Sciences (UAS), Raichur | https://uasraichur.edu.in/ | see ipm/corpus/SOURCES.md |
| ipm13_esb_biology | IPM | Early shoot borer in sugarcane | ICAR-Sugarcane Breeding Institute (SBI) | https://sugarcane.res.in/ | see ipm/corpus/SOURCES.md |
| ipm14_esb_management | IPM | IPM for early shoot borer in sugarcane | University of Agricultural Sciences (UAS), Dharwad | https://www.uasd.edu/ | see ipm/corpus/SOURCES.md |
| ipm15_ragi_blast | IPM | Blast disease of finger millet (ragi) | ICAR-Indian Institute of Millets Research (IIMR) | https://www.millets.res.in/ | see ipm/corpus/SOURCES.md |
| ipm16_ragi_blast_management | IPM | Managing finger millet (ragi) blast (example from Karnataka, India) | University of Agricultural Sciences (UAS), Bengaluru | https://www.uasbangalore.edu.in/ | see ipm/corpus/SOURCES.md |
| ipm17_biocontrol_agents | IPM | Biological control agents used in IPM | ICAR-National Bureau of Agricultural Insect Resources (NBAIR) | https://nbair.res.in/ | see ipm/corpus/SOURCES.md |
| ipm18_traps | IPM | Pheromone traps, light traps and sticky traps | Directorate of Plant Protection, Quarantine & Storage (Govt. of India) | https://ppqs.gov.in/ | see ipm/corpus/SOURCES.md |
| ipm19_safe_pesticide_use | IPM | Safe and judicious use of pesticides | Directorate of Plant Protection, Quarantine & Storage (Govt. of India) | https://ppqs.gov.in/ | see ipm/corpus/SOURCES.md |
| ipm20_extension_plant_clinics | IPM | Getting plant protection help: extension services and plant clinics | CABI (PlantwisePlus programme) | https://www.cabi.org/ | see ipm/corpus/SOURCES.md |
| ipm21_farmer_field_schools | IPM | Farmer Field Schools for learning IPM | FAO | https://www.fao.org/farmer-field-schools/en/ | see ipm/corpus/SOURCES.md |
| ipm22_weather_and_pests | IPM | How weather drives pest and disease outbreaks | FAO (Plant Production and Protection) | https://www.fao.org/plant-production-protection/en/ | see ipm/corpus/SOURCES.md |
| ipm23_cultural_practices | IPM | Cultural practices that prevent pests | FAO | https://www.fao.org/pest-and-pesticide-management/ipm/integrated-pest-management/en/ | see ipm/corpus/SOURCES.md |
| ipm24_natural_enemies | IPM | Conserving natural enemies in the field | ICAR-National Bureau of Agricultural Insect Resources (NBAIR) | https://nbair.res.in/ | see ipm/corpus/SOURCES.md |
| ipm25_rice_global | IPM | Rice planthoppers and stem borers in Asia | International Rice Research Institute (IRRI) | https://www.irri.org/ | see ipm/corpus/SOURCES.md |
| ipm26_faw_africa | IPM | Fall armyworm in Africa and the Americas | CIMMYT (International Maize and Wheat Improvement Center) | https://www.cimmyt.org/ | see ipm/corpus/SOURCES.md |
| ipm27_pesticide_code | IPM | International Code of Conduct on Pesticide Management | FAO and WHO | https://www.fao.org/pest-and-pesticide-management/pesticide-risk-reduction/code-conduct/en/ | see ipm/corpus/SOURCES.md |
| ipm28_finger_millet_africa | IPM | Finger millet blast in East Africa and South Asia | ICRISAT (International Crops Research Institute for the Semi-Arid Tropics) | https://www.icrisat.org/ | see ipm/corpus/SOURCES.md |
| ipm29_pbw_usa | IPM | Pink bollworm eradication in the United States | USDA Animal and Plant Health Inspection Service (APHIS) | https://www.aphis.usda.gov/ | see ipm/corpus/SOURCES.md |
| ipm30_aphids | IPM | Aphids: small sap-sucking insects | University of California Statewide IPM Program (UC IPM) | https://ipm.ucanr.edu/ | see ipm/corpus/SOURCES.md |
| ipm31_whitefly | IPM | Whitefly in cotton and vegetables | ICAR-Central Institute for Cotton Research (CICR) | https://cicr.org.in/ | see ipm/corpus/SOURCES.md |
| ipm32_thrips | IPM | Thrips: tiny insects that scrape leaves | Tamil Nadu Agricultural University (TNAU) | https://tnau.ac.in/ | see ipm/corpus/SOURCES.md |
| ipm33_mites | IPM | Spider mites and other mites | University of California Statewide IPM Program (UC IPM) | https://ipm.ucanr.edu/ | see ipm/corpus/SOURCES.md |
| ipm34_jassids | IPM | Jassids (leafhoppers) in cotton, okra and other crops | ICAR-Central Institute for Cotton Research (CICR) | https://cicr.org.in/ | see ipm/corpus/SOURCES.md |
| ipm35_termites | IPM | Termites in field crops | Tamil Nadu Agricultural University (TNAU) | https://tnau.ac.in/ | see ipm/corpus/SOURCES.md |
| ipm36_white_grub | IPM | White grubs in soil | University of Agricultural Sciences (UAS), Dharwad | https://www.uasd.edu/ | see ipm/corpus/SOURCES.md |
| ipm37_rats | IPM | Rats and rodents in crops and stores | Directorate of Plant Protection, Quarantine & Storage (Govt. of India) | https://ppqs.gov.in/ | see ipm/corpus/SOURCES.md |
| ipm38_when_to_spray | IPM | When should you spray a pesticide? | Directorate of Plant Protection, Quarantine & Storage (Govt. of India) | https://ppqs.gov.in/ | see ipm/corpus/SOURCES.md |
| ipm39_yellow_leaves | IPM | Yellow leaves: pest, disease or nutrient deficiency? | Tamil Nadu Agricultural University (TNAU) | https://tnau.ac.in/ | see ipm/corpus/SOURCES.md |
| ipm40_neem | IPM | Neem products in pest management | Tamil Nadu Agricultural University (TNAU) | https://tnau.ac.in/ | see ipm/corpus/SOURCES.md |
| ipm41_trichoderma | IPM | Trichoderma: a friendly fungus against soil diseases | ICAR-National Bureau of Agricultural Insect Resources (NBAIR) | https://nbair.res.in/ | see ipm/corpus/SOURCES.md |
| ipm42_bt | IPM | Bt (Bacillus thuringiensis) bio-insecticide | University of California Statewide IPM Program (UC IPM) | https://ipm.ucanr.edu/ | see ipm/corpus/SOURCES.md |
| ipm43_seed_treatment | IPM | Seed treatment: protecting the crop from day one | Directorate of Plant Protection, Quarantine & Storage (Govt. of India) | https://ppqs.gov.in/ | see ipm/corpus/SOURCES.md |
| ipm44_pesticide_label | IPM | Reading a pesticide label and working out the dose per acre | Directorate of Plant Protection, Quarantine & Storage (Govt. of India) | https://ppqs.gov.in/ | see ipm/corpus/SOURCES.md |
| ipm45_crop_dying | IPM | Why is my crop dying? Wilting and sudden drying | CABI (PlantwisePlus programme) | https://www.cabi.org/ | see ipm/corpus/SOURCES.md |
| ipm46_rice_pests_overview | IPM | Main pests of rice and how to recognise them | ICAR-Indian Institute of Rice Research (IIRR) | https://www.icar-iirr.org/ | see ipm/corpus/SOURCES.md |
| ipm47_maize_pests_overview | IPM | Worms and other pests in maize | ICAR-Indian Institute of Maize Research (IIMR) | https://iimr.res.in/ | see ipm/corpus/SOURCES.md |
| ipm48_sugarcane_pests_overview | IPM | Insect pests of sugarcane | ICAR-Sugarcane Breeding Institute (SBI) | https://sugarcane.res.in/ | see ipm/corpus/SOURCES.md |
| ipm49_cotton_pests_overview | IPM | Which spray for cotton? Know the pest first | ICAR-Central Institute for Cotton Research (CICR) | https://cicr.org.in/ | see ipm/corpus/SOURCES.md |
| soil01_soil_health_card | Soil | Soil Health Card scheme | Soil Health Card portal, Dept of Agriculture and Farmers Welfare, Government of India | https://soilhealth.dac.gov.in/ | OK (loads) - VERIFY content |
| soil02_reading_soil_test | Soil | How to read a soil test report (low, medium, high ratings) | ICAR-Indian Institute of Soil Science (Harit Dhara e-magazine) | https://iiss.icar.gov.in/eMagazine/v4i1/12.pdf | Did not load from our network (slow server) - VERIFY in a browser |
| soil03_soil_sampling | Soil | How to take a soil sample from your field | Soil Health Card scheme guidelines, Dept of Agriculture and Farmers Welfare | https://soilhealth.dac.gov.in/files/Implementation.pdf | OK (loads) - VERIFY content |
| soil04_acid_soils | Soil | Acid soils and liming | Indian Council of Agricultural Research (ICAR): Acid soils of India | https://icar.org.in/sites/default/files/2026-07/Acid%20Soils%20of%20India.pdf | OK (loads) - VERIFY content |
| soil05_saline_sodic_soils | Soil | Salty (saline) and sodic soils | ICAR-Central Soil Salinity Research Institute (ICAR news: sodic soil reclamation with gypsum) | https://icar.org.in/en/node/4602 | OK (loads) - VERIFY content |
| soil06_organic_matter | Soil | Why soil organic matter matters | FAO Soils Bulletin 80: The importance of soil organic matter | https://www.fao.org/4/a0100e/a0100e00.htm | OK (loads) - VERIFY content |
| soil07_compost | Soil | Making compost on the farm | FAO: On-farm composting methods | https://www.fao.org/4/y5104e/y5104e00.htm | OK (loads) - VERIFY content |
| soil08_vermicompost | Soil | Vermicompost (earthworm compost) | Vikaspedia (Government of India portal) | https://en.vikaspedia.in/viewcontent/agriculture/farm-based-enterprises/vermicomposting | OK in browser - VERIFY content |
| soil09_green_manure | Soil | Green manure and cover crops | FAO Soils Bulletin 80: The importance of soil organic matter | https://www.fao.org/4/a0100e/a0100e07.htm | OK (loads) - VERIFY content |
| soil10_biofertilizers | Soil | Biofertilizers: Rhizobium, Azospirillum, Azotobacter and PSB | Vikaspedia (Government of India portal) | https://en.vikaspedia.in/viewcontent/agriculture/agri-inputs/bio-inputs/bioinputs-for-nutrient-management/biofertilizers | OK in browser - VERIFY content |
| soil11_fertilizer_by_soil_test | Soil | Use fertilizer according to the soil test | ICAR: Kharif agro-advisories for farmers 2025 | https://icar.org.in/sites/default/files/Circulars/ICAR-En-Kharif-Agro-Advisories-for-Farmers-2025.pdf | OK (loads) - VERIFY content |
| soil12_micronutrients_karnataka | Soil | Zinc, boron and sulphur deficiency in Karnataka soils | ICAR: Kharif agro-advisories (Bhoochetana soil nutrient guidance) | https://icar.org.in/sites/default/files/Circulars/ICAR-En-Kharif-Agro-Advisories-for-Farmers-2025.pdf | OK (loads) - VERIFY content |
| soil13_neem_coated_urea | Soil | Neem-coated urea | Press Information Bureau (PIB), Government of India | https://static.pib.gov.in/WriteReadData/specificdocs/documents/2021/nov/doc202111131.pdf | OK (loads) - VERIFY content |
| soil14_karnataka_soils | Soil | Red and black soils of Karnataka | ICAR-CRIDA and UAS Dharwad: District agriculture contingency plan | https://www.icar-crida.res.in/CP/Karnataka/UAS,%20Dharward/KA7-Dharwad%203.2.2011.pdf | OK (loads) - VERIFY content |
| soil15_soil_erosion | Soil | Stop soil erosion: bunds, contour farming and cover | ICAR-CRIDA and UAS Raichur: District agriculture contingency plan | https://www.icar-crida.res.in/CP/Karnataka/UAS,%20Raichur/KA10-Raichur%203.2.2011.pdf | OK (loads) - VERIFY content |
| soil16_conservation_agriculture | Soil | Conservation agriculture: less tillage, keep soil covered, rotate crops | FAO: Conservation Agriculture | https://www.fao.org/conservation-agriculture/en/ | OK (loads) - VERIFY content |
| soil17_crop_residue | Soil | Do not burn crop residues | FAO: Conservation Agriculture | https://www.fao.org/conservation-agriculture/en/ | OK (loads) - VERIFY content |
| soil18_texture_water | Soil | Soil texture and how much water the soil can hold | FAO Irrigation Water Management training manual: Soil and water | https://www.fao.org/4/r4082e/r4082e03.htm | OK (loads) - VERIFY content |
| soil19_organic_farming_pkvy | Soil | Organic farming and the PKVY scheme | Government of India (myScheme): Paramparagat Krishi Vikas Yojana | https://www.myscheme.gov.in/schemes/pkvy | OK in browser - VERIFY content |
| soil20_natural_farming | Soil | Natural farming practices: jeevamrutha, mulching and intercropping | UAS Dharwad training module, National Mission on Natural Farming | https://naturalfarming.dac.gov.in/uploads/trainingmodule/Karnataka/UniversityofAgriculturalSciencesDharwadKarnataka.pdf | OK (loads) - VERIFY content |
| soil21_crop_suitability | Soil | Crop suitability: which crop suits my soil and climate? | FAO ECOCROP database | https://www.fao.org/land-water/resources/tools/databases/ecocrop/en | OK (loads) - VERIFY content |
| soil22_soilgrids | Soil | Where AgriBot's soil data come from (SoilGrids) | ISRIC - World Soil Information | https://www.isric.org/explore/soilgrids | OK (loads) - VERIFY content |
| soil23_ragi_soil | Soil | Soil and fertilizer for finger millet (ragi) | ICAR-Indian Institute of Millets Research: Package of practices for finger millet | https://www.millets.res.in/technologies/1-Recommended_Package_of_Practices-Finger_Millet.pdf | OK (loads) - VERIFY content |
| soil24_soil_ph_crop | Soil | Soil pH and crop choice | FAO ECOCROP database | https://www.fao.org/land-water/resources/tools/databases/ecocrop/en | OK (loads) - VERIFY content |
| water01_crop_water_need | Water | How much water does my crop need? (evapotranspiration, ET0) | FAO Irrigation and Drainage Paper 56, Chapter 1 | https://www.fao.org/4/x0490e/x0490e04.htm | OK (loads) - VERIFY content |
| water02_crop_coefficient | Water | Crop coefficient (Kc) and crop stages | FAO Irrigation and Drainage Paper 56, Chapter 6 | https://www.fao.org/4/x0490e/x0490e0b.htm | OK (loads) - VERIFY content |
| water03_effective_rain | Water | Effective rainfall: how much rain the crop can use | FAO Irrigation Water Management training manual 3: Irrigation water needs | https://www.fao.org/4/s2022e/s2022e08.htm | OK (loads) - VERIFY content |
| water04_when_to_irrigate | Water | When and how much to irrigate (irrigation scheduling) | FAO Irrigation Water Management training manual 4: Irrigation scheduling | https://www.fao.org/4/t7202e/t7202e06.htm | OK (loads) - VERIFY content |
| water05_critical_stages | Water | Critical crop stages for water | FAO Irrigation Water Management training manual 4: Influence of water shortages on yields | https://www.fao.org/4/t7202e/t7202e05.htm | OK (loads) - VERIFY content |
| water06_drip_irrigation | Water | Drip irrigation | FAO Irrigation Water Management training manual 5: Irrigation methods, Chapter 6 | https://www.fao.org/4/s8684e/s8684e07.htm | OK (loads) - VERIFY content |
| water07_sprinkler | Water | Sprinkler irrigation | FAO Irrigation Water Management training manual 5: Irrigation methods, Chapter 5 | https://www.fao.org/4/s8684e/s8684e06.htm | OK (loads) - VERIFY content |
| water08_furrow_irrigation | Water | Furrow irrigation and alternate furrows | FAO Irrigation Water Management training manual 5: Irrigation methods, Chapter 3 | https://www.fao.org/4/s8684e/s8684e04.htm | OK (loads) - VERIFY content |
| water09_basin_rice | Water | Basin irrigation for rice | FAO Irrigation Water Management training manual 5: Irrigation methods, Chapter 2 | https://www.fao.org/4/s8684e/s8684e03.htm | OK (loads) - VERIFY content |
| water10_awd_rice | Water | Saving water in rice (paddy): alternate wetting and drying (AWD) | International Rice Research Institute (IRRI), Rice Today | https://ricetoday.irri.org/less-water-no-yield-penalty-large-scale-philippine-study-confirms-alternate-wetting-and-drying-awd-works/ | OK (loads) - VERIFY content |
| water11_pmksy_per_drop | Water | PMKSY Per Drop More Crop (micro-irrigation subsidy) | Government of India (myScheme): Pradhan Mantri Krishi Sinchayee Yojana - Per Drop More Crop | https://www.myscheme.gov.in/schemes/pmksypdmc | OK in browser - VERIFY content |
| water12_pdmc_guidelines | Water | Per Drop More Crop guidelines: subsidy rates and conditions | Ministry of Agriculture and Farmers Welfare: PDMC operational guidelines 2023 | https://pmksy.gov.in/microirrigation/Archive/Revised_PDMC_Operational_Guidelines2023.pdf | OK (loads) - VERIFY content |
| water13_krishi_bhagya | Water | Krishi Bhagya: farm ponds (krishi honda) in Karnataka | MANAGE: Karnataka state government schemes (compendium) | https://www.manage.gov.in/fpoacademy/SGSchemes/karnataka.pdf | OK (loads) - VERIFY content |
| water14_in_situ_conservation | Water | Keep rainwater in the field: ridges, furrows and compartment bunds | ICAR-CRIDA and UAS Raichur: District agriculture contingency plan | https://www.icar-crida.res.in/CP/Karnataka/UAS,%20Raichur/KA10-Raichur%203.2.2011.pdf | OK (loads) - VERIFY content |
| water15_mulching | Water | Mulching to save soil moisture | ICAR-CRIDA and UAS Bengaluru: Mandya district agriculture contingency plan | https://www.icar-crida.res.in/CP/Karnataka/GKVK,%20Bangalore/KAR16-MANDYA%2031.03.2011.pdf | OK (loads) - VERIFY content |
| water16_deficit_irrigation | Water | Deficit irrigation: giving less water on purpose | FAO Water Reports 22: Deficit irrigation practices | https://www.fao.org/4/y3655e/y3655e00.htm | OK (loads) - VERIFY content |
| water17_water_quality | Water | Water quality for irrigation (salty borewell water) | FAO Irrigation and Drainage Paper 29: Water quality for agriculture | https://www.fao.org/4/t0234e/t0234e00.htm | OK (loads) - VERIFY content |
| water18_irrigation_need_model | Water | How AgriBot estimates irrigation need (Low, Medium, High) | FAO Irrigation and Drainage Paper 56, Chapter 2: FAO Penman-Monteith equation | https://www.fao.org/4/x0490e/x0490e06.htm | OK (loads) - VERIFY content |
| water19_sugarcane_water | Water | Saving water in sugarcane | FAO Irrigation Water Management training manual 5: Irrigation methods (drip) | https://www.fao.org/4/s8684e/s8684e07.htm | OK (loads) - VERIFY content |
| water20_watershed | Water | Watershed development (PMKSY Watershed Development Component) | Department of Land Resources, Government of India: WDC-PMKSY | https://wdcpmksy.dolr.gov.in/aboutus | OK (loads) - VERIFY content |
| water21_groundwater | Water | Protect groundwater: recharge your borewell | ICAR-CRIDA and UAS Bengaluru: Mandya district agriculture contingency plan | https://www.icar-crida.res.in/CP/Karnataka/GKVK,%20Bangalore/KAR16-MANDYA%2031.03.2011.pdf | OK (loads) - VERIFY content |
| water22_rice_water_need | Water | How much water does rice need? | FAO Irrigation Water Management training manual 3: Crop water needs | https://www.fao.org/4/s2022e/s2022e07.htm | OK (loads) - VERIFY content |
