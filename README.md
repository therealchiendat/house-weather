# house-weather

A small home tool that shows how each room follows the weather and, once it earns it, warns in time to act before a room gets too hot or too cold.

The problem: in summer it can be only slightly warm outside, yet the sun makes the house hotter than outside and the heat pump can't keep up. In a cold snap it can fall behind the other way.

**Status: planned, nothing built yet.** Where to pick up: [CONTINUE.md](CONTINUE.md)

- [docs/plan.md](docs/plan.md): the agreed plan, with the tests it has to pass and when to stop
- [docs/evidence.md](docs/evidence.md): what a simulated, invented house showed, and what it can't show
- [sim/](sim/): that simulation (Python, NumPy and SciPy)

This is separate from the Skye weather app.

## Privacy
This repository is public. Room readings, heat pump and solar data, the diary, photos, floor plans, the address and network details stay on a computer at home and are never committed. `.gitignore` covers the `data/` and `private/` folders, but check before every commit.
