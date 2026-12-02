# Error analysis - Decision Tree

91 of 760 test rows are wrong (12.0%).

| Reason pattern | Count |
|---|---|
| noisy label | 75 |
| near a class cut-off | 12 |
| model mistake | 4 |

*noisy label* = the 10% random label noise changed this row, so the model was actually right by the rule. *near a class cut-off* = the value is close to a threshold, so a small error flips the class.

## 20 wrong test predictions

| district | year | crop | phh2o | texture_class | rain_mm | temp_c | suitability | predicted | reason |
|---|---|---|---|---|---|---|---|---|---|
| Bengaluru Rural | 2017 | ragi | 6.63 | medium | 1088.1 | 23.7 | Moderately suitable | Suitable | noisy label (rule says Suitable) |
| Dharwad | 2016 | ragi | 7.58 | medium | 995.0 | 25.1 | Suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Shivamogga | 2017 | ragi | 5.42 | medium | 2592.6 | 25.7 | Not suitable | Moderately suitable | near a class cut-off |
| Bengaluru Rural | 2018 | cotton | 6.55 | medium | 586.3 | 24.0 | Suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Mysuru | 2018 | sugarcane | 6.7 | medium | 744.2 | 24.1 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Mandya | 2021 | rice | 6.62 | medium | 1229.0 | 23.7 | Not suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Kalaburagi | 2016 | sugarcane | 6.98 | medium | 869.2 | 26.5 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Dharwad | 2023 | rice | 7.78 | medium | 887.0 | 25.5 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Mandya | 2018 | sugarcane | 6.62 | medium | 750.6 | 24.2 | Moderately suitable | Not suitable | noisy label (rule says Not suitable) |
| Hassan | 2024 | maize | 7.08 | medium | 1092.0 | 24.9 | Suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Mandya | 2021 | sugarcane | 6.8 | medium | 1229.0 | 23.7 | Not suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Dharwad | 2016 | rice | 7.4 | medium | 995.0 | 25.1 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Shivamogga | 2022 | maize | 6.15 | medium | 3762.5 | 25.1 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Mandya | 2022 | sugarcane | 6.75 | medium | 1914.9 | 23.4 | Not suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Mandya | 2021 | sugarcane | 6.8 | medium | 1229.0 | 23.7 | Not suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Bengaluru Rural | 2021 | rice | 6.55 | medium | 1173.9 | 23.3 | Not suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Belagavi | 2023 | rice | 7.22 | heavy | 638.6 | 25.8 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Belagavi | 2021 | maize | 6.95 | medium | 1103.2 | 24.9 | Moderately suitable | Suitable | noisy label (rule says Suitable) |
| Dharwad | 2017 | cotton | 7.5 | heavy | 899.6 | 25.0 | Not suitable | Suitable | noisy label (rule says Suitable) |
| Mysuru | 2023 | sugarcane | 6.7 | medium | 754.3 | 24.3 | Suitable | Not suitable | noisy label (rule says Not suitable) |
