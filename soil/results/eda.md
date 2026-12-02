# EDA - Crop suitability (Soil Health)

3,800 rows = 76 SoilGrids points in 9 districts x 10 years (2015-2024) x 5 crops.

## Class balance

- Suitable: 982 (26%)
- Moderately suitable: 1,625 (43%)
- Not suitable: 1,193 (31%)

![Rows per class](eda_class_balance.png)

## Missing values

No missing values (SoilGrids points with no data, e.g. towns or lakes, were skipped in fetch_data.py).

## Findings

**1. Rainfed rice and sugarcane are mostly Not suitable:** share Not suitable = cotton 21%, maize 16%, ragi 9%, rice 56%, sugarcane 55%. ECOCROP needs at least 1000 mm of rain a year for them, which most districts do not get without irrigation; ragi and maize fit the rainfall best.

![Share of each class by crop](eda_by_crop.png)

**2. Rainfall differs a lot between districts and years:** mean yearly rain is highest in Shivamogga (3439 mm) and lowest in Raichur (607 mm); the biggest year-to-year swing is in Shivamogga.

![Yearly rain by district (2015-2024)](eda_rain_by_district.png)

**3. Soil pH:** SoilGrids pH (0-30 cm) ranges from 5.42 to 7.78; the most acidic district on average is Shivamogga (5.8) and the least acidic is Dharwad (7.5).

![Mean soil pH by district (SoilGrids)](eda_ph_by_district.png)

**4. Texture:** soil points per texture class: medium 69, heavy 7. Mean clay is 35% and mean sand 40%.

![Soil texture class of the SoilGrids points](eda_texture_by_district.png)

**5. SoilGrids organic carbon looks high for Indian croplands:** median 11.2 g/kg (1.1%), while the Soil Health Card calls above 0.75% 'high' and many Karnataka farm soils test low or medium. This is a known limitation of global maps, so organic carbon is NOT used in the label rule.

![SoilGrids organic carbon of the points](eda_soc_histogram.png)

**6. Dry years change the answer:** the share of Not suitable rows (by the rule) was highest in 2018 (44%) and lowest in 2021 (9%), so the same field can move between classes from year to year.
