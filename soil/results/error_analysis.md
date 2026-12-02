# Error analysis - Transformer (2 attention layers)

92 of 760 test rows are wrong (12.1%).

| Reason pattern | Count |
|---|---|
| noisy label | 76 |
| near a class cut-off | 16 |

*noisy label* = the 10% random label noise changed this row, so the model was actually right by the rule. *near a class cut-off* = the value is close to a threshold, so a small error flips the class.

## 20 wrong test predictions

| district | year | crop | phh2o | texture_class | rain_mm | temp_c | suitability | predicted | reason |
|---|---|---|---|---|---|---|---|---|---|
| Hassan | 2022 | ragi | 6.8 | medium | 1428.1 | 23.1 | Not suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Belagavi | 2015 | maize | 7.22 | heavy | 575.7 | 25.6 | Suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Mysuru | 2018 | cotton | 6.7 | medium | 744.2 | 24.1 | Moderately suitable | Suitable | near a class cut-off |
| Belagavi | 2018 | ragi | 6.75 | medium | 763.9 | 25.2 | Not suitable | Suitable | noisy label (rule says Suitable) |
| Raichur | 2018 | rice | 7.0 | heavy | 301.5 | 27.7 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Kalaburagi | 2016 | maize | 6.98 | medium | 869.2 | 26.5 | Moderately suitable | Suitable | noisy label (rule says Suitable) |
| Hassan | 2016 | ragi | 6.8 | medium | 493.2 | 24.8 | Moderately suitable | Suitable | near a class cut-off |
| Raichur | 2019 | rice | 7.08 | medium | 508.6 | 27.9 | Moderately suitable | Not suitable | noisy label (rule says Not suitable) |
| Shivamogga | 2021 | ragi | 5.42 | medium | 3816.3 | 25.4 | Not suitable | Moderately suitable | near a class cut-off |
| Mandya | 2019 | rice | 6.62 | medium | 884.9 | 24.9 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Bengaluru Rural | 2023 | maize | 6.52 | medium | 754.3 | 24.0 | Not suitable | Suitable | noisy label (rule says Suitable) |
| Belagavi | 2020 | rice | 7.1 | medium | 1245.0 | 25.0 | Suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Hassan | 2019 | rice | 6.85 | medium | 846.4 | 24.8 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Mysuru | 2018 | cotton | 7.3 | medium | 744.2 | 24.1 | Moderately suitable | Suitable | near a class cut-off |
| Kalaburagi | 2024 | ragi | 7.3 | medium | 987.1 | 26.8 | Suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Kalaburagi | 2018 | rice | 6.98 | medium | 476.0 | 27.1 | Suitable | Not suitable | noisy label (rule says Not suitable) |
| Belagavi | 2018 | rice | 6.9 | medium | 763.9 | 25.2 | Moderately suitable | Not suitable | noisy label (rule says Not suitable) |
| Hassan | 2024 | maize | 7.43 | medium | 1092.0 | 24.9 | Suitable | Moderately suitable | noisy label (rule says Moderately suitable) |
| Mysuru | 2017 | rice | 7.18 | medium | 967.8 | 23.8 | Moderately suitable | Not suitable | noisy label (rule says Not suitable) |
| Kalaburagi | 2020 | maize | 7.0 | medium | 1193.1 | 26.4 | Not suitable | Suitable | noisy label (rule says Suitable) |
