# Planning

## What I'm building and why

Before a game, a coaching staff wants to know: if we run this play against this team, what happens? Ghost Coach lets a coach pick a play and an opponent, watch it run in 3D, see how that defence is likely to react, and find out which read gives the best shot. Then they can try the same play against every other team.

## Who it's for

- **Coaches:** need the answer fast. Which read, and why.
- **Video and analytics staff:** want to scrub through the play, switch camera angles, and see the numbers behind each option.

## What's in v1

- 3 set plays: high pick-and-roll, horns pick-and-pop, floppy pin-down
- 3 screen coverages (drop, switch, hedge), plus "what if they switch?"
- Expected points for every shot a play creates, with a "Why this read" breakdown
- The same play ranked against every opponent
- Real 2026-27 NBA data: rosters, shooting by zone, play types, defender distance, team defence
- 3D players sized by real height, with three camera views

**Not yet:** zone defence, a draw-your-own-play editor, live in-game data, video.

## How it went

| Milestone | Done |
| --- | --- |
| Simulation engine and tests | Nov 19 |
| 3D court, players, animation | Nov 19 |
| Controls, best read, opponent ranking | Nov 19 |
| Data script with offline tests | Nov 19 |
| Deployed to Vercel | Nov 23 |
| Jointed 3D athletes (run, slide, dribble, jump shot) | Nov 23 |
| Whiteboard redesign with play diagrams | Nov 23 |
| Play-type and defender-distance data | Dec 1 |
| First run on real 2026-27 data, three data bugs fixed | Dec 1 |
| AI-assisted development log | Dec 4 |

The real-data run was the step I underestimated. The script worked first time but three things were quietly wrong, and none of them showed up as an error (see [AI_DEV_LOG.md](AI_DEV_LOG.md)). Checking the output took longer than writing the code.

## What's next

| Idea | Rough size |
| --- | --- |
| Draw-your-own-play editor | 2–3 days |
| Zone defence | 2 days |
| Pick any lineup, not just the top five by minutes | 1 day |
| Refresh the data automatically each week | 1 day |
| React Native viewer for the bench | 2–3 days |

## Decisions I made

- **Screen coverage is a setting, not a guess.** Public stats can't tell you whether a team drops or switches, so the coach chooses it.
- **Small samples get pulled toward league average.** A player who went 3 for 4 from a spot isn't a 75% shooter.
- **Play-type numbers count half.** Zone shooting already captures part of the same skill, so counting them fully would double-count.
- **Defender distance is used on threes only.** On twos, the tightest contests are layups, which skews the numbers.
- **Every lineup needs a centre.** Every play has a screener, so if the top five has no big, the team's main centre takes the fifth spot.
- **Missing data has no effect.** If a stat is missing, that factor stays neutral instead of guessing.
- **Sample data ships with the repo**, so anyone can run it without internet.

## Risks

- **The NBA stats site is unofficial.** It can be slow, block requests, or rename things, as it did with the play-type spelling. The parsing is in one place and tested, and the app keeps working on the last saved data.
- **Early-season samples are small.** About 20 games in, some numbers are noisy. Pulling them toward league average helps, and they'll firm up as the season goes on.
- **The players move along designed paths**, not real tracking data. Full player tracking isn't public. The README says this plainly.
