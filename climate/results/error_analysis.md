# Error analysis - Decision Tree

218 of 2020 test rows are wrong (10.8%).

| Reason pattern | Count |
|---|---|
| noisy label | 204 |
| model mistake | 9 |
| near a class cut-off | 5 |

*noisy label* = the 10% random label noise changed this row, so the model was actually right by the rule. *near a class cut-off* = the value is close to a threshold, so a small error flips the class.

## 20 wrong test predictions

| district | year | month | crop | rain_dev_pct | max_dry_spell | heat_days | climate_stress | predicted | reason |
|---|---|---|---|---|---|---|---|---|---|
| Kalaburagi | 2018 | 9 | cotton | -56.16 | 10 | 0 | Low | Medium | noisy label (rule says Medium) |
| Bengaluru Rural | 2015 | 7 | ragi | -65.57 | 9 | 0 | Low | High | noisy label (rule says High) |
| Shivamogga | 1999 | 7 | maize | 20.14 | 1 | 0 | Low | High | model mistake |
| Mysuru | 1997 | 8 | cotton | 22.08 | 4 | 0 | Medium | Low | noisy label (rule says Low) |
| Shivamogga | 2015 | 8 | ragi | -9.61 | 0 | 0 | High | Low | noisy label (rule says Low) |
| Bengaluru Rural | 1994 | 7 | sugarcane | 44.91 | 8 | 0 | High | Low | noisy label (rule says Low) |
| Mandya | 1994 | 9 | rice | -54.13 | 24 | 0 | Low | High | noisy label (rule says High) |
| Hassan | 2016 | 4 | sugarcane | -86.46 | 30 | 0 | High | Low | noisy label (rule says Low) |
| Bengaluru Rural | 1994 | 11 | sugarcane | -32.44 | 21 | 0 | Medium | High | noisy label (rule says High) |
| Raichur | 2009 | 6 | maize | 9.5 | 9 | 7 | Low | Medium | noisy label (rule says Medium) |
| Mandya | 1999 | 9 | cotton | 2.89 | 12 | 0 | High | Low | noisy label (rule says Low) |
| Mysuru | 2008 | 11 | cotton | -16.14 | 19 | 0 | High | Medium | noisy label (rule says Medium) |
| Raichur | 2014 | 11 | sugarcane | -26.54 | 16 | 0 | High | Low | noisy label (rule says Low) |
| Shivamogga | 2022 | 9 | ragi | 0.95 | 4 | 0 | Medium | Low | noisy label (rule says Low) |
| Belagavi | 2004 | 10 | cotton | -65.2 | 16 | 0 | Medium | High | noisy label (rule says High) |
| Mandya | 2002 | 7 | ragi | -62.61 | 10 | 0 | Medium | High | noisy label (rule says High) |
| Mysuru | 1991 | 10 | sugarcane | -5.14 | 20 | 0 | High | Medium | noisy label (rule says Medium) |
| Kalaburagi | 1997 | 8 | sugarcane | -42.3 | 5 | 0 | High | Medium | noisy label (rule says Medium) |
| Kalaburagi | 2008 | 8 | maize | 74.4 | 7 | 0 | Low | Medium | noisy label (rule says Medium) |
| Kalaburagi | 2003 | 9 | cotton | -51.25 | 18 | 0 | Low | High | noisy label (rule says High) |
