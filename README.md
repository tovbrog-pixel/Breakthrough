# Breakthrough

A simplified hex wargame in the style of the early Avalon Hill games, in one HTML file (`index.html`). Open it in a browser to play.

Scenarios: random maps, five North Africa offensives and a linked campaign, Guadalcanal, Normandy, and the Battle of the Bulge.

## Test batches

`.github/workflows/scenario-batch.yml` plays 10 games of one scenario headless whenever `index.html` or `tools/` changes (Normandy by default), or when started by hand from the Actions tab with a scenario and player mode. Each game uses a fixed seed, so a result can be replayed. The summary job writes a report to `docs/tests/`.

- `tools/mkdemo.py` builds `build/demo.html`, the game plus a test hook.
- `tools/scn_game.py` plays one game and writes its scorecard and turn-by-turn record.
- `tools/scn_summary.py` combines the games into one report.
- `tools/bulge_game.py` and `tools/bulge_summary.py` are the older Bulge-only versions.

Created by Tov Binyamin Brog.
