# Formation Lens

An interactive tool for seeing how a team's formation changes through a match: by phase of play, by where the ball is, and by what individual players do. It's built on SkillCorner's open broadcast-tracking data, covering 20 matches from the 2024/25 Australian A-League.

## Run it

**Windows:** double-click **`Start Formation Lens.bat`**.
**Any system with Python:** open a terminal in this folder and run `python start.py`.
**With Node.js:** run `npm start`.

Each starts a small local server and opens the dashboard at **http://localhost:8000** (or the next free port). Keep the terminal window open while you use it, and press `Ctrl+C` to stop.
You can still open `dashboard/index.html` directly in Chrome or Edge, but the local server is the more reliable way.
To link straight to a match, add its ID: `http://localhost:8000/?match=2017461`.

You don't need to run the pipeline: all 20 matches are already in `dashboard/data/`.

## What's in it

Every view, layer and panel has an **(i) button** or an **"About this view"** box. Each one explains what the view shows, why a coach or scout would use it, and how to read it.

### Match view
- Scrub through the match or play it at 1×, 4×, 10× or 30×. Playback skips stretches with no tracking.
- **Positions:** Live, Average, or Shape (team-relative average, which keeps the formation sharp). In Shape mode, **Follow play** (on by default) centres the averaged formation on where the team is right now, so it moves with the match. **Live dots** show every player's real position under the averaged shape, and the ball is always live.
- **Filters:** averaging window (15 s to 45 min), phase of play (SkillCorner's labels, from each team's view) and ball zone (own, middle or final third).
- **Ways to draw the formation:** players, lines, template fit, network, block and size, territory, drift trails.
- **Analysis layers:**
  - **Matchups:** who is picking up whom, and which players are free.
  - **Overloads:** where each team outnumbers the other, across 18 zones.
  - **Presence:** pitch control, showing which team would reach each point first.
  - **Rest defence:** players behind the ball against opponents ahead of it.
  - **Phase paths:** each player's route from out of possession through to the finish phase.
- **Send him home:** click a player, then send him back to his defensive spot. The formation is re-fitted without his movement, which shows how much he alone shapes the team. Works for several players at once.
- **Team cards:** formation probabilities, shape metrics, possession and phase mix, each player's listed role against the slot he is filling now, and the shape-change log.
- **Timeline:** goals, shots, subs and red cards; possession and phase; a formation strip for each team every 10 s; detected shape changes; your notes; and a line chart of any shape metric.
- **Pin and compare:** freeze a moment and see arrows of movement since.
- **Notes and export:** tag moments (`T`), jump back to them, export notes as CSV, save and load notes files, and export the pitch as a PNG for slides or reports.
- **Video sync:** load your own recording of the match. Press Sync once per half, then the video drives the dashboard and scrubbing moves the video. The open data has no video.

### Other tabs
| Tab | What it shows |
|---|---|
| Phase × zone | Average shape in 6 phases × 4 ball zones |
| Zone map | The formation used with the ball in each of 18 zones |
| Shape morph | Animation of the team flowing from one phase to the next, with the longest player routes |
| Formation flow | Sankey diagram: out-of-possession shape → build-up and create shape → finish shape, block by block |
| Before / after | Shape, metrics and player movement before and after any sub, goal, shape change or moment |
| Turnovers | Every lost ball: rest defence, counter-press within 2 s, won back within 5 s, opponent shot within 15 s |
| Team profile | Every match of one team, its typical shape in each phase, and a printable scouting page |
| Method & data | Where the data comes from and how every number is calculated |

Keys: `Space` play · `←` `→` 5 s · `Shift` + arrows 1 min · `P` pin · `T` tag · `1`–`9` drawing layers · `Esc` close info.

## Where the data comes from

**[SkillCorner open data](https://github.com/SkillCorner/opendata)** is a public GitHub repository released by SkillCorner with PySport under the MIT licence.

- **Tracking:** player and ball positions extracted from TV broadcasts by computer vision, at 10 frames per second. Players off camera are estimated; roughly half of all positions are actually seen.
- **Phases of play:** SkillCorner's labels for every moment (build-up, create, finish, direct, transitions, high, medium or low block, set plays, chaotic).
- **Dynamic events:** possessions, passes, shots, runs and pressing. The dashboard uses them for shots and the running score.
- **Match files:** line-ups, listed positions, substitutions and pitch size.

Everything else (formations, metrics, matchups, presence, turnovers) is calculated in your browser from those positions. Please credit SkillCorner when you share anything made with it.

## Folders

| Path | What it is |
|---|---|
| `Start Formation Lens.bat`, `start.py`, `start.sh` | Launchers: start a local server and open the browser |
| `server.js`, `package.json` | The same for Node.js (`npm start`) |
| `dashboard/` | The tool itself: `index.html`, `app.js` (core), `layers.js`, `views.js`, `tools.js`, `explain.js`, `style.css`, `vendor/`, and `data/` (one file per match) |
| `pipeline/build_data.py` | Rebuilds `dashboard/data/` from SkillCorner's GitHub. Only needed for new matches |
| `notebooks/` | The analysis notebook the templates and settings come from |

To add matches SkillCorner publishes later, run `python pipeline/build_data.py`. It downloads about 90 MB of tracking per match, retries if GitHub drops the connection, and skips matches already built (`--force` rebuilds them).

## Limits worth knowing
- Roughly 15–30% of each match has no tracking (replays and stoppages). Those stretches show as gaps.
- Formations are matched to 12 templates, 6 defensive and 6 attacking. A low percentage or "poor fit" means no template describes the shape well, which is information, not an error.
- Presence uses a simplified pitch-control model (0.7 s reaction, 5 m/s, ignoring players' running direction), so read it as relative.
- The team profile only covers matches in this dataset: 1 to 5 per team.
- In Auckland FC v Wellington Phoenix (7 December 2024), the event data doesn't account for every goal, and the dashboard flags it.
- This is a post-match and replay tool. Using it live during a game would need a live tracking feed.

## Changes in v2.1
- **Fixed:** in Average and Shape mode, the ball was drawn live while players were averaged over the window, so the ball moved and the players barely did, sitting a median 28 m from where they really were. The averaged shape now follows the live team (median 3 m away), and live dots show the real positions.
- **Fixed:** Live mode now places players and the ball at the same instant, interpolated smoothly between tracking frames and never across a gap.
- **Fixed:** playback now skips stretches with no tracking instead of freezing through them.
- The data was checked and is consistent: the ball is a median 1.1 m from the player SkillCorner marks as having it, and players move about 2 m per second.
