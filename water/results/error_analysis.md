# Error analysis - LSTM (16 memory cells)

290 of 2249 test rows are wrong (12.9%).

| Reason pattern | Count |
|---|---|
| noisy label | 179 |
| near a class cut-off | 84 |
| model mistake | 27 |

*noisy label* = the 10% random label noise changed this row, so the model was actually right by the rule. *near a class cut-off* = the value is close to a threshold, so a small error flips the class.

## 20 wrong test predictions

| district | year | week | crop | crop_stage | rain_mm | etc_mm | irrigation_need | predicted | reason |
|---|---|---|---|---|---|---|---|---|---|
| Mysuru | 2019 | 32 | sugarcane | mid_season | 77.78 | 26.74 | High | Low | noisy label (rule says Low) |
| Hassan | 2021 | 2 | sugarcane | initial | 2.13 | 8.35 | High | Medium | near a class cut-off |
| Kalaburagi | 2021 | 26 | sugarcane | mid_season | 37.58 | 39.95 | Low | Medium | near a class cut-off |
| Belagavi | 2015 | 29 | sugarcane | mid_season | 13.55 | 39.36 | Medium | High | near a class cut-off |
| Hassan | 2018 | 32 | ragi | development | 24.87 | 16.19 | High | Low | noisy label (rule says Low) |
| Shivamogga | 2015 | 33 | sugarcane | mid_season | 149.1 | 30.25 | High | Low | noisy label (rule says Low) |
| Belagavi | 2020 | 40 | rice | late_season | 21.73 | 17.32 | Low | Medium | model mistake |
| Belagavi | 2016 | 39 | cotton | mid_season | 31.97 | 23.47 | High | Low | noisy label (rule says Low) |
| Kalaburagi | 2015 | 29 | maize | development | 8.48 | 30.08 | High | Medium | near a class cut-off |
| Dharwad | 2023 | 32 | ragi | development | 16.33 | 17.2 | Low | Medium | near a class cut-off |
| Bengaluru Rural | 2015 | 35 | sugarcane | mid_season | 5.38 | 46.14 | Low | High | noisy label (rule says High) |
| Dharwad | 2021 | 7 | sugarcane | initial | 5.08 | 13.24 | Medium | High | near a class cut-off |
| Hassan | 2016 | 32 | sugarcane | mid_season | 8.04 | 37.25 | Low | High | noisy label (rule says High) |
| Belagavi | 2015 | 51 | sugarcane | late_season | 0.0 | 21.9 | Medium | High | noisy label (rule says High) |
| Bengaluru Rural | 2021 | 37 | cotton | mid_season | 1.07 | 30.92 | Low | High | noisy label (rule says High) |
| Hassan | 2016 | 33 | rice | mid_season | 14.21 | 37.02 | Low | Medium | noisy label (rule says Medium) |
| Hassan | 2023 | 44 | sugarcane | late_season | 6.44 | 18.9 | Medium | High | near a class cut-off |
| Kalaburagi | 2016 | 31 | rice | development | 48.92 | 26.8 | High | Low | noisy label (rule says Low) |
| Dharwad | 2022 | 15 | sugarcane | development | 7.08 | 30.01 | Medium | High | noisy label (rule says High) |
| Belagavi | 2019 | 19 | sugarcane | development | 0.37 | 48.88 | Medium | High | noisy label (rule says High) |
