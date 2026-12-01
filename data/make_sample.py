"""Write a SAMPLE teams.json so the app runs without network access.

Every number here is synthetic: plausible league-shaped values with seeded
random variation. Players are position placeholders, not real people.
Run fetch_nba.py on a machine with internet access to replace this with
real rosters and stats.
"""
import json
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "web" / "src" / "data" / "teams.json"

LEAGUE = {"RA": 0.655, "PAINT": 0.435, "MID": 0.415, "CORNER3": 0.385, "ATB3": 0.355}

# Typical attempts per season by zone for each position, and baseline skill.
POSITIONS = {
    1: ("PG", {"RA": 140, "PAINT": 120, "MID": 160, "CORNER3": 30, "ATB3": 380}, (0.97, 1.08)),
    2: ("SG", {"RA": 110, "PAINT": 80, "MID": 110, "CORNER3": 90, "ATB3": 330}, (0.98, 1.07)),
    3: ("SF", {"RA": 150, "PAINT": 90, "MID": 90, "CORNER3": 110, "ATB3": 240}, (0.98, 1.02)),
    4: ("PF", {"RA": 210, "PAINT": 110, "MID": 70, "CORNER3": 60, "ATB3": 180}, (1.03, 0.97)),
    5: ("C", {"RA": 330, "PAINT": 140, "MID": 40, "CORNER3": 5, "ATB3": 40}, (1.07, 0.92)),
}

# League points per possession by play type, and league 3P% by closest-defender distance.
LEAGUE_PT = {"PRBallHandler": 0.93, "PRRollman": 1.1, "Spotup": 1.04, "OffScreen": 0.98,
             "Handoff": 0.95, "Isolation": 0.95, "Postup": 0.97, "Cut": 1.3}
LEAGUE_CONTEST3 = {"tight": 0.315, "close": 0.335, "open": 0.355, "wide": 0.38}
PT_BY_POS = {  # possessions a starter at each position might log per play type
    1: {"PRBallHandler": 520, "Isolation": 140, "Spotup": 110, "Handoff": 60, "OffScreen": 20},
    2: {"PRBallHandler": 260, "Spotup": 220, "OffScreen": 120, "Handoff": 90, "Isolation": 70},
    3: {"Spotup": 230, "PRBallHandler": 120, "Isolation": 80, "Cut": 70, "OffScreen": 60, "Postup": 40},
    4: {"Spotup": 170, "PRRollman": 110, "Postup": 90, "Cut": 100},
    5: {"PRRollman": 240, "Cut": 170, "Postup": 110, "Spotup": 20},
}
JERSEY = {1: "3", 2: "11", 3: "7", 4: "21", 5: "34"}
HEIGHT = {1: 75, 2: 77, 3: 79, 4: 81, 5: 83}

# Coverage on ball screens. These are placeholder assumptions to edit, not scouting.
TEAMS = {
    "TOR": ("Toronto", "drop"),
    "MIA": ("Miami", "switch"),
    "BOS": ("Boston", "switch"),
    "NYK": ("New York", "drop"),
    "CLE": ("Cleveland", "drop"),
    "MIL": ("Milwaukee", "hedge"),
}


def main() -> None:
    rng = random.Random(2026)
    teams = {}
    for abbr, (city, coverage) in TEAMS.items():
        players = []
        for slot, (pos, atts, (perim, inter)) in POSITIONS.items():
            skill = rng.uniform(-0.04, 0.04)
            zones = {
                z: {"fg": round(LEAGUE[z] + skill + rng.uniform(-0.04, 0.04), 3), "att": a}
                for z, a in atts.items()
            }
            players.append({
                "slot": slot,
                "name": f"{abbr} {pos}",
                "pos": pos,
                "zones": zones,
                "def": {
                    "perimeter": round(perim + rng.uniform(-0.03, 0.03), 3),
                    "interior": round(inter + rng.uniform(-0.03, 0.03), 3),
                },
            })
        allowed = {z: round(v + rng.uniform(-0.025, 0.025), 3) for z, v in LEAGUE.items()}
        teams[abbr] = {"name": city, "coverage": coverage, "allowed": allowed, "players": players}

    # Newer fields use their own seeded generator so the original numbers above don't change.
    extra = random.Random(77)
    for team in teams.values():
        team["playtypesAllowed"] = {pt: {"ppp": round(v + extra.uniform(-0.07, 0.07), 3), "poss": 500}
                                    for pt, v in LEAGUE_PT.items()}
        for p in team["players"]:
            slot = p["slot"]
            p["num"] = JERSEY[slot]
            p["height"] = HEIGHT[slot] + extra.choice([-1, 0, 0, 1])
            p["playtypes"] = {pt: {"ppp": round(LEAGUE_PT[pt] + extra.uniform(-0.15, 0.15), 3), "poss": poss}
                              for pt, poss in PT_BY_POS[slot].items()}
            if slot <= 4:
                lean = extra.uniform(-0.03, 0.03)
                p["contest3"] = {k: {"fg": round(v + lean + extra.uniform(-0.02, 0.02), 3), "att": 60}
                                 for k, v in LEAGUE_CONTEST3.items()}

    data = {"source": "sample", "season": "sample", "league": LEAGUE, "leaguePlaytypes": LEAGUE_PT,
            "leagueContest3": LEAGUE_CONTEST3, "teams": teams}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1))
    print(f"Wrote sample data to {OUT}")


if __name__ == "__main__":
    main()
