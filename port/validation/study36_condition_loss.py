"""Study 36: how much condition a player loses in a match, by position, Stamina, minutes and the condition he started at.

The lineup app's design (its 2026-12-01-fm27-condition-at-full-time-lab-study-design.md). The host reports each player's
condition as the match plays it (player record P_(0x1bc8), u16 0-10000): at kick-off (native_condition_kickoff), when
he leaves the pitch (native_on_pitch_change, "condition") and at full time (native_condition_full_time).

Part 0, the check against the game: replay one saved match on its own seed and print every player's condition.
  .venv/bin/python port/validation/study36_condition_loss.py check NEWEST|PATH.pkm [--host PATH]
"""
import argparse, glob, json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))


def condition_events(lines):
    """From a host log's lines: per (side, roster index) {'kickoff', 'off': [(minute, condition)], 'on': [minute],
    'full_time', 'on_pitch'} in condition points (0-100), and the full-time clock in minutes."""
    out, ft = {}, None
    for e in map(json.loads, lines):
        ev = e.get('event')
        if ev == 'native_condition_kickoff':
            for j, c in e['players']: out.setdefault((e['side'], j), {'off': [], 'on': []})['kickoff'] = c / 100
        elif ev == 'native_on_pitch_change' and 'condition' in e:
            d = out.setdefault((e['side'], e['roster_index']), {'off': [], 'on': []})
            (d['on'].append(round(e['clock'] / 240, 1)) if e['on'] else d['off'].append((round(e['clock'] / 240, 1), e['condition'] / 100)))
        elif ev == 'native_condition_full_time':
            ft = round(e['clock'] / 240, 1)
            for j, c, on, *_ in e['players']:
                d = out.setdefault((e['side'], j), {'off': [], 'on': []}); d['full_time'] = c / 100; d['on_pitch'] = bool(on)
    return out, ft


def check(a):
    import study
    path = Path(a.match) if a.match != 'NEWEST' else Path(max(glob.glob(str(Path.home() / 'Library/Application Support/Sports Interactive/Football Manager 27/games/*/*.pkm')) + glob.glob(str(ROOT / 'private/saved_matches/*/*.pkm')), key=os.path.getmtime))
    A = study.app(); base = A.validate_scenario(A.SAVED_MATCHES.open(str(path)).default)
    host = Path(a.host).resolve() if a.host else ROOT / 'private/engine_dev/fm27_native/fm27_mac_host'
    import study34_sharpness_drop as SD
    log = ROOT / 'runs/condition-part0' / f'check_{path.stem}.jsonl'; log.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(host), '--fixture', str(path), '--output', str(log)], env=SD.host_env(host), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    lines = log.read_text().splitlines(); ev, ft = condition_events(lines)
    score = next((json.loads(l)['score'] for l in lines if '"natural_match_finished"' in l), None)
    print(f'{path.name}: replayed on its own seed, score {score}, full time at {ft} minutes (the saved score is in the file name or the game)')
    for side, t in enumerate(base['teams']):
        print(f"\n{t.get('name') or ('Home', 'Away')[side]}")
        for j, p in enumerate(t['players']):
            d = ev.get((side, j))
            if not d or ('full_time' not in d) or (j >= 11 and not d['on'] and not d['off']): continue
            how = 'whole match' if j < 11 and not d['off'] else (f"off at {d['off'][-1][0]}'" if d['off'] and not d['on_pitch'] else f"on at {d['on'][0]}'" if d['on'] else '')
            if j < 11 and d['off'] and d['on_pitch']: how = 'whole match (treated)'
            print(f"  {p.get('name', j):28s} kick-off {d.get('kickoff', 0):5.0f}%  full time {d['full_time']:5.0f}%  ({d['full_time']:.2f})  {how}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check'); c.add_argument('match', help='NEWEST or a saved match (.pkm)'); c.add_argument('--host')
    a = p.parse_args(); {'check': check}[a.cmd](a)


if __name__ == '__main__': main()
