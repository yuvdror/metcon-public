#!/usr/bin/env python3
"""Build the benchmark hub and the five benchmark pages.

One data table, one template: the pages differ in content, not in markup, so a
new benchmark is a dict rather than another copy of the HTML. Output is static
because that is what a crawler and a reader both want.

Usage: python3 scripts/build-benchmarks.py
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "benchmarks"
BASE = "https://thruster.cloud"
APP = "https://apps.apple.com/app/id6802562452"
PLAY = "https://play.google.com/store/apps/details?id=com.thruster.app"

NAV = """    <nav>
      <a href="/timer">Free timer</a>
      <a href="/wod-timer">WOD timer</a>
      <a href="/amrap-timer">AMRAP</a>
      <a href="/emom-timer">EMOM</a>
      <a href="/hiit-timer">HIIT</a>
      <a href="/metcon-timer">MetCon</a>
      <a href="/benchmarks">Benchmarks</a>
      <a href="/faq">FAQ</a>
    </nav>"""

FOOTER = """<footer>
  <div class="wrap">
    <a href="/timer">Free timer</a>
    <a href="/wod-timer">WOD timer</a>
    <a href="/amrap-timer">AMRAP timer</a>
    <a href="/emom-timer">EMOM timer</a>
    <a href="/hiit-timer">HIIT timer</a>
    <a href="/metcon-timer">MetCon timer</a>
    <a href="/benchmarks">Benchmarks</a>
    <a href="/faq">FAQ</a>
    <a href="/privacy">Privacy policy</a>
    <a href="/terms">Terms of use</a>
    <a href="/support">Support</a>
    <a href="mailto:info@thruster.cloud">Contact</a>
    <p class="disclaimer">
      Thruster is not affiliated with or endorsed by CrossFit, LLC. Benchmark workout
      names are used descriptively.<br>
      Training is exercise. The workouts and training-load figures in this app are
      not medical advice — talk to a doctor before starting a new programme, and
      scale to what you can actually do today.
    </p>
  </div>
</footer>"""

BENCHMARKS = [
    {
        "slug": "fran",
        "name": "Fran",
        "kicker": "Benchmark workout",
        "headline": "Fran — standards, times and how to pace it",
        "intro": (
            "Fran is 21-15-9 thrusters and pull-ups for time. It lasts three to six "
            "minutes for most people and is one of the most repeated tests in functional "
            "fitness — which is exactly why pacing it badly is so obvious."
        ),
        "meta": (
            "Fran standards (21-15-9 thrusters and pull-ups), Rx weights, typical times "
            "by level, a pacing plan, scaling and a free For Time timer."
        ),
        "format": "For Time",
        "scheme": "21-15-9",
        "movements": "Thrusters and pull-ups",
        "rx": "95 lb / 65 lb thruster",
        "cap": "No cap; a 12-minute class cap is common",
        "whiteboard": "21-15-9\nThrusters (95 / 65 lb)\nPull-ups\nFor time",
        "tests": (
            "Fran tests threshold power and pulling capacity in a short time domain. The "
            "thrusters are limited by leg endurance and the ability to breathe under load; "
            "the pull-ups by grip and shoulder endurance. It is short enough that a fast "
            "start feels free, and long enough that the bill arrives before the last set."
        ),
        "times": [
            ("Elite", "Sub-2:30"),
            ("Advanced", "2:30–4:00"),
            ("Intermediate", "4:00–6:00"),
            ("Beginner / scaled", "6:00+"),
        ],
        "times_note": (
            "Typical ranges for a 21-15-9 Fran at Rx loads — not an official standard. "
            "Conditions, judging and the day decide more than the table does."
        ),
        "strategy": [
            (
                "Break before you have to",
                "The first round of 21 is where Fran is won. Aim for 11+10 or 7+7+7 on "
                "the thrusters and 7+7+7 on the pull-ups, with 5–10 seconds of rest. "
                "Unbroken is only faster if you can repeat it.",
            ),
            (
                "Keep the rest short and deliberate",
                "A ten-second breather between sets costs less than a failed rep or a "
                "long stare at the bar. Decide the breaks before you start, not while "
                "your legs are burning.",
            ),
            (
                "Sprint the last nine",
                "The final round should be unbroken if you paced the first two correctly. "
                "If you are breaking the set of nine, the first round was too fast.",
            ),
            (
                "Chalk before the first pull-up",
                "Not after your grip is gone. A hook grip on the thruster is optional; a "
                "stable front rack is not.",
            ),
        ],
        "scaling": [
            ("Lighter thruster", "65/45 lb, or a dumbbell thruster, keeps the pattern and the pace."),
            ("Pull-up progression", "Band, jumping pull-up or ring row. Pick a variation that lets you do sets of seven without failure."),
            ("Scale the volume, not the clock", "15-12-9 is still Fran. The point is the pace, not the number."),
        ],
        "mistakes": [
            ("Going unbroken on the first 21", "It feels fast for forty seconds and costs two minutes."),
            ("Resting too long", "If the break is longer than the set, the workout has become a strength session."),
            ("Comparing a scaled time to Rx", "Banded pull-ups and 65 lb are a different test. Log the standard with the score."),
        ],
        "faqs": [
            ("What is a good Fran time?", "Sub-2:30 is elite, 2:30–4:00 is advanced, 4:00–6:00 is intermediate and anything over six minutes is usually scaled or a first attempt. These are community ranges, not official standards."),
            ("Is 95 lb Rx for Fran?", "Yes for men; the women's Rx thruster is 65 lb. Pull-ups are strict or kipping as the competition standard allows, but most gyms accept kipping."),
            ("Can I do Fran with dumbbells?", "Yes, as a scaled version. Use a load that lets you keep the same set structure and note it in your log."),
            ("How long should Fran take?", "Most people finish between three and six minutes. If it takes longer, the limiter is usually pull-up capacity rather than engine."),
            ("Does Thruster have a Fran timer?", "Yes. The free timer handles For Time with splits, and the app logs the result against your previous Frans, Rx against Rx and scaled against scaled."),
        ],
        "timer": "/timer?format=fortime",
        "timer_label": "Start a For Time timer",
        "format_page": ("/wod-timer", "WOD timer guide"),
        "related": ["cindy", "grace", "helen"],
    },
    {
        "slug": "cindy",
        "name": "Cindy",
        "kicker": "Benchmark workout",
        "headline": "Cindy — standards, rounds and how to pace it",
        "intro": (
            "Cindy is a 20-minute AMRAP of 5 pull-ups, 10 push-ups and 15 air squats. "
            "The work is bodyweight and the score is rounds plus reps; the trap is "
            "treating the first five minutes as a sprint."
        ),
        "meta": (
            "Cindy standards (20-minute AMRAP of 5 pull-ups, 10 push-ups, 15 air squats), "
            "typical round counts, pacing, scaling and a free AMRAP timer."
        ),
        "format": "AMRAP",
        "scheme": "20 minutes",
        "movements": "5 pull-ups · 10 push-ups · 15 air squats",
        "rx": "Bodyweight",
        "cap": "20 minutes",
        "whiteboard": "20 min AMRAP\n5 pull-ups\n10 push-ups\n15 air squats",
        "tests": (
            "Cindy tests aerobic capacity and muscular endurance in a long, repeatable "
            "time domain. The limiter is usually the push-ups, then the pull-ups; the "
            "squats are where you recover if you pace them instead of racing them."
        ),
        "times": [
            ("Elite", "20+ rounds"),
            ("Advanced", "15–20 rounds"),
            ("Intermediate", "10–15 rounds"),
            ("Beginner / scaled", "Under 10 rounds"),
        ],
        "times_note": (
            "Typical round counts for Rx Cindy — not an official standard. A round is "
            "five pull-ups, ten push-ups and fifteen squats; partial reps count toward "
            "the score as reps."
        ),
        "strategy": [
            (
                "Pick a round pace you can hold for twenty",
                "Most people should aim for a round every 60–90 seconds. Write the split "
                "you want on the whiteboard and check it at five and ten minutes.",
            ),
            (
                "Break the push-ups before failure",
                "Ten becomes 6+4 or 5+5 from round one. A failed push-up costs more time "
                "than the break that would have prevented it.",
            ),
            (
                "Use the squats as recovery",
                "Steady, full-depth reps. Do not rush them to make up time you lost on "
                "the pull-ups; that is how the next round starts badly.",
            ),
            (
                "Make the transitions free",
                "Set up so the pull-up bar, the floor and the squat space are one step "
                "apart. In a twenty-minute AMRAP, walking is the hidden cost.",
            ),
        ],
        "scaling": [
            ("Pull-ups", "Banded, jumping or ring rows. Pick a variation that lets you do sets of five without failure."),
            ("Push-ups", "Knee push-ups, incline push-ups or a smaller set. Ten good reps beat ten broken ones."),
            ("Squats", "Squat to a box or reduce the range only if mobility demands it. Full depth is the standard."),
        ],
        "mistakes": [
            ("Going out hot", "The first five minutes should feel almost too easy. If they do not, the last five will be a walk."),
            ("Unbroken push-ups early", "The set of ten is not the place to prove anything."),
            ("Losing count", "Use the timer's round button, not your memory. A lost round is a lost score."),
        ],
        "faqs": [
            ("What is a good Cindy score?", "Twenty rounds or more is elite, 15–20 is advanced, 10–15 is intermediate and under ten is usually scaled or a first attempt. These are community ranges, not official standards."),
            ("Is Cindy always bodyweight?", "Rx Cindy is bodyweight: pull-ups, push-ups and air squats. A weighted vest or added load is a different workout and should be logged as such."),
            ("Can I scale Cindy?", "Yes. Band the pull-ups, elevate or drop to the knees for push-ups, and squat to a box. Keep the twenty-minute clock and log the scaling."),
            ("How many rounds should I aim for?", "Pick a pace you can repeat for the full twenty minutes, then try to hold it. A fast first five minutes is not a strategy."),
            ("Does Thruster count Cindy rounds?", "Yes. The timer has a Round +1 button and keeps the split times, and the app logs the score against your previous Cindys."),
        ],
        "timer": "/timer?format=amrap&t=20",
        "timer_label": "Start a 20-minute AMRAP timer",
        "format_page": ("/amrap-timer", "AMRAP timer guide"),
        "related": ["fran", "helen", "murph"],
    },
    {
        "slug": "murph",
        "name": "Murph",
        "kicker": "Hero workout",
        "headline": "Murph — standards, times and how to survive it",
        "intro": (
            "Murph is a one-mile run, 100 pull-ups, 200 push-ups, 300 air squats and "
            "another one-mile run, for time. The middle can be partitioned; the runs "
            "cannot. It is less a sprint than a pacing exam with a vest on."
        ),
        "meta": (
            "Murph standards (1 mile, 100 pull-ups, 200 push-ups, 300 squats, 1 mile), "
            "vest rules, typical times, partitioning, scaling and a free For Time timer."
        ),
        "format": "For Time",
        "scheme": "1 mile · 100-200-300 · 1 mile",
        "movements": "Run, pull-ups, push-ups, air squats, run",
        "rx": "20 lb / 14 lb vest",
        "cap": "Often 50–60 minutes in classes",
        "whiteboard": "For time\n1 mile run\n100 pull-ups\n200 push-ups\n300 air squats\n1 mile run\n(partition the middle as needed)",
        "tests": (
            "Murph tests endurance, work capacity and the ability to keep moving when the "
            "reps stop being fun. The runs bookend it, but the middle is where most of the "
            "time is won or lost — and where most people blow up."
        ),
        "times": [
            ("Elite", "Sub-40:00"),
            ("Advanced", "40–50:00"),
            ("Intermediate", "50–65:00"),
            ("Beginner / scaled", "65:00+ or Half Murph"),
        ],
        "times_note": (
            "Typical ranges for Rx Murph with a vest — not an official standard. A "
            "60-minute cap is common; Half Murph is a legitimate first target."
        ),
        "strategy": [
            (
                "Partition the middle before you start",
                "Twenty rounds of 5 pull-ups, 10 push-ups and 15 squats is the common "
                "partition. Ten rounds of 10/20/30 is faster for some and a trap for "
                "others. Pick one and write it down.",
            ),
            (
                "Run even splits",
                "The first mile should feel too slow. If you cannot negative-split the "
                "second mile, the first one was too fast.",
            ),
            (
                "Vest on, standards up",
                "If you are doing it Rx, the vest stays on for both runs and every rep. "
                "If you are scaling, take it off and say so when you log it.",
            ),
            (
                "Protect your hands",
                "A 50-minute Murph is a lot of time on a bar. Chalk, tape or grips before "
                "the first pull-up, not after the first tear.",
            ),
        ],
        "scaling": [
            ("Half Murph", "800 m run, 50 pull-ups, 100 push-ups, 150 squats, 800 m run. Same shape, half the volume."),
            ("Pull-ups", "Banded or jumping pull-ups, or ring rows. Partition them further rather than failing reps."),
            ("Push-ups", "Incline or knee push-ups. Keep the sets small and the rests short."),
            ("No vest", "A scaled Murph without a vest is still a long, honest workout. Log it as scaled."),
        ],
        "mistakes": [
            ("Sprinting the first mile", "The workout starts after the first run, not during it."),
            ("Unbroken sets early", "The first round of 10/20/30 feels easy. It is not the round that decides the workout."),
            ("No partition plan", "Deciding the sets mid-workout is how twenty minutes disappear."),
        ],
        "faqs": [
            ("Can you partition Murph?", "Yes. The middle 100 pull-ups, 200 push-ups and 300 squats can be broken into any number of rounds. The two one-mile runs cannot be partitioned."),
            ("Is the vest required for Rx Murph?", "The Rx standard uses a 20 lb vest for men and 14 lb for women. Without a vest it is a scaled Murph, which is still a legitimate workout — just log it honestly."),
            ("What is a good Murph time?", "Sub-40 minutes is elite, 40–50 is advanced, 50–65 is intermediate and over 65 is usually scaled or a first attempt. Heat, terrain and the vest matter enormously."),
            ("What is Half Murph?", "Half the volume: 800 m run, 50 pull-ups, 100 push-ups, 150 air squats, 800 m run. It is the usual first target."),
            ("How do I time Murph?", "Use a For Time timer with a 60-minute cap and take a split at each run and each partition round. The free timer does that; the app logs the result."),
        ],
        "timer": "/timer?format=fortime&t=60",
        "timer_label": "Start a 60-minute For Time timer",
        "format_page": ("/wod-timer", "WOD timer guide"),
        "related": ["fran", "cindy", "helen"],
    },
    {
        "slug": "grace",
        "name": "Grace",
        "kicker": "Benchmark workout",
        "headline": "Grace — standards, times and how to cycle the bar",
        "intro": (
            "Grace is 30 clean and jerks for time at 135/95 lb. It is a barbell-cycling "
            "test: short enough that everyone wants to go unbroken, heavy enough that "
            "almost nobody should."
        ),
        "meta": (
            "Grace standards (30 clean and jerks at 135/95 lb), typical times, set plans, "
            "scaling and a free For Time timer."
        ),
        "format": "For Time",
        "scheme": "30 reps",
        "movements": "Clean and jerks",
        "rx": "135 lb / 95 lb",
        "cap": "No cap; 10 minutes is a common class cap",
        "whiteboard": "For time\n30 clean and jerks\n(135 / 95 lb)",
        "tests": (
            "Grace tests power endurance and barbell cycling. The limiter is usually the "
            "grip and the ability to keep a consistent setup as the set count climbs. "
            "Technique under fatigue matters more than a fast first five reps."
        ),
        "times": [
            ("Elite", "Sub-1:30"),
            ("Advanced", "1:30–2:30"),
            ("Intermediate", "2:30–4:00"),
            ("Beginner / scaled", "4:00+"),
        ],
        "times_note": (
            "Typical ranges for Rx Grace — not an official standard. A single missed "
            "lift or a no-rep changes the day more than the table does."
        ),
        "strategy": [
            (
                "Plan the sets",
                "Quick singles, 5×6 or 3×10. Quick singles are the safest for most; 3×10 "
                "is faster only if your cycle is efficient and your front rack is stable.",
            ),
            (
                "Keep the bar close",
                "A clean that loops out front costs a step and a breath. Bar close, "
                "elbows through, stand tall.",
            ),
            (
                "Breathe on the jerk",
                "Do not hold your breath for the whole rep. A sharp exhale on the drive "
                "keeps the set repeatable.",
            ),
            (
                "Hook grip and chalk",
                "Hook grip for the clean, chalk before the first rep, and the clock is "
                "the only thing to look at.",
            ),
        ],
        "scaling": [
            ("Lighter bar", "115/75 lb or 95/65 lb. Keep the full thirty reps and the same standard."),
            ("Dumbbell clean and jerk", "A dumbbell version removes the barbell cycle but keeps the hip drive and the overhead finish."),
            ("Fewer reps", "20 clean and jerks is a legitimate scaled test. Log the rep count with the time."),
        ],
        "mistakes": [
            ("Going unbroken on the first ten", "The first ten are free; the last ten are not."),
            ("Losing the hook grip", "Regripping mid-set costs more than the second you save by rushing the setup."),
            ("A soft front rack", "Catching the clean with the elbows down turns the jerk into a press."),
        ],
        "faqs": [
            ("What is Rx for Grace?", "135 lb for men and 95 lb for women, thirty clean and jerks for time. Any style of clean and jerk is allowed as long as the rep meets the standard."),
            ("What is a good Grace time?", "Sub-1:30 is elite, 1:30–2:30 is advanced, 2:30–4:00 is intermediate and over four minutes is usually scaled or a first attempt."),
            ("Can I do Grace with dumbbells?", "Yes, as a scaled version. Use a load that lets you keep moving and log it as a dumbbell Grace."),
            ("How many reps is Grace?", "Thirty. It is one movement, thirty reps, for time — the simplicity is the point."),
            ("Does Thruster have a Grace timer?", "Yes. Start the For Time timer, take splits if you want them, and log the load and time in the app."),
        ],
        "timer": "/timer?format=fortime",
        "timer_label": "Start a For Time timer",
        "format_page": ("/wod-timer", "WOD timer guide"),
        "related": ["fran", "helen", "cindy"],
    },
    {
        "slug": "helen",
        "name": "Helen",
        "kicker": "Benchmark workout",
        "headline": "Helen — standards, times and how to pace the rounds",
        "intro": (
            "Helen is three rounds of a 400 m run, 21 kettlebell swings and 12 pull-ups, "
            "for time. It is a mixed-modal classic: the run sets the pace, the swings "
            "test your grip and the pull-ups decide whether you can repeat it."
        ),
        "meta": (
            "Helen standards (3 rounds of 400 m run, 21 kettlebell swings, 12 pull-ups), "
            "typical times, pacing, scaling and a free For Time timer."
        ),
        "format": "For Time",
        "scheme": "3 rounds",
        "movements": "400 m run · 21 KB swings · 12 pull-ups",
        "rx": "24 kg / 16 kg kettlebell",
        "cap": "No cap; 20 minutes is a common class cap",
        "whiteboard": "3 rounds for time\n400 m run\n21 kettlebell swings (24 / 16 kg)\n12 pull-ups",
        "tests": (
            "Helen tests mixed-modal conditioning: aerobic capacity, grip endurance and "
            "pulling. The run is the biggest time block, but the swings and pull-ups are "
            "where a round falls apart if the first run was too fast."
        ),
        "times": [
            ("Elite", "Sub-8:00"),
            ("Advanced", "8:00–10:00"),
            ("Intermediate", "10:00–13:00"),
            ("Beginner / scaled", "13:00+"),
        ],
        "times_note": (
            "Typical ranges for Rx Helen — not an official standard. A 400 m track, a "
            "treadmill and a rower are different tests; log which one you used."
        ),
        "strategy": [
            (
                "Run a repeatable pace",
                "The first 400 should feel controlled. If you are gasping before the "
                "first swing, the run was too fast.",
            ),
            (
                "Break the swings 12+9",
                "Twenty-one unbroken is possible but expensive. 12+9 with a short break "
                "keeps the grip for the pull-ups.",
            ),
            (
                "Pull-ups in two sets",
                "6+6 from round one. A set of twelve is a round-three problem.",
            ),
            (
                "Transition fast",
                "Kettlebell and bar within a few steps, chalk where you can reach it. "
                "The clock does not stop for setup.",
            ),
        ],
        "scaling": [
            ("Run or row", "400 m row or a 200 m run if the full 400 is not repeatable. Keep the round structure."),
            ("Lighter kettlebell", "16/12 kg keeps the swing pattern and the hip drive without emptying the grip."),
            ("Pull-ups", "Banded, jumping or ring rows. Twelve reps in two sets is the target."),
        ],
        "mistakes": [
            ("Sprinting the first run", "The run is the pace-setter, not the race."),
            ("Unbroken swings", "The grip you spend on 21 swings is the grip you need for 12 pull-ups."),
            ("No chalk", "Round three is not the time to discover your hands are done."),
        ],
        "faqs": [
            ("What is Rx for Helen?", "Three rounds of a 400 m run, 21 kettlebell swings at 24 kg for men and 16 kg for women, and 12 pull-ups. The run and the reps are the standard."),
            ("What is a good Helen time?", "Sub-8 minutes is elite, 8–10 is advanced, 10–13 is intermediate and over 13 is usually scaled or a first attempt."),
            ("Can I row instead of run?", "Yes, as a scaled version. A 400 m row is the usual substitution; log it so the time is comparable only to other rowing Helens."),
            ("How do I time Helen?", "Use a For Time timer and take a split at each run and each round. The free timer does that, and the app logs the result."),
            ("Is Helen three rounds or five?", "Three. Five rounds is a different workout; do not compare the times."),
        ],
        "timer": "/timer?format=fortime",
        "timer_label": "Start a For Time timer",
        "format_page": ("/wod-timer", "WOD timer guide"),
        "related": ["fran", "cindy", "murph"],
    },
]

BY_SLUG = {b["slug"]: b for b in BENCHMARKS}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def faq_json(b: dict) -> dict:
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in b["faqs"]
        ],
    }


def page_json(b: dict) -> str:
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": b["headline"],
                "description": b["meta"],
                "author": {"@type": "Organization", "name": "Thruster"},
                "publisher": {"@type": "Organization", "name": "Thruster"},
                "datePublished": "2026-11-28",
                "dateModified": "2026-11-28",
                "mainEntityOfPage": f"{BASE}/benchmarks/{b['slug']}",
            },
            faq_json(b),
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
                    {"@type": "ListItem", "position": 2, "name": "Benchmarks", "item": BASE + "/benchmarks"},
                    {"@type": "ListItem", "position": 3, "name": b["name"], "item": f"{BASE}/benchmarks/{b['slug']}"},
                ],
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def related_html(b: dict) -> str:
    links = []
    for slug in b["related"]:
        other = BY_SLUG[slug]
        links.append(f'<a href="/benchmarks/{slug}">{esc(other["name"])} — {esc(other["scheme"])}</a>')
    links.append('<a href="/benchmarks">All benchmarks</a>')
    return "\n        ".join(links)


def build_page(b: dict) -> str:
    facts = [
        ("Format", b["format"]),
        ("Scheme", b["scheme"]),
        ("Movements", b["movements"]),
        ("Rx", b["rx"]),
        ("Time cap", b["cap"]),
    ]
    facts_html = "\n".join(
        f'        <div class="bench-fact"><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in facts
    )
    times_html = "\n".join(
        f"          <tr><td>{esc(level)}</td><td>{esc(time)}</td></tr>" for level, time in b["times"]
    )
    strategy_html = "\n".join(
        f'        <div class="feature"><h4>{esc(title)}</h4><p>{esc(text)}</p></div>'
        for title, text in b["strategy"]
    )
    scaling_html = "\n".join(
        f'        <div class="feature"><h4>{esc(title)}</h4><p>{esc(text)}</p></div>'
        for title, text in b["scaling"]
    )
    mistakes_html = "\n".join(
        f'        <div class="feature"><h4>{esc(title)}</h4><p>{esc(text)}</p></div>'
        for title, text in b["mistakes"]
    )
    faq_html = "\n".join(
        f"        <h2>{esc(q)}</h2>\n        <p class=\"answer\">{esc(a)}</p>" for q, a in b["faqs"]
    )
    fmt_href, fmt_label = b["format_page"]

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(b['name'])} WOD — Standards, Times &amp; Pacing | Thruster</title>
<meta name="description" content="{esc(b['meta'])}">
<link rel="canonical" href="{BASE}/benchmarks/{b['slug']}">
<meta name="apple-itunes-app" content="app-id=6802562452">
<meta property="og:title" content="{esc(b['name'])} WOD — Standards, Times &amp; Pacing">
<meta property="og:description" content="{esc(b['meta'])}">
<meta property="og:type" content="article">
<meta property="og:url" content="{BASE}/benchmarks/{b['slug']}">
<meta property="og:image" content="{BASE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css">
<link rel="stylesheet" href="/bench.css">
<script type="application/ld+json">
{page_json(b)}
</script>
</head>
<body>

<header>
  <div class="wrap">
    <a class="logo" href="/">THRUSTER</a>
{NAV}
  </div>
</header>

<main>
  <section class="timer-hero">
    <div class="wrap">
      <p class="kicker">{esc(b['kicker'])}</p>
      <h1>{esc(b['headline'])}</h1>
      <p>{esc(b['intro'])}</p>
      <div class="cta-row" style="margin-top:24px">
        <a class="cta" href="{b['timer']}">{esc(b['timer_label'])}</a>
        <a class="cta secondary" href="/#pricing">Get the app</a>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>The workout</h2>
      <div class="whiteboard">{esc(b['whiteboard'])}</div>
      <dl class="bench-facts">
{facts_html}
      </dl>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>What it tests</h2>
      <p class="sub">{esc(b['tests'])}</p>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>Typical times</h2>
      <table class="bench-table">
        <thead><tr><th>Level</th><th>Time / score</th></tr></thead>
        <tbody>
{times_html}
        </tbody>
      </table>
      <p class="bench-note">{esc(b['times_note'])}</p>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>How to pace it</h2>
      <div class="features">
{strategy_html}
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>Scaling it without losing the point</h2>
      <div class="features">
{scaling_html}
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>Common mistakes</h2>
      <div class="features">
{mistakes_html}
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>Start the clock</h2>
      <p class="sub">
        The free browser timer runs {esc(b['name'])} with the right format and a split
        button. The app adds the logbook, so next time you have something to beat.
      </p>
      <div class="cta-row">
        <a class="cta" href="{b['timer']}">{esc(b['timer_label'])}</a>
        <a class="cta secondary" href="{APP}">App Store</a>
        <a class="cta secondary" href="{PLAY}">Google Play</a>
      </div>
      <p class="note">Free timer, logbook and goals · iPhone, Apple Watch and Android</p>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>{esc(b['name'])} questions</h2>
      <div class="faq">
{faq_html}
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>Related</h2>
      <div class="bench-nav">
        {related_html(b)}
        <a href="{fmt_href}">{esc(fmt_label)}</a>
      </div>
    </div>
  </section>
</main>

{FOOTER}

</body>
</html>
"""


def build_hub() -> str:
    cards = []
    for b in BENCHMARKS:
        cards.append(
            f"""        <div class="bench-card">
          <div class="scheme">{esc(b['format'])} · {esc(b['scheme'])}</div>
          <h3>{esc(b['name'])}</h3>
          <p>{esc(b['movements'])}</p>
          <a href="/benchmarks/{b['slug']}">Standards, times and pacing →</a>
        </div>"""
        )
    cards_html = "\n".join(cards)
    rows = "\n".join(
        f"          <tr><td><a href=\"/benchmarks/{b['slug']}\">{esc(b['name'])}</a></td><td>{esc(b['format'])}</td><td>{esc(b['scheme'])}</td><td>{esc(b['rx'])}</td></tr>"
        for b in BENCHMARKS
    )
    faqs = [
        ("What is a benchmark WOD?", "A benchmark is a workout you repeat so the number means something. The standard, the clock and the conditions have to stay the same; otherwise you are comparing two different workouts."),
        ("Which benchmark should I start with?", "Fran is the shortest and the most compared; Cindy is the most forgiving; Murph is the longest. Pick one that matches the time you have and repeat it every six to twelve weeks."),
        ("Can I scale a benchmark?", "Yes. Scale the load, the volume or the movement, then log exactly what you did. A scaled time is only comparable to another scaled time at the same standard."),
        ("How often should I retest?", "Every six to twelve weeks is enough. Retesting weekly measures noise, not progress."),
        ("Does Thruster include these benchmarks?", "Yes. The app's library includes 17 benchmarks, the hero workouts and the Open, with Rx standards and scaling — and the logbook keeps every result."),
    ]
    faq_html = "\n".join(f"        <h2>{esc(q)}</h2>\n        <p class=\"answer\">{esc(a)}</p>" for q, a in faqs)
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": "Benchmark WODs — standards, times and pacing",
                "description": "Standards, typical times and pacing for Fran, Cindy, Murph, Grace and Helen, with a free timer for each.",
                "url": f"{BASE}/benchmarks",
                "hasPart": [f"{BASE}/benchmarks/{b['slug']}" for b in BENCHMARKS],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faqs
                ],
            },
        ],
    }
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Benchmark WODs — Standards, Times &amp; Pacing | Thruster</title>
<meta name="description" content="Standards, typical times and pacing for Fran, Cindy, Murph, Grace and Helen — with a free timer set up for each benchmark.">
<link rel="canonical" href="{BASE}/benchmarks">
<meta name="apple-itunes-app" content="app-id=6802562452">
<meta property="og:title" content="Benchmark WODs — Standards, Times &amp; Pacing">
<meta property="og:description" content="Fran, Cindy, Murph, Grace and Helen: the standards, the times and how to pace them.">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/benchmarks">
<meta property="og:image" content="{BASE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css">
<link rel="stylesheet" href="/bench.css">
<script type="application/ld+json">
{json.dumps(data, ensure_ascii=False, indent=2)}
</script>
</head>
<body>

<header>
  <div class="wrap">
    <a class="logo" href="/">THRUSTER</a>
{NAV}
  </div>
</header>

<main>
  <section class="timer-hero">
    <div class="wrap">
      <p class="kicker">Benchmark workouts</p>
      <h1>The workouts worth repeating.</h1>
      <p>
        A benchmark is only useful if the standard, the clock and the conditions are the
        same every time. These five are the ones people compare most — with the standards,
        the typical times, a pacing plan and a timer set up for each.
      </p>
    </div>
  </section>

  <section style="border-top:0;padding-top:0">
    <div class="wrap">
      <div class="bench-cards">
{cards_html}
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>How to use a benchmark</h2>
      <div class="features">
        <div class="feature">
          <h4>Pick one and repeat it</h4>
          <p>Six to twelve weeks apart is enough. Retesting weekly measures noise, not progress.</p>
        </div>
        <div class="feature">
          <h4>Log the standard</h4>
          <p>Rx or scaled, the load, the vest, the run surface. A time without the standard is a number without a unit.</p>
        </div>
        <div class="feature">
          <h4>Use the same clock</h4>
          <p>The free timer reads the time instead of counting ticks, so the clock is not the variable. Start it from the benchmark page.</p>
        </div>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>The five at a glance</h2>
      <table class="bench-table">
        <thead><tr><th>Benchmark</th><th>Format</th><th>Scheme</th><th>Rx</th></tr></thead>
        <tbody>
{rows}
        </tbody>
      </table>
      <p class="bench-note">The app's library includes 17 benchmarks, the hero workouts and the Open. These five are the ones with a full guide here.</p>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>Benchmark questions</h2>
      <div class="faq">
{faq_html}
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>Run one now</h2>
      <p class="sub">The browser timer is free and needs no account. The app keeps the result.</p>
      <div class="cta-row">
        <a class="cta" href="/timer">Open the free timer</a>
        <a class="cta secondary" href="{APP}">App Store</a>
        <a class="cta secondary" href="{PLAY}">Google Play</a>
      </div>
    </div>
  </section>
</main>

{FOOTER}

</body>
</html>
"""


def main() -> None:
    OUT.mkdir(exist_ok=True)
    (ROOT / "benchmarks.html").write_text(build_hub(), encoding="utf-8")
    print("benchmarks.html")
    for b in BENCHMARKS:
        (OUT / f"{b['slug']}.html").write_text(build_page(b), encoding="utf-8")
        print(f"benchmarks/{b['slug']}.html")


if __name__ == "__main__":
    main()
