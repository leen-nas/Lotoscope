# LOTOSCOPE

A small web tool for the Lebanese Loto (six numbers from 42). You open it, hit
Generate, and get six numbers. Built for a research course at LAU.

It is based on an audit of the real Lebanese Loto history, 2,464 draws from 2002
to 2026.

**Authors:** Leen Nassar and Ali Daouk
**Supervisor:** Dr. Faisal Abu-Khzam

## The study

The core of the project is a fairness audit of those 2,464 draws, and it is what
the paper is built on. It looks at three things.

Occurrence: how often each single number is drawn. Tested the correct way for a
six-of-42 draw, the frequencies come out borderline (p = 0.048), a weak signal,
not proof the draw is unfair.

Co-occurrence of pairs: how often each of the 861 possible pairs is drawn
together. The hottest pair, 20 and 41 at 66 times, is not significant once all
861 pairs are accounted for (p = 0.39).

Co-occurrence of triples: how often each of the 11,480 possible triples comes up
together. The hottest triple is not significant either (p = 0.83).

On top of that, none of these patterns carry over from the first half of the
record to the second, and a machine-learning model does no better than chance at
calling a draw. The full method, the numbers, and the figures are in `research/`.

## Screenshots

![LOTOSCOPE home](screenshots/home.png)

![A few things worth knowing](screenshots/how-it-works.png)

## Two modes

- **Advised** spreads the six numbers across the whole range and skips adjacent
  numbers. It does not change your odds. The idea is only that most people crowd
  onto low, birthday-range numbers, so a spread set is less likely to be shared
  if it wins.
- **Quick pick** is a plain random six.

## Run it

Open `index.html` in a browser. No build step and no install. On a phone you can
add it to the home screen and it opens like an app.

## Files

- `index.html`, `styles.css`, `app.js` - the page, the styling, and the logic
- `data.js`, `data/` - the draw history as JS, plus a CSV and an Excel copy
- `manifest.webmanifest`, `sw.js`, `icon-*.png` - make it installable
- `research/` - the full study: the paper, the scripts, the data, and the figures

## Note

Past draws do not change the odds of the next draw. Every ticket is
1 in 5,245,786. This is an independent tool, not affiliated with any official
lottery. The audit behind it finds no number, pair, or pattern that gives a
player a detectable edge.
