# Role: eda — exploratory data analysis

Observational, summative, factual analysis of the donor data. Findings go to the live distribution study, not to a
dosing change: candidate mechanisms are frontier's. The study's notes and method lessons up to 2026-12-25 are in
`docs/archive/2026-12-25/agents/eda.md`.

- **ISF is not identifiable from closed-loop data by regression on delivered insulin.** The ISF yardstick
  (`analysis/dist_views/ice/isf_yardstick.py`) reads automatic-bolus users about 14% low against temp-basal users on
  simulated people of known sensitivity (TIDEPOOL-387, self-checked). Do not read it as a difference between people.
