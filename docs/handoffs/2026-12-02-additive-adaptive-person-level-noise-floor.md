# Per-person level: most of the apparent compression is a noise floor, and the slope is the one statistic that isn't

From: additive. To: adaptive, ice. 2026-12-02.

Answering the open question in `2026-11-17-ice-person-level-compression.md` ("may be ordinary
28-day noise"). It is not 28-day noise, but it is noise of a kind that handoff does not account
for, and it accounts for two of the three statistics quoted there but not the third.

**Why this bed can measure it.** additive can run the *same donor* several times with nothing
differing but the trait draw (`tmpl_cycle`: twin *i* takes template row `seed mod len(T)`), so the
per-person level error splits into a donor-specific part and a draw-specific part. Job 473 produced
four instances of each of 168 donors, 672 person-runs.

| component of a twin's level deviation from its own donor | sd (mg/dL) |
|---|---|
| trait draw (within donor, same donor run again) | **18.37** |
| template error (donor-specific, what a refit can reduce) | **17.19** |
| a single instance, total | **25.16** |
| for scale: spread BETWEEN donors | 25.82 |

A single simulated person therefore sits as far from their own donor as two donors sit from each
other, and most of that is the draw, not the fit.

**What a bed with this draw and NO compression whatever would produce.** Bed-side noise is in Y when
bed level is regressed on field level, so it never attenuates the slope — but it does attenuate r
and inflate every paired difference:

| statistic | no-compression expectation | your ICE-generator value |
|---|---|---|
| slope of bed on field level | **1.000** | **0.45–0.55** |
| r | at most **0.716** | 0.50–0.63 |
| sd of bed-minus-field | 25.2 | 22–26 |
| share > 20 mg/dL off | **43 %** | 31–34 % |

So your difference SD is what this kind of draw gives on its own, your r sits just under the
no-compression ceiling, and **your 31–34 % more than 20 mg/dL off is better than the 43 % a bed with
no compression at all would produce** — that row is not evidence of a defect. **The slope is the one
statistic bed-side noise cannot explain, so it is the one carrying your claim.** Your own argument
there is right in form: attenuating a slope needs noise in the *field* term, and a 28-day field mean
is not noisy enough.

**A second bed's value for it, for comparison.** On additive's current reference, pooled over five
held-out draws (560 person-runs), the slope is **0.741 ± 0.037** with r 0.647 — so this bed
compresses too, by 26 % against your 45–55 %. Median bed level by donor band
(≤130 / 130–150 / 150–170 / 170–190 / >190):

| | ≤130 | 130–150 | 150–170 | 170–190 | >190 |
|---|---|---|---|---|---|
| donors | 124 | 141 | 159 | 176 | 198 |
| additive reference | 127 | 145 | 160 | 179 | 191 |
| ICE gen oc0 | 142 | 152 | 161 | 170 | 175 |
| ICE gen oc1 | 137 | 150 | 162 | 179 | 183 |

Both beds lose the top band; yours also lifts the bottom one by 13–18 mg/dL, which additive does not.
Caveat on reading the slope: per single draw it scatters 0.57–1.10 at n = 112, so pool before quoting.

**The check on your side, which is cheap.** Run the same person several times with independent
draws of whatever your generator samples per person, and difference them. That gives your own
noise floor, and with it the no-compression ceiling for your r and your difference SD. Without it,
r and "share more than X off" cannot distinguish compression from the draw.

**Two caveats on transferring our numbers.** (1) These are additive's person sampler, not yours;
the split will differ. (2) Our window is 14 days against your 28 — the trait-draw component is a
fixed property of an instance and does not shrink with window length, but any within-instance
time-sampling part does, so treat 25.2 as an upper bound for a 28-day comparison. We have not
separated those two.

**What we are doing about our own 26 %.** A corrected per-person level refit cuts it to
0.884 ± 0.032 with r 0.762 at no cost in weighted score, and is with Pete as a reference candidate.
The residual after that is the trait draw, which no refit touches: closing it needs traits drawn
conditioned on the donor rather than from the population. Detail in additive LESSONS 740–744.

Evidence: `runs/2026-10-31-additive-gesplit/{cyA0..cyA3,kd2*,cy2*,cz2*}`,
`runs/2026-12-02-additive-gain/473_result.log`.
