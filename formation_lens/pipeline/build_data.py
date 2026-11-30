"""Build dashboard data files from SkillCorner open data.

For each match: downloads (and caches) the match metadata, phases of play, dynamic events and
extrapolated tracking, then writes dashboard/data/<match_id>.js with 2 Hz positions for every
player and the ball, phases, possession and events. Also writes dashboard/data/index.js.

Coordinates: metres, pitch centre = (0, 0). The home team always attacks left to right (+x),
in both halves, so +y is the home team's left.

Usage:  python build_data.py [match_id ...] [--force]
        no ids = every match in matches.json; matches already in dashboard/data are skipped unless --force.
        Downloads retry automatically if GitHub drops the connection; rerunning resumes where it stopped.
"""
import json, sys, time
from pathlib import Path
import shutil
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'cache'
OUT = ROOT.parent / 'dashboard' / 'data'
RAW = 'https://raw.githubusercontent.com/SkillCorner/opendata/master/data'
LFS = 'https://media.githubusercontent.com/media/SkillCorner/opendata/master/data'
STEP = 5          # keep every 5th frame: 10 fps -> 2 Hz
MISSING = -9999   # sentinel for "no position"


def download(url, path, tries=6):
    """Download to a temp file, then rename, retrying with backoff if GitHub drops the connection."""
    tmp = path.with_suffix(path.suffix + '.part')
    for k in range(tries):
        try:
            req = Request(url, headers={'User-Agent': 'formation-lens-pipeline/1.0 (+https://github.com/SkillCorner/opendata)'})
            with urlopen(req, timeout=120) as r, open(tmp, 'wb') as f:
                shutil.copyfileobj(r, f, 1 << 20)
            tmp.replace(path)
            return
        except (URLError, HTTPError, ConnectionError, TimeoutError, OSError) as e:
            wait = 2 ** k
            print(f'  download failed ({e.__class__.__name__}: {e}); retry {k + 1}/{tries} in {wait}s', flush=True)
            time.sleep(wait)
    raise RuntimeError(f'Could not download {url} after {tries} tries. Check your connection and run the script again; finished files are kept.')


def fetch(mid, name, lfs=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f'{mid}_{name}'
    if not path.exists():
        download(f'{LFS if lfs else RAW}/matches/{mid}/{mid}_{name}', path)
    assert path.stat().st_size > 1000, f'{path} looks like a Git LFS pointer, not data'
    return path


def clock_seconds(ts):
    h, m, s = ts.split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)


def build(mid):
    meta = json.load(open(fetch(mid, 'match.json')))
    phases = pd.read_csv(fetch(mid, 'phases_of_play.csv'))
    events = pd.read_csv(fetch(mid, 'dynamic_events.csv'), low_memory=False)
    home, away = meta['home_team']['id'], meta['away_team']['id']
    side = {1: 1, 2: 2}
    team_code = {home: 1, away: 2}
    # flip a period when the home team attacks right to left in it
    flip = {p: -1 if meta['home_team_side'][p - 1] == 'right_to_left' else 1 for p in (1, 2)}

    frames, clock, period, ball, poss = [], [], [], [], []
    pos = {}   # player_id -> {sample_index: (x, y, detected)}
    with open(fetch(mid, 'tracking_extrapolated.jsonl', lfs=True)) as f:
        for line in f:
            r = json.loads(line)
            if r['period'] is None or r['frame'] % STEP or not r['player_data']:
                continue
            i, fl = len(frames), flip[r['period']]
            frames.append(r['frame']); period.append(r['period']); clock.append(clock_seconds(r['timestamp']))
            b = r['ball_data']
            ball.append((round(b['x'] * fl, 1), round(b['y'] * fl, 1)) if b['x'] is not None else (None, None))
            g = r['possession']['group']
            poss.append(1 if g == 'home team' else 2 if g == 'away team' else 0)
            for p in r['player_data']:
                pos.setdefault(p['player_id'], {})[i] = (p['x'] * fl, p['y'] * fl, p['is_detected'])
    frames = np.array(frames); n = len(frames)

    def sample_of(frame):
        return int(np.clip(np.searchsorted(frames, frame), 0, n - 1))

    def enc(v):
        return MISSING if v is None or (isinstance(v, float) and np.isnan(v)) else int(round(v * 10))

    players = []
    for p in meta['players']:
        if p['id'] not in pos:
            continue
        d = pos[p['id']]; s0, s1 = min(d), max(d)
        xy, det = [], []
        for i in range(s0, s1 + 1):
            if i in d:
                xy += [enc(d[i][0]), enc(d[i][1])]; det.append(1 if d[i][2] else 0)
            else:
                xy += [MISSING, MISSING]; det.append(0)
        players.append(dict(id=p['id'], name=f"{p['first_name']} {p['last_name']}".strip(), short=p['short_name'],
                            num=p['number'], team=team_code[p['team_id']], role=p['player_role']['acronym'],
                            roleName=p['player_role']['name'], group=p['player_role']['position_group'],
                            gk=p['player_role']['acronym'] == 'GK', s0=s0, xy=xy,
                            detected=round(float(np.mean(det)), 3)))

    ph = []
    for r in phases.itertuples():
        ph.append([team_code[r.team_in_possession_id], r.team_in_possession_phase_type,
                   r.team_out_of_possession_phase_type, sample_of(r.frame_start), sample_of(r.frame_end)])
    phase_idx = np.full(n, -1)
    for k, (_, _, _, a, b) in enumerate(ph):
        phase_idx[a:b + 1] = np.where(phase_idx[a:b + 1] == -1, k, phase_idx[a:b + 1])

    ev = []
    shots = events[events.end_type == 'shot']
    for r in shots.itertuples():
        fl = flip[int(r.period)]
        ev.append(dict(type='shot', s=sample_of(r.frame_end if not np.isnan(r.frame_end) else r.frame_start),
                       team=team_code[r.team_id], player=r.player_name,
                       x=round(r.x_end * fl, 1), y=round(r.y_end * fl, 1), goal=bool(r.lead_to_goal)))
    # goals from the running score, so own goals and penalties are caught too
    sc = events[['frame_start', 'team_id', 'team_score', 'opponent_team_score']].dropna().sort_values('frame_start')
    hs = np.where(sc.team_id == home, sc.team_score, sc.opponent_team_score)
    as_ = np.where(sc.team_id == home, sc.opponent_team_score, sc.team_score)
    prev = (0, 0)
    for fr, h, a in zip(sc.frame_start, hs, as_):
        if (h, a) != prev and h >= prev[0] and a >= prev[1]:
            scorer = 1 if h > prev[0] else 2
            cands = [e for e in ev if e['type'] == 'shot' and e['team'] == scorer and e['goal'] and e['s'] <= sample_of(fr)]
            s = cands[-1]['s'] if cands else sample_of(fr)
            ev.append(dict(type='goal', s=s, team=scorer, score=[int(h), int(a)],
                           player=cands[-1]['player'] if cands else None))
            prev = (h, a)
    for p in meta['players']:
        tot = p['playing_time']['total']
        if tot and tot['start_frame'] > meta['match_periods'][0]['start_frame'] + 10:
            ev.append(dict(type='sub', s=sample_of(tot['start_frame']), team=team_code[p['team_id']], player=p['short_name'], role=p['player_role']['acronym']))
        if p.get('red_card'):
            ev.append(dict(type='red', s=sample_of(tot['end_frame']) if tot else 0, team=team_code[p['team_id']], player=p['short_name']))
    ev.sort(key=lambda e: e['s'])

    score_ok = bool(prev[0] == meta['home_team_score'] and prev[1] == meta['away_team_score'])
    team = lambda t: dict(id=t['id'], name=t['name'], short=t['short_name'], acronym=t['acronym'])
    data = dict(id=mid, date=meta['date_time'], home=team(meta['home_team']), away=team(meta['away_team']),
                score=[meta['home_team_score'], meta['away_team_score']], scoreFromEvents=score_ok,
                pitch=[meta['pitch_length'], meta['pitch_width']], stadium=meta['stadium']['name'],
                round=(meta.get('competition_round') or {}).get('name'),
                n=n, hz=10 // STEP, clock=[round(c, 1) for c in clock],
                period=[int(v) for v in period], poss=poss,
                ball=[enc(v) for b in ball for v in b],
                phase=phase_idx.tolist(), phases=ph, players=players, events=ev)
    OUT.mkdir(parents=True, exist_ok=True)
    js = 'window.SC_DATA = window.SC_DATA || {};\nwindow.SC_DATA[%d] = %s;\n' % (mid, json.dumps(data, separators=(',', ':'), default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
    (OUT / f'{mid}.js').write_text(js)
    return dict(id=mid, date=meta['date_time'][:10], home=meta['home_team']['short_name'], away=meta['away_team']['short_name'],
                score=data['score'], round=data['round'], samples=n, players=len(players), kb=len(js) // 1024, scoreFromEvents=score_ok)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    force = '--force' in sys.argv
    CACHE.mkdir(parents=True, exist_ok=True)
    if args:
        ids = [int(a) for a in args]
    else:
        download(f'{RAW}/matches.json', CACHE / 'matches.json')
        ids = [m['id'] for m in json.load(open(CACHE / 'matches.json'))]
    idx_path = OUT / 'index.js'
    index = {}
    if idx_path.exists():   # keep matches built earlier
        index = {m['id']: m for m in json.loads(idx_path.read_text().split('=', 1)[1].rstrip().rstrip(';'))}
    failed = []
    for mid in ids:
        if not force and (OUT / f'{mid}.js').exists() and mid in index:
            print(f'{mid}: already built, skipping (use --force to rebuild)')
            continue
        t = time.time()
        try:
            info = build(mid)
        except Exception as e:
            print(f'{mid}: FAILED - {e}', flush=True); failed.append(mid); continue
        index[mid] = info
        print(info, f'{time.time() - t:.0f}s', flush=True)
        OUT.mkdir(parents=True, exist_ok=True)
        idx_path.write_text('window.SC_INDEX = %s;\n' % json.dumps(sorted(index.values(), key=lambda m: m['date'], reverse=True), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
    if failed:
        print(f'\n{len(failed)} match(es) failed: {failed}. Run the script again to retry them.')
