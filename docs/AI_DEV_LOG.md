# AI-assisted development log
I don't trust code just because it runs. I test it against real data and check that the results make sense for basketball. This log is where I keep track of what went wrong and what I learned.

---

### 1. Roll-man stats were quietly ignored

**What happened:** The data script pulls each player's points per possession by play type from NBA.com. The NBA site spells one play type `PRRollMan`, but the app was looking for `PRRollman`. Nothing crashed. The pick-and-roll roll and pop numbers were just never used.

**How it was caught:** After the first real data run, I went through the downloaded file with Claude, comparing it against what the app actually reads, and the spelling didn't match.

**The fix:** The script now converts every play type to one standard spelling, and a test checks it.

**What I learned:** A mismatch like this doesn't show up as an error. You only find it by checking the data itself.

---

### 2. Every defender had the exact same rating

**What happened:** Every player's defensive rating came back as exactly 1.0. The code looked for a column called `PCT_PLUSMINUS`, but that name only exists in one of NBA.com's tables. In the "3 Pointers" and "Less Than 6Ft" tables it's called `PLUSMINUS`. When the column wasn't found, the code quietly used a neutral 1.0 instead.

**How it was caught:** Reviewing the output, thirty players with an identical value obviously wasn't real data.

**The fix:** The script now finds the column by pattern and is tested against all three table layouts. Ratings now range from about 0.85 (great rim protectors like Myles Turner) to 1.15.

**What I learned:** A "safe" default can hide a bug completely. A script finishing doesn't mean it worked.

---

### 3. Toronto's lineup had no centre

**What happened:** The script picked each team's five players with the most minutes. That week, Toronto's top five had no centre, so RJ Barrett was setting every ball screen in every play. The code was fine, but the basketball was wrong.

**How it was caught:** Reading the lineups the script printed. A wing shouldn't be the roll man in every play.

**The fix:** If the top five has no centre, the fifth spot goes to the team's highest-minute centre. Jakob Poeltl is in there now, with a test for it.

**What I learned:** Some bugs are domain bugs, not code bugs. Knowing the sport is what catches them.

---

### 4. The open corner three always won

**What happened:** In the first version of the outcome model, a kick-out to the weak-side corner won every play against every team. The model measured how open a shooter was when the play ended, but didn't account for the defender closing out while the pass was in the air. The pin-down also scored the same against every defence, because off-ball screens weren't modelled yet.

**How it was caught:** Printing expected points for every play against every coverage. If one read always wins, the model is wrong.

**The fix:** Added a closeout on any shot that needs a pass, and made defenders trail when they chase over an off-ball screen. Now different coverages give up different shots: a hedge leaves the weak-side corner open, and a switch takes away the pin-down curl.

**What I learned:** Sanity-check results against what you know about the sport, not just against the tests.

---

### 5. A judgment call: defender distance on threes only

**The question:** NBA.com shows how well each player shoots depending on how close the nearest defender is. I wanted to use that to show who holds up under a tight contest.

**The catch:** On twos, the most tightly guarded shots are mostly layups, which go in more often than open jumpers. The raw numbers would say tight defence *helps* the shooter, because defender distance is tangled up with shot distance.

**My decision:** Use the defender-distance splits on threes only, where shot distance stays about the same, and pull small samples toward the league average.
