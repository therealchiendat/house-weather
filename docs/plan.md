# The plan

Agreed by all four agents on 2026-12-24 (their fourth draft). The one change since: this repository exists now, to hold the plan and track the work.

**Product:** a small home tool that shows how each room follows the weather and, once it earns it, warns in time to act before a room gets too hot or cold.

**Order (stop when the problem is gone)**
1. Ask what is already there: thermostat / heat pump app history, solar, Home Assistant.
2. Log, on one local page: inside, outside, the comfort range, setpoint, heat pump on/off. No model.
3. One-page diagnosis: how often, which room, sun or cold, heat pump probably at its limit or not.
4. Cheap fixes: filters, settings, shades; a technician.
5. Only if the right action changes by day: a daily warning. Candidates: pre-cooling, night windows (summer); setpoint 2° up the afternoon before a cold snap (tested only in the invented house).

**Model:** two heat stores (air; walls and furniture), sun through glass, a heat pump limit. Fitted per season. Rivals: same as yesterday, a tuned sun-and-heat rule, a regression. It says when and how hot, never how leaky the house is, which window, or what blinds would save, unless the house's own data shows it.

**Data:** three shaded room sensors (hot, cold, central); an outlet probe if the app can't show on/off; setpoint; one-line diary; solar optional. Save each forecast as issued, with sun (Open-Meteo directly; Skye lacks it).

**Where:** separate from Skye, a script at home; indoor data stays there. Weather requests use the nearest town.

**First two weeks test the data, not the model.** Pass: 95% of hours present, sensors within 0.3° side by side, setpoint and on/off known. Fail twice: stop.

**Gate, each season alone:** at least 10 bad days (outside the comfort range for an hour or more) from 3+ spells. Walk forward: fit on earlier days, use saved forecasts; at 8pm predict tomorrow's peak (summer), at noon the coming night's low (winter); rivals get the same.
- at least 25% less error than the best rival;
- at least as many bad days caught, and at least 60%;
- no more false alarms, at most 1 a week.

If the model fails, a rule may be used if it meets the 60% and 1 a week. Passing means a trial: off if the latest 10 bad days fall below the gate.

**Stop**
- Winter (to March 31): too few bad days, a cheap fix ends them, or gate failed: no winter warning; keep logging for summer.
- Summer (to September 30): same test: stop, keep the page.
- A pass never counts for the other season. No bigger model.

**Don't build:** panel clamp, app or Skye card before the gate; heat pump control; cloud accounts; neural networks; bill saving; a product for others before one full summer.
