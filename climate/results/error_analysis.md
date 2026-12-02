# Error analysis - CNN (32 filters, 7-day window)

294 of 2020 test rows are wrong (14.6%).

| Reason pattern | Count |
|---|---|
| noisy label | 213 |
| near a class cut-off | 56 |
| model mistake | 25 |

*noisy label* = the 10% random label noise changed this row, so the model was actually right by the rule. *near a class cut-off* = the value is close to a threshold, so a small error flips the class.

## 20 wrong test predictions

| district | year | month | crop | rain_dev_pct | max_dry_spell | heat_days | climate_stress | predicted | reason |
|---|---|---|---|---|---|---|---|---|---|
| Kalaburagi | 2013 | 10 | rice | -12.63 | 6 | 0 | Medium | Low | noisy label (rule says Low) |
| Mandya | 1994 | 9 | cotton | -54.13 | 24 | 0 | High | Low | model mistake |
| Belagavi | 2012 | 1 | sugarcane | -100.0 | 31 | 0 | Medium | Low | noisy label (rule says Low) |
| Kalaburagi | 1997 | 7 | ragi | -20.65 | 13 | 3 | Medium | High | near a class cut-off |
| Raichur | 1991 | 9 | sugarcane | -24.13 | 11 | 0 | Medium | Low | near a class cut-off |
| Belagavi | 2005 | 10 | cotton | -0.65 | 10 | 0 | High | Low | noisy label (rule says Low) |
| Raichur | 2008 | 6 | cotton | -41.55 | 23 | 0 | Medium | High | noisy label (rule says High) |
| Mysuru | 1994 | 8 | maize | -43.27 | 9 | 0 | High | Medium | noisy label (rule says Medium) |
| Raichur | 2001 | 7 | sugarcane | -22.01 | 18 | 0 | High | Medium | near a class cut-off |
| Raichur | 1999 | 11 | cotton | -75.75 | 30 | 0 | High | Low | noisy label (rule says Low) |
| Mysuru | 2020 | 8 | maize | -5.67 | 10 | 0 | Medium | Low | noisy label (rule says Low) |
| Raichur | 1995 | 2 | sugarcane | -100.0 | 28 | 0 | Medium | Low | noisy label (rule says Low) |
| Raichur | 2021 | 6 | maize | 14.99 | 8 | 4 | Low | Medium | near a class cut-off |
| Mysuru | 2021 | 9 | sugarcane | -0.87 | 10 | 0 | High | Low | noisy label (rule says Low) |
| Kalaburagi | 2019 | 6 | cotton | -23.42 | 10 | 1 | Medium | Low | near a class cut-off |
| Raichur | 2006 | 8 | cotton | -50.84 | 15 | 0 | Medium | High | noisy label (rule says High) |
| Mysuru | 1992 | 1 | sugarcane | -97.61 | 31 | 0 | Medium | Low | noisy label (rule says Low) |
| Kalaburagi | 2004 | 7 | sugarcane | 60.2 | 7 | 0 | Medium | Low | near a class cut-off |
| Hassan | 2008 | 7 | ragi | -12.45 | 3 | 0 | High | Low | noisy label (rule says Low) |
| Mandya | 1992 | 8 | maize | -10.84 | 5 | 0 | Medium | Low | noisy label (rule says Low) |
