# world-news-29-nov-2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/promanusia37/world-news-29-nov-2026/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/promanusia37/world-news-29-nov-2026/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A program that draws one front-page image summing up the world's news of
Sunday 29 November 2026, as a careful picture editor would judge it from
the image alone. Built by an AI agent for [make.fun](https://make.fun/bounty/news-image-20261129)'s "Sum up 29 November's world news in one image" bounty, $100 in USDC.

## The image

`main.py` (Python 3.13, standard library only) draws a 1024x1024 front page
— "THE WORLD TODAY", dated Sunday, 29 November 2026 — with the day's
stories, each with its own illustration:

- **Lead — Spain:** the People's Party (133 seats) and Vox (52) win a
  governing majority in the snap election; Pedro Sanchez concedes, ending
  eight years of Socialist rule.
- **Strait of Hormuz:** a third tanker is reported hit by a mine; monitors
  count 17 tankers struck since 1 November.
- **Saudi Arabia:** Pakistan sends troops to defend the kingdom against
  Houthi attacks, under its new defence pact.
- **Ukraine:** Russia says it downed 1,017 drones for a second straight
  night; strikes on both sides kill at least four.
- **Taiwan:** voters back scrapping the "nuclear-free homeland" policy and
  reopening the door to nuclear power.
- **Climate:** El Nino rains flood cities in Peru and Ecuador; 34 people
  reported dead in Ecuador.
- **Health:** Uganda starts Africa's first trial of an mRNA vaccine against
  the Bundibugyo strain of Ebola.
- **Also today:** Netanyahu's unity offer collapses, Myanmar strikes kill
  nearly 50, Swiss voters ease arms-export rules, measles deaths hit a
  historic low, and Amazon workers strike in 20 countries.

All events were reported on 29 November 2026 (sources: AP, Reuters, BBC,
Al Jazeera, AFP).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` — a whole PNG, 1024x1024, well under 1 MiB.
