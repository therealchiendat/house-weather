# Evidence so far

All of this comes from an **invented house with synthetic weather** (`sim/`), set up to have the problem. The real house will give other numbers.

| Tried in the simulation | Result |
|---|---|
| Outside shades on west windows (55% less sun) | days over 26° fell from 160 to 5, of 560 |
| Indoor shades (18% less sun) | 160 to 76, of 560 |
| Heat pump 50% bigger, summer | 160 to 51, of 560 |
| Heat pump 50% bigger, winter | days under 19° fell from 53 to 0, of 560 |
| Warming 2° from the afternoon before a cold snap | nights under 19° fell from 41 to 25, of 60 |

| Predicting tomorrow | Model's miss | "Same as yesterday" |
|---|---|---|
| Summer peak | 0.71° | 1.18° |
| Winter low | 0.37° | 0.69° |

What it taught:
- **Fixing beats predicting.** The biggest gains came from shade and capacity, not from a forecast.
- The model's gain is mostly fewer false alarms. In summer it caught 48 of 76 hot days with 9 false alarms; "same as yesterday" caught 46 with 31.
- A model fitted in winter doesn't work in summer (1.62° off), so summer can't be judged before late summer 2027.
- The model can't say how well insulated a house is or what blinds would save.
- These scores flatter the model: the invented house has almost the same shape as the model, perfect records and one sensor.

To rerun, from `sim/`: `python3 sim.py s` (summer), `python3 sim.py w` (winter), then `extra.py`, `preheat.py`, `transfer.py`. The saved outputs are the `.txt` files.
