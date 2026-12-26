# docs/data

Small per-donor fact tables that other roles cite. Aliases only; nothing here is a measurement of a
person beyond what the alias already implies, and anything that would be (exact timestamps, the size
of someone's time-zone move) stays in the run directory it was computed in.

| File | What | From |
|---|---|---|
| `rep_v33_local_clock.csv` | Per donor: whether their **local clock hours are trustworthy** for an hour-of-day candidate, and coarsely why. `clean` is true where the recorded `utcOffsetTimeline` is constant (the two clock fields then agree in every donor of both pools) or where `scheduleTimeZoneIdentifier` matches the recorded offset at every timeline start. | frontier, 2026-12-19, ledger C78's clock-robustness check (`runs/2026-12-19-c78/clockclean.csv`, which also holds the per-donor magnitudes) |

`rep_v33_local_clock.csv` exists because two export fields both look like a clock and are two
different quantities: `utcOffsetTimeline` is *where the person was*, per UTC day, from the offset the
uploader recorded; `scheduleTimeZoneIdentifier` is the zone the pump's basal **schedule** is anchored
to, which a traveller leaves behind. Any candidate that gates on local hours, and any statistic cut by
local hour, is only as good as this column for the donors it covers.
