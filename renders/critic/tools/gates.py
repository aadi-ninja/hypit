#!/usr/bin/env python3
"""gates.py: the gate ledger for one film. Keeps every version, who approved what, autopilot windows,
and every rejection reason (which feeds the learning loop). Plain JSON, no dependencies.

State lives in the shared project folder so every thread sees it:
    /mnt/project-files/<film>/gates/state.json          (this film)
    /mnt/project-files/production/critic/ledger.jsonl  (every film: rejections, critic misses)

Commands (all take --state PATH; --ledger PATH defaults to production/critic/ledger.jsonl next to this tool):
  init FILM --machine NAME --root PATH       start a film; ROOT is that machine's storage folder (machines.md)
  newver GATE                                 reserve the next version folder name for GATE (g3_v001 ...), never reused
  critic GATE VER --verdict pass|fail --scores look=8,anatomy=7 --report PATH [--round N]
  submit GATE VER                             mark VER as sent to aadi (after the critic passed, or after 3 rounds)
  approve GATE VER --by aadi|autopilot [--note TEXT]
  reject GATE VER --by aadi|critic --reason "category: text" [--reason ...]
  miss GATE VER --reason "category: text"     aadi found something the critic passed (a critic miss)
  rollback GATE VER                           make VER the approved one again; later gates become "stale"
  autopilot on --until ISO --by aadi | autopilot off
  status                                      table of gates, versions, verdicts, autopilot
  summary --since ISO                         everything decided since a time (the morning summary)
  stats                                       rejection counts per gate and category across all films

Gates: 1 script, 2 voiceover, 3 designs, 4 storyboard+animatic, 5 full 30 fps, 6 final 60 fps.
"""
import argparse, datetime as dt, json, os, sys

GATES = {1: 'script', 2: 'voiceover', 3: 'designs', 4: 'storyboard', 5: 'film 30 fps', 6: 'final 60 fps'}
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_LEDGER = os.path.normpath(os.path.join(HERE, '..', 'ledger.jsonl'))


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')


def load(p):
    if not os.path.exists(p):
        sys.exit(f'no state at {p}; run init first')
    return json.load(open(p))


def save(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.tmp'
    json.dump(s, open(tmp, 'w'), indent=1)
    os.replace(tmp, p)


def log(s, **e):
    e['at'] = now()
    s['log'].append(e)


def ledger(path, s, **e):
    e.update(at=now(), film=s['film'])
    with open(path, 'a') as fh:
        fh.write(json.dumps(e) + '\n')


def gate(s, g):
    g = str(int(g))
    return s['gates'].setdefault(g, {'name': GATES[int(g)], 'versions': {}, 'approved': None, 'status': 'open'})


def ver(s, g, v):
    G = gate(s, g)
    if v not in G['versions']:
        sys.exit(f'gate {g} has no version {v}; use newver first')
    return G['versions'][v]


def autopilot_active(s):
    ap = s.get('autopilot')
    if not ap or not ap.get('on'):
        return False
    return now() < ap['until_utc']


def main():
    P = argparse.ArgumentParser()
    P.add_argument('--state', required=True)
    P.add_argument('--ledger', default=DEFAULT_LEDGER)
    sub = P.add_subparsers(dest='cmd', required=True)
    x = sub.add_parser('init'); x.add_argument('film'); x.add_argument('--machine', required=True); x.add_argument('--root', required=True)
    x = sub.add_parser('newver'); x.add_argument('gate', type=int)
    x = sub.add_parser('critic'); x.add_argument('gate', type=int); x.add_argument('ver')
    x.add_argument('--verdict', choices=['pass', 'fail'], required=True); x.add_argument('--scores', default='')
    x.add_argument('--report', required=True); x.add_argument('--round', type=int, default=1)
    x = sub.add_parser('submit'); x.add_argument('gate', type=int); x.add_argument('ver')
    x = sub.add_parser('approve'); x.add_argument('gate', type=int); x.add_argument('ver')
    x.add_argument('--by', choices=['aadi', 'autopilot'], required=True); x.add_argument('--note', default='')
    x = sub.add_parser('reject'); x.add_argument('gate', type=int); x.add_argument('ver')
    x.add_argument('--by', choices=['aadi', 'critic'], required=True); x.add_argument('--reason', action='append', required=True)
    x = sub.add_parser('miss'); x.add_argument('gate', type=int); x.add_argument('ver'); x.add_argument('--reason', action='append', required=True)
    x = sub.add_parser('rollback'); x.add_argument('gate', type=int); x.add_argument('ver')
    x = sub.add_parser('autopilot'); x.add_argument('mode', choices=['on', 'off']); x.add_argument('--until'); x.add_argument('--by', default='aadi')
    sub.add_parser('status')
    x = sub.add_parser('summary'); x.add_argument('--since', required=True)
    sub.add_parser('stats')
    a = P.parse_args()

    if a.cmd == 'stats':
        rows = [json.loads(l) for l in open(a.ledger)] if os.path.exists(a.ledger) else []
        by = {}
        for r in rows:
            k = (r.get('gate'), r.get('kind'), r.get('category'))
            by.setdefault(k, set()).add(r['film'])
            by.setdefault(('count',) + k, []).append(1)
        print(f'{len(rows)} ledger entries')
        keys = sorted({k for k in by if k[0] != 'count'}, key=lambda k: (-len(by[('count',) + k]), str(k)))
        for k in keys:
            n, films = len(by[('count',) + k]), by[k]
            flag = '  <- repeats across films: automate a check' if len(films) > 1 else ''
            print(f'  gate {k[0]}  {k[1]:12s} {str(k[2]):18s} {n:3d}x  films: {", ".join(sorted(films))}{flag}')
        return

    if a.cmd == 'init':
        if os.path.exists(a.state):
            sys.exit(f'{a.state} exists; refusing to overwrite a film ledger')
        s = {'film': a.film, 'machine': a.machine, 'root': a.root, 'created': now(), 'gates': {}, 'autopilot': None, 'log': []}
        for g in GATES:
            gate(s, g)
        log(s, ev='init', machine=a.machine, root=a.root)
        save(a.state, s)
        print(f'film {a.film}: versions go under {a.root}/{a.film}/gates/ on {a.machine}')
        return

    s = load(a.state)
    if a.cmd == 'newver':
        G = gate(s, a.gate)
        n = len(G['versions']) + 1
        v = f'v{n:03d}'
        G['versions'][v] = {'created': now(), 'folder': f'{s["root"]}/{s["film"]}/gates/g{a.gate}_{v}', 'critic': [], 'status': 'draft'}
        G['status'] = 'in progress'
        log(s, ev='newver', gate=a.gate, ver=v)
        save(a.state, s)
        print(G['versions'][v]['folder'])
    elif a.cmd == 'critic':
        V = ver(s, a.gate, a.ver)
        sc = dict((k, float(v)) for k, v in (p.split('=') for p in a.scores.split(',') if p))
        V['critic'].append({'round': a.round, 'verdict': a.verdict, 'scores': sc, 'report': a.report, 'at': now()})
        V['status'] = 'critic ' + a.verdict
        log(s, ev='critic', gate=a.gate, ver=a.ver, verdict=a.verdict, round=a.round, scores=sc)
        save(a.state, s)
    elif a.cmd == 'submit':
        V = ver(s, a.gate, a.ver)
        V['status'] = 'with aadi'
        V['submitted'] = now()
        log(s, ev='submit', gate=a.gate, ver=a.ver)
        save(a.state, s)
    elif a.cmd == 'approve':
        if a.by == 'autopilot' and not autopilot_active(s):
            sys.exit('autopilot is not on (or its window ended): only aadi can approve now')
        for g in range(1, a.gate):
            if not gate(s, g)['approved']:
                sys.exit(f'gate {g} is not approved yet; gates go in order')
        G, V = gate(s, a.gate), ver(s, a.gate, a.ver)
        if a.by == 'autopilot':
            last = V['critic'][-1] if V['critic'] else None
            if not last or last['verdict'] != 'pass':
                sys.exit('autopilot may only approve a version whose latest critic verdict is pass')
            if a.gate == 6:
                sys.exit('autopilot never signs off the 60 fps final: that stays with aadi')
        V['status'] = 'approved by ' + a.by
        V['approved'] = {'by': a.by, 'at': now(), 'note': a.note}
        G['approved'] = a.ver
        G['status'] = 'approved'
        log(s, ev='approve', gate=a.gate, ver=a.ver, by=a.by, note=a.note)
        save(a.state, s)
    elif a.cmd in ('reject', 'miss'):
        V = ver(s, a.gate, a.ver)
        by = 'aadi' if a.cmd == 'miss' else a.by
        kind = 'critic_miss' if a.cmd == 'miss' else ('rejected_by_' + by)
        for r in a.reason:
            cat, _, text = r.partition(':')
            if not text:
                cat, text = 'other', r
            ledger(a.ledger, s, gate=a.gate, ver=a.ver, kind=kind, category=cat.strip().lower(), text=text.strip())
        if a.cmd == 'reject':
            V['status'] = 'rejected by ' + by
            V.setdefault('rejections', []).append({'by': by, 'at': now(), 'reasons': a.reason})
            if by == 'aadi':
                G = gate(s, a.gate)
                if G['approved'] == a.ver:
                    G['approved'] = None
                G['status'] = 'rework'
        else:
            V.setdefault('critic_misses', []).extend(a.reason)
        log(s, ev=a.cmd, gate=a.gate, ver=a.ver, by=by, reasons=a.reason)
        save(a.state, s)
        print(f'{len(a.reason)} reason(s) logged. Now turn each into a lesson + checklist item (critic/README.md, step 6).')
    elif a.cmd == 'rollback':
        G = gate(s, a.gate)
        if 'approved' not in ver(s, a.gate, a.ver):
            sys.exit(f'{a.ver} was never approved; roll back only to a version that was approved before')
        G['approved'] = a.ver
        G['status'] = 'approved'
        stale = []
        for g in range(a.gate + 1, 7):
            H = gate(s, g)
            if H['approved'] or H['versions']:
                H['status'] = 'stale'
                H['approved'] = None
                stale.append(g)
        log(s, ev='rollback', gate=a.gate, ver=a.ver, stale=stale)
        save(a.state, s)
        print(f'gate {a.gate} back to {a.ver}; gates {stale} need redoing (their old versions are kept)')
    elif a.cmd == 'autopilot':
        if a.mode == 'on':
            if not a.until:
                sys.exit('--until is required (aadi says when he is back)')
            u = dt.datetime.fromisoformat(a.until)
            if u.tzinfo is None:
                sys.exit('give --until with a time zone, e.g. 2026-12-02T08:00+05:30')
            s['autopilot'] = {'on': True, 'until': a.until, 'until_utc': u.astimezone(dt.timezone.utc).isoformat(timespec='seconds'),
                              'by': a.by, 'started': now()}
        else:
            if s.get('autopilot'):
                s['autopilot']['on'] = False
                s['autopilot']['ended'] = now()
        log(s, ev='autopilot', mode=a.mode, until=a.until)
        save(a.state, s)
    elif a.cmd == 'status':
        ap = s.get('autopilot')
        print(f'{s["film"]}  on {s["machine"]}  root {s["root"]}  autopilot: ' +
              (f'ON until {ap["until"]}' if autopilot_active(s) else 'off'))
        for g in sorted(s['gates'], key=int):
            G = s['gates'][g]
            vs = ', '.join(f'{v}:{V["status"]}' for v, V in G['versions'].items()) or '-'
            print(f'  {g} {G["name"]:13s} {G["status"]:12s} approved={G["approved"] or "-":5s} {vs}')
    elif a.cmd == 'summary':
        ev = [e for e in s['log'] if e['at'] >= dt.datetime.fromisoformat(a.since).astimezone(dt.timezone.utc).isoformat(timespec='seconds')]
        for e in ev:
            print(json.dumps(e))


if __name__ == '__main__':
    main()
