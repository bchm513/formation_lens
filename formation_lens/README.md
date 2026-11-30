# Formation Lens

An interactive tool for watching how a team's formation changes through a match, by phase of play and by where the ball is. It's built on SkillCorner's open broadcast-tracking data: 20 A-League 2024/25 matches.

## Open it

1. Extract the zip anywhere.
2. Open `dashboard/index.html` in Chrome, Edge, Firefox or Safari (double-click it).

It runs offline, with no install and no server. A match loads in about a second the first time you pick it.
To link straight to a match: `dashboard/index.html?match=2017461`.

## What's in it

**Match view**
- Scrub through the match on the timeline, or press play at 1×, 4×, 10× or 30×. Playback skips stretches with no tracking.
- **Positions:** *Live* (where everyone is now), *Average* (plain average position over the window), or *Shape* (team-relative average, so the formation stays sharp as the block moves; the default).
- **Averaging window:** from 15 seconds to 45 minutes. It counts only moments that pass the filters, looking back from the cursor.
- **Phase filter:** SkillCorner's own phase labels, from each team's point of view. The options are open play, all play, in possession (build-up, create, finish, direct), transitions, out of possession (high, medium and low block), set plays and chaotic.
- **Ball-zone filter:** the shape when the ball is in the team's own, middle or final third.
- **Seven ways to draw the formation, which can be combined:** players, lines (units), template fit (ghost slots with ties to each player), network (Delaunay), block and size (hull, width, depth), territory (Voronoi) and drift trails.
- **Pin and compare:** pin a moment, then scrub; arrows show how each player has moved since.
- **Live stats per team:** best-fit formation with its top 3 probabilities and fit quality; defensive-line height, width, depth, area, team centre and line gaps; possession share and phase mix; and each player's listed role against the slot he is actually filling. Players in a different line from their listed role are flagged.
- **Player card:** click any player for the share of the match he spends in defence, midfield and attack, his most common slots and his current slot.
- **Timeline:** goals, shots, subs and red cards; a possession and phase ribbon; a formation strip for each team (re-evaluated every 10 seconds with your current settings); and a line chart of any shape metric for both teams.

**Phase × zone grid:** the team's average shape in 6 phases × 4 ball zones, with formation, minutes of data and confidence. Click a pitch to open that filter in the match view.

**Method tab:** how every number is defined, plus data caveats for the open match.

Keys: `Space` play/pause · `←` `→` 5 s · `Shift` + arrows 1 min · `P` pin · `1`–`8` toggle layers.

## Folders

| Folder | What's inside |
|---|---|
| `dashboard/` | The tool: `index.html`, `app.js`, `style.css`, `vendor/d3-delaunay` (ISC licence), and `data/`, one file per match |
| `pipeline/build_data.py` | Rebuilds `dashboard/data/` from SkillCorner's GitHub (Python 3, numpy, pandas) |
| `notebooks/` | The analysis notebook the templates and settings come from, run on Melbourne Victory vs Auckland FC |

To add matches SkillCorner publishes later: `cd pipeline && python build_data.py`. It downloads about 90 MB of tracking per match into `pipeline/cache/`.

## Data notes

- Tracking is from broadcast video. SkillCorner estimates positions for players off camera; roughly half of all positions are actually seen. Each player card shows his share.
- Roughly 15–30% of each match has no tracking at all, during replays and stoppages. These show as gaps.
- Goals come from the running score in SkillCorner's event data. In one match (Auckland FC v Wellington Phoenix, 7 Dec 2024), the events don't account for every goal, and the tool flags this.
- Formations are matched to a fixed set of 12 templates, 6 defensive and 6 attacking. A low percentage or "poor fit" means no template describes the shape well. That's information too, not an error.

Data: [SkillCorner open data](https://github.com/SkillCorner/opendata), MIT licence.
