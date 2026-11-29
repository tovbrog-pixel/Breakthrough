# Breakthrough

A simplified hex wargame in the style of the early Avalon Hill games, in one HTML file (`index.html`). Open it in a browser to play.

Scenarios: random maps, the Mediterranean campaign (five desert offensives, Torch to Tunis, Sicily, then Salerno to Rome), Guadalcanal, Normandy, the Battle of the Bulge, the Fall of Berlin, and the Six Day War of June 1967 (Sinai, the West Bank and the Golan on one map, with ceasefires that come front by front). Sicily and Salerno to Rome can also be played on their own from their historical start.

## Test batches

`.github/workflows/scenario-batch.yml` plays 10 games of one scenario headless whenever `index.html`, `tools/` or `tests/batch.txt` changes. `tests/batch.txt` names the scenario and player mode for those runs, for example `tunisia ai` or `italy push`, or when started by hand from the Actions tab with a scenario and player mode. Each game uses a fixed seed, so a result can be replayed. The summary job writes a report to `docs/tests/`.

- `tools/mkdemo.py` builds `build/demo.html`, the game plus a test hook.
- `tools/scn_game.py` plays one game and writes its scorecard and turn-by-turn record. Player modes: `ai` (the game's computer plays your side), `static`, `drop`, and `push` (a simple attacker that marches each unit on the nearest enemy-held scorecard town).
- `tools/scn_summary.py` combines the games into one report.
- `tools/bulge_game.py` and `tools/bulge_summary.py` are the older Bulge-only versions.

Created by Tov Binyamin Brog.
