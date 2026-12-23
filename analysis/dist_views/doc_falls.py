#!/usr/bin/env python3
"""How Glucose Falls — velocity reversals, fall speed, distance and frequency.

Every number is read from runs/.../falls/falls_claims.json (falls_claims.py);
figures v01-v06 from falls_views.py. Order: falls.py, falls_claims.py,
falls_views.py, web_figs.py, then this.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import page  # noqa: E402

TITLE = "How Glucose Falls"
FILENAME = "falls.html"
C = json.loads((page.OUT / "falls" / "falls_claims.json").read_text())


def esc(c):
    c = str(c)
    return c.replace("< ", "&lt; ").replace("> ", "&gt; ")


def row(cells, head=False):
    tag = "th" if head else "td"
    return "<tr>" + "".join(f"<{tag}>{esc(c)}</{tag}>" for c in cells) + "</tr>"


def rng(k, sc=1, f="{:.1f}"):
    v = C[k]
    return f"{f.format(v['med']*sc)} ({f.format(v['p10']*sc)}–{f.format(v['p90']*sc)})"


def pc(x, d=0):
    return f"{x*100:.{d}f}%"


A = {(r["b"], r["s"]): r for r in C["ahead"]}
BL = ["70–100", "100–140", "140–180", "180–250", "> 250"]
SL = ["steady or rising", "0.5–1", "1–2", "2–3", "≥ 3"]
AHEAD54 = ("<div class='scroll'><table><thead>" + row(["Falling at, mg/dL per min"] + [f"Glucose {b}" for b in BL], True)
           + "</thead><tbody>" + "".join(row([s] + [f"{A[(b, s)]['low54']*100:.1f}%" for b in BL]) for s in SL)
           + "</tbody></table></div>")
AHEADD = ("<div class='scroll'><table><thead>" + row(["Falling at, mg/dL per min"] + [f"Glucose {b}" for b in BL], True)
          + "</thead><tbody>" + "".join(row([s] + [f"{A[(b, s)]['drop50']:.0f} · {A[(b, s)]['drop90']:.0f}" for b in BL]) for s in SL[1:])
          + "</tbody></table></div>")
START = ("<div class='scroll'><table><thead>" + row(["Glucose at the peak", "Falls", "Median drop", "1 in 10 drops more than",
         "Become fast", "Median low point", "End below 70", "End below 54"], True) + "</thead><tbody>"
         + "".join(row([k, f"{v['n']:,}", f"{v['drop50']:.0f}", f"{v['drop90']:.0f}", pc(v['fast']),
                        f"{v['end50']:.0f}", pc(v['low70']), pc(v['low54'], 1)]) for k, v in C["by_start"].items())
         + "</tbody></table></div>")
AFTER = ("<div class='scroll'><table><thead>" + row(["Glucose when the fall turns fast", "Falls", "Median further drop",
         "Middle 80%", "Median minutes to the low point", "End below 70", "End below 54"], True) + "</thead><tbody>"
         + "".join(row([k, f"{v['n']:,}", f"<strong>{v['rem50']:.0f}</strong>", f"{v['rem10']:.0f}–{v['rem90']:.0f}",
                        f"{v['min50']:.0f}", pc(v['low70']), pc(v['low54'])]) for k, v in C["after2"].items())
         + "</tbody></table></div>")
SENS = ("<div class='scroll'><table><thead>" + row(["Sensor", "People", "Fast falls a day", "Very fast falls a week",
        "Median turnaround, min", "1-in-1000 drop in 15 min"], True) + "</thead><tbody>"
        + "".join(row([k, v["n"], f"{v['fast_day']:.1f}", f"{v['vfast_week']:.1f}", f"{v['turn']:.0f}", f"{v['d15']:.0f}"])
                  for k, v in C["by_sensor"].items()) + "</tbody></table></div>")
AGE = ("<div class='scroll'><table><thead>" + row(["Age", "People", "Fast falls a day", "1-in-1000 drop in 15 min"], True)
       + "</thead><tbody>" + "".join(row([k, v["n"], f"{v['fast_day']:.1f}", f"{v['d15']:.0f}"])
                                     for k, v in C["age"]["bands"].items()) + "</tbody></table></div>")
IOB = ("<div class='scroll'><table><thead>" + row(["Glucose at the peak", "Slower falls", "Fast falls", "Higher before the fast ones in"], True)
       + "</thead><tbody>" + "".join(row([k, f"{v['slow']:.1f} h", f"{v['fast']:.1f} h", f"{v['higher']} of {v['n']} people"])
                                     for k, v in C["iob"].items()) + "</tbody></table></div>")
t1, t2, tt = C["turn1"], C["turn2"], C["turn_trough"]
cs = C["ctx_share_fast"]
G7, L3 = C["by_sensor"]["Dexcom G7"], C["by_sensor"]["Libre 3"]

BODY = f"""
<div class="wrap">
<h1>{TITLE}</h1>
<p class="lede">How quickly glucose turns from rising to falling, how fast and how far it then drops,
how often that happens, and what goes with it — in {C['n']} people using Loop, over
{C['person_days']:,.0f} days of sensor data.</p>

<div class="ledger">
<div class="cell"><div class="k">Fast falls</div><div class="v">{C['fast_day']['med']:.1f} a day</div>
<div class="n">for the median person; {C['fast_day']['p10']:.1f} to {C['fast_day']['p90']:.1f} across the middle 80% of people</div></div>
<div class="cell"><div class="k">Rise to fall</div><div class="v">{t1['p50']:.0f} min</div>
<div class="n">median time from rising at 1 mg/dL per minute to falling at 1; {pc(t1['le15'])} take 15 minutes or less</div></div>
<div class="cell"><div class="k">Biggest 15-minute drop</div><div class="v">{C['drop15_max']['med']:.0f} mg/dL</div>
<div class="n">the largest each person showed, at the median; {C['drop15_max']['p10']:.0f} to {C['drop15_max']['p90']:.0f} across people</div></div>
<div class="cell"><div class="k">Once a fall is fast</div><div class="v">{C['after2']['140–180']['rem50']:.0f} more</div>
<div class="n">mg/dL still to drop, at the median, when it turns fast between 140 and 180</div></div>
<div class="cell"><div class="k">Fast falls ending low</div><div class="v">{pc(C['fast_low70'])}</div>
<div class="n">end below 70; {pc(C['fast_low54'], 1)} end below 54</div></div>
<div class="cell"><div class="k">After carbs</div><div class="v">{C['carb_vs_neither']['ratio']:.0f}× as often</div>
<div class="n">fast falls per hour in the 4 hours after a carb entry, against time with no entry or manual bolus</div></div>
</div>

<section>
<p class="eyebrow">Terms</p>
<h2>What is being counted</h2>
<ul>
<li><strong>Rate</strong> is the change in glucose over 15 minutes, in mg/dL per minute. A single 5-minute
step is mostly the sensor; 15 minutes is the shortest window that describes glucose.</li>
<li><strong>A fall</strong> runs from a peak to the next low point, where the low point is confirmed once glucose
has come back up 20 mg/dL. Smaller wiggles are not falls. There are {C['n_legs']:,} of them here,
{C['legs_day']['med']:.0f} a day for the median person.</li>
<li><strong>A fast fall</strong> is one that drops 30 mg/dL or more inside some 15 minutes: 2 mg/dL per minute,
the two-arrow level on a sensor display. <strong>Very fast</strong> is 45 or more: 3 mg/dL per minute.</li>
<li><strong>Turnaround</strong> is the time from the last 15-minute window still rising at a given rate to the
first window falling at that rate.</li>
<li>Readings pinned at the sensor's limits (40 and 400) carry no rate and are left out, so the very
fastest falls from above 400 are not seen.</li>
</ul>
<div class="read"><p><strong>All of this is glucose under treatment.</strong> These people are dosing
insulin, eating and running Loop. A fall here is what the body, the person and the controller
produced together; none of the numbers is a limit of physiology.</p></div>
</section>

<section>
<p class="eyebrow">Speed</p>
<h2>How fast glucose falls</h2>
<p>The median person spends {rng('share_fall1', 100)}% of the time falling at 1 mg/dL per minute or
faster, {rng('share_fall2', 100)}% at 2 or faster, and {rng('share_fall3', 100, '{:.2f}')}% at 3 or
faster (middle 80% of people in brackets). Glucose rises faster than it falls: the matching shares for
rising are {C['share_rise1']['med']*100:.1f}%, {C['share_rise2']['med']*100:.1f}% and
{C['share_rise3']['med']*100:.1f}%, and {C['rise_gt_fall2']} of the {C['n']} people spend more time rising
at 2 than falling at 2.</p>
<p>At the extreme, a person's 1-in-1000 drop is {C['drop15_p999']['med']:.0f} mg/dL in 15 minutes,
{C['drop30_p999']['med']:.0f} in 30 and {C['drop60_p999']['med']:.0f} in an hour. The largest drop each person
showed in four months was {C['drop15_max']['med']:.0f} in 15 minutes at the median
({C['drop15_max']['min']:.0f} to {C['drop15_max']['max']:.0f} across everyone), and
{C['drop60_max']['med']:.0f} in an hour ({C['drop60_max']['min']:.0f} to {C['drop60_max']['max']:.0f}).</p>
<figure><img alt="Each person's largest drops over 15, 30 and 60 minutes, and the share of time spent rising or falling at 1, 2 and 3 mg/dL per minute" src="{{{{FIG:v02_fall_speed}}}}">
<figcaption><b>Left:</b> one dot per person; tick = median, bar = middle 80%. <b>Right:</b> share of time at
or beyond each rate, log scale.</figcaption></figure>
</section>

<section>
<p class="eyebrow">Reversal</p>
<h2>How fast a rise becomes a fall</h2>
<p>From rising at 1 mg/dL per minute to falling at 1 takes a median of <strong>{t1['p50']:.0f} minutes</strong>.
{pc(t1['le15'])} of turnarounds take 15 minutes or less, which is close to the fastest this
measurement can register, and {pc(t1['le30'])} take 30 or less. A full swing from rising at 2 to falling at 2
takes a median of {t2['p50']:.0f} minutes, and {pc(t2['le15'])} of those happen within 15.</p>
<p>The reverse turn, from falling to rising, is slightly slower: a median of {tt['p50']:.0f} minutes.</p>
<p>Abrupt flips are uncommon. Glucose goes from 15 minutes rising at 1 or more straight into 15 minutes
falling at 1 or more {C['flips1_day']['med']:.1f} times a day for the median person, and from rising at 2
straight into falling at 2 about once every {1/max(C['flips2_day']['med']*7, 1e-9):.0f} weeks.</p>
<p>Turnaround time is partly personal and partly the sensor. Each person's median runs from
{t1['person']['min']:.0f} to {t1['person']['max']:.0f} minutes; Dexcom G7 wearers sit at {G7['turn']:.0f} and
Libre 3 wearers at {L3['turn']:.0f}.</p>
<figure><img alt="Cumulative share of rise-to-fall turnarounds by minutes taken, and each person's median turnaround by sensor" src="{{{{FIG:v03_turnaround}}}}">
<figcaption><b>Left:</b> all peaks pooled. <b>Right:</b> one dot per person; values fall on a 5-minute grid.</figcaption></figure>
</section>

<section>
<p class="eyebrow">Frequency</p>
<h2>How often people meet a fast fall</h2>
<p>The median person has <strong>{C['fast_day']['med']:.1f} fast falls a day</strong> and
{C['vfast_day']['med']*7:.1f} very fast falls a week. The spread is wide:
{C['fast_day']['min']:.2f} to {C['fast_day']['max']:.1f} a day across everyone. {C['ge2_day']} people
average two or more a day; {C['lt1_week']} have fewer than one a week.</p>
<p>A person's rate is their own. Counted separately in the first and second half of each record, the two
halves correlate at {C['split_half']:.2f} ({C['split_half_by']['Dexcom G7']:.2f} among Dexcom G7 wearers alone,
{C['split_half_by']['Libre 3']:.2f} among Libre 3).</p>
<figure><img alt="Fast falls per day and very fast falls per week, per person, overall and by sensor" src="{{{{FIG:v01_fall_frequency}}}}">
<figcaption>One dot per person. Tick = median, bar = middle 80% of people.</figcaption></figure>
</section>

<section>
<p class="eyebrow">Distance</p>
<h2>How far a fall goes</h2>
<p>A fall of any speed drops a median of {C['all_drop']['p50']:.0f} mg/dL over {C['all_drop']['dur50']:.0f}
minutes. A fast fall drops {C['fast_drop']['p50']:.0f} mg/dL, and one in ten drops more than
{C['fast_drop']['p90']:.0f}. Falls mostly give back the rise before them: the drop is a median
{C['drop_vs_prev_rise']:.2f} times the size of the preceding rise.</p>
<p>How far depends first on where the fall starts:</p>
{START}
<p>Falls that start below 140 are the shallowest and the ones most likely to end low. Falls from above 250
are the deepest and fastest, and mostly end well above 70.</p>
<h3>Once a fall has turned fast</h3>
<p>At the moment a fall first reaches 2 mg/dL per minute, this is how much further it goes:</p>
{AFTER}
<figure><img alt="Further drop after a fall reaches 2 mg/dL per minute by glucose at that moment, and the chance of being below 70 within an hour by glucose and current rate of fall" src="{{{{FIG:v04_how_far}}}}">
<figcaption><b>Left:</b> dot = median, bar = middle 80% of falls. <b>Right:</b> every reading at or above 70
in the record, grouped by glucose and the rate over the previous 15 minutes.</figcaption></figure>
<h3>Speed adds to level</h3>
<p>The right-hand panel reads forward from any moment. At 100–140 mg/dL, the chance of being below 70
within the hour is {pc(A[('100–140','steady or rising')]['low70'])} when glucose is steady or rising,
{pc(A[('100–140','1–2')]['low70'])} when it is falling at 1–2 mg/dL per minute,
{pc(A[('100–140','2–3')]['low70'])} at 2–3 and {pc(A[('100–140','≥ 3')]['low70'])} at 3 or faster.
Above 180, even a very fast fall rarely reaches 70 within the hour
({pc(A[('180–250','≥ 3')]['low70'])} from 180–250).</p>
<p>The same table for reaching below 54 within the hour:</p>
{AHEAD54}
<p>And how much further glucose drops within the hour (median · 9 in 10 drop less than), in mg/dL:</p>
{AHEADD}
<p>People differ a great deal in how their fast falls end. The share ending below 70 is
{pc(C['person_low70']['med'])} for the median person and runs from {pc(C['person_low70']['min'])} to
{pc(C['person_low70']['max'])}. It follows how much time a person spends below 70 overall
(rank correlation {C['person_low70_vs_t70']:.2f}): people who run lower have less room under each fall.</p>
</section>

<section>
<p class="eyebrow">Circumstances</p>
<h2>When fast falls happen</h2>
<p>Of all fast falls, {pc(cs['carb entry <=4h'])} begin within 4 hours of a carb entry,
{pc(cs['manual bolus <=3h, no carbs'])} within 3 hours of a manual bolus with no carbs entered, and
{pc(cs['neither'])} with neither. Set against the time people spend in each situation:</p>
<ul>
<li>after a carb entry: {rng('rate_carb')} fast falls per day spent there;</li>
<li>after a manual bolus without carbs: {rng('rate_manual')};</li>
<li>neither: {rng('rate_neither')}.</li>
</ul>
<p>The rate after a carb entry is higher than the person's own rate with neither in
{C['carb_vs_neither']['higher']} of {C['carb_vs_neither']['n']} people, by a median factor of
{C['carb_vs_neither']['ratio']:.1f}. A fast fall is mostly the far side of a meal.</p>
<p>By the clock, fast falls are rarest in the small hours ({C['hour']['night']:.1f} a day at that hour's rate,
03:00–08:00) and most common from late afternoon to midnight ({C['hour']['evening']:.1f}).</p>
<figure><img alt="Fast falls per day of exposure after carb entries, after manual boluses, and otherwise; and by local hour" src="{{{{FIG:v05_context}}}}">
<figcaption><b>Left:</b> one dot per person. <b>Right:</b> median person, band = middle half of people. Local
time is inferred and can be off by up to two hours.</figcaption></figure>
<h3>What precedes a fast fall</h3>
<p><strong>A fast rise.</strong> Within every one of the {C['rise_then_fall']['n']} people, falls that follow a
faster rise are themselves faster (median rank correlation {C['rise_then_fall']['rho']:.2f}).</p>
<p><strong>More insulin on board.</strong> At the peak, net insulin on board is higher before falls that
turn fast than before slower falls from the same glucose range, in the same person. In hours of that
person's scheduled basal:</p>
{IOB}
</section>

<section>
<p class="eyebrow">People</p>
<h2>Who falls fast</h2>
<p><strong>The sensor.</strong> This is the largest single difference, and it is at least partly the
instrument. The Libre 3 stream is smoother than Dexcom's, so the same glucose shows fewer fast moves.</p>
{SENS}
<p>In this group, sensor also means pump and dosing method (Libre 3 wearers use twiist and temp basals;
Dexcom wearers mostly use Omnipod and automatic boluses), and Dexcom wearers are younger. The sensor's own
share of this difference cannot be separated here, so comparisons between people are best made within one sensor.</p>
<p><strong>Age.</strong> Younger people fall fast more often (rank correlation with age
{C['age']['rho']:.2f}; {C['age']['within']['Dexcom G7']:.2f} within Dexcom G7 and
{C['age']['within']['Libre 3']:.2f} within Libre 3, so it is not only the sensor).</p>
{AGE}
<p><strong>Glucose variability and level.</strong> Fast falls go with a higher coefficient of variation
({C['assoc']['bg_cv']:+.2f}), higher mean glucose ({C['assoc']['bg_mean']:+.2f}), lower time in range
({C['assoc']['tir']:+.2f}) and more time below 54 ({C['assoc']['t54']:+.2f}). The links to variability and
time in range hold within each sensor.</p>
<p><strong>Not associated:</strong> total daily insulin ({C['assoc']['tdd']:+.2f}), boluses per day
({C['assoc']['user_boluses_per_day']:+.2f}) and carb entries per day
({C['assoc']['carb_entries_per_day']:+.2f}).</p>
<figure><img alt="Fast falls per day against age and against glucose variability, and first half against second half of each record" src="{{{{FIG:v06_who}}}}">
<figcaption>One dot per person, colored by sensor. Ages are whole years.</figcaption></figure>
</section>

<section>
<p class="eyebrow">Limits</p>
<h2>How to read these numbers</h2>
<ul>
<li>These are associations in people who chose their own settings, sensors and meals. Nothing here shows
what would happen if one of them were changed.</li>
<li>Rates are 15-minute averages. Moves faster than that are not resolved, and a turnaround cannot read
shorter than 10–15 minutes.</li>
<li>About {pc(C['vshape_fast'])} of fast falls are short dips that recover almost fully within half an hour,
the shape of a sensor being pressed on or misreading. They are included.</li>
<li>A carb entry marks a meal the person announced. Fast falls counted as "neither" include those after
meals nobody entered.</li>
<li>{C['n']} people, all using Loop, {C['by_sensor']['Libre 3']['n']} of them on Libre 3. Ranges across
people from a group this size are narrower than the wider population's.</li>
</ul>
</section>
</div>
"""


def build():
    head = (f"<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{TITLE}</title>\n"
            "<meta name=\"claude:search\" content=\"A statistical study of how continuous glucose monitor "
            "readings fall in people using automated insulin delivery: how quickly a rise turns into a fall, "
            "how fast and how far glucose drops, how often fast falls happen, and what goes with them. "
            "Figures and tables on a long reading page. Also: glucose rate of change, velocity reversal, fast drops.\">\n")
    css = page.CSS.split("</style>")[0] + "</style>"
    html = head + css + "</head><body>" + BODY + "</body></html>"
    html = re.sub(r"\{\{FIG:([0-9a-z_]+)\}\}", lambda m: page.img(m.group(1)), html)
    dst = page.OUT / FILENAME
    dst.write_text(html)
    print(f"wrote {dst} ({dst.stat().st_size/1e6:.2f} MB)")
    return dst


if __name__ == "__main__":
    build()
