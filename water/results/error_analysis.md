# Error analysis - Decision Tree

342 of 2249 test rows are wrong (15.2%).

| Reason pattern | Count |
|---|---|
| noisy label | 211 |
| near a class cut-off | 88 |
| model mistake | 43 |

*noisy label* = the 10% random label noise changed this row, so the model was actually right by the rule. *near a class cut-off* = the value is close to a threshold, so a small error flips the class.

## 20 wrong test predictions

| district | year | week | crop | crop_stage | rain_mm | etc_mm | irrigation_need | predicted | reason |
|---|---|---|---|---|---|---|---|---|---|
| Bengaluru Rural | 2020 | 21 | sugarcane | development | 12.37 | 39.52 | Low | Medium | noisy label (rule says Medium) |
| Mandya | 2024 | 31 | sugarcane | mid_season | 28.78 | 30.06 | Low | Medium | near a class cut-off |
| Dharwad | 2021 | 44 | ragi | late_season | 7.05 | 6.19 | Low | Medium | model mistake |
| Dharwad | 2022 | 48 | sugarcane | late_season | 2.4 | 15.51 | Low | High | noisy label (rule says High) |
| Mysuru | 2015 | 33 | cotton | development | 18.99 | 23.59 | Medium | Low | model mistake |
| Raichur | 2015 | 39 | cotton | mid_season | 8.19 | 34.98 | Low | High | noisy label (rule says High) |
| Bengaluru Rural | 2021 | 23 | sugarcane | mid_season | 36.8 | 40.43 | Medium | Low | near a class cut-off |
| Bengaluru Rural | 2017 | 28 | sugarcane | mid_season | 8.57 | 40.74 | High | Low | near a class cut-off |
| Bengaluru Rural | 2022 | 32 | sugarcane | mid_season | 9.38 | 30.36 | High | Medium | near a class cut-off |
| Mysuru | 2019 | 12 | sugarcane | development | 0.0 | 37.78 | Medium | High | noisy label (rule says High) |
| Belagavi | 2023 | 45 | sugarcane | late_season | 30.29 | 16.66 | Medium | High | noisy label (rule says Low) |
| Raichur | 2016 | 35 | sugarcane | mid_season | 42.14 | 38.21 | Medium | Low | noisy label (rule says Low) |
| Dharwad | 2020 | 24 | sugarcane | mid_season | 65.85 | 34.19 | High | Low | noisy label (rule says Low) |
| Bengaluru Rural | 2016 | 29 | cotton | development | 29.35 | 21.35 | Medium | Low | noisy label (rule says Low) |
| Kalaburagi | 2024 | 28 | sugarcane | mid_season | 32.43 | 36.05 | Medium | Low | near a class cut-off |
| Mandya | 2017 | 19 | sugarcane | development | 20.6 | 27.07 | Medium | Low | model mistake |
| Hassan | 2018 | 11 | sugarcane | development | 28.95 | 29.84 | Low | Medium | near a class cut-off |
| Bengaluru Rural | 2016 | 30 | ragi | initial | 85.11 | 8.36 | Medium | Low | noisy label (rule says Low) |
| Mysuru | 2019 | 43 | sugarcane | mid_season | 28.23 | 24.99 | Low | Medium | model mistake |
| Bengaluru Rural | 2017 | 47 | sugarcane | late_season | 0.83 | 16.57 | Low | High | noisy label (rule says High) |
