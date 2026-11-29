# Breakthrough

A simplified hex wargame in the style of the early Avalon Hill games, in one HTML file (`index.html`). Open it in a browser to play.

Scenarios: random maps, five North Africa offensives and a linked campaign, Guadalcanal, and the Battle of the Bulge.

## Test batches

`.github/workflows/bulge-batch.yml` plays 10 Battle of the Bulge games headless whenever `index.html` or `tools/` changes, or when started by hand from the Actions tab. Each game uses a fixed seed, so a result can be replayed. The summary job writes a report to `docs/tests/`.

- `tools/mkdemo.py` builds `build/demo.html`, the game plus a test hook.
- `tools/bulge_game.py` plays one game and writes its scorecard and turn-by-turn record.
- `tools/bulge_summary.py` combines the games into one report.

Created by Tov Binyamin Brog.
