"""Counts for a page audit. Standard library only.

python analyze.py posts.csv --followers 1200 --out stats.json
python analyze.py posts.csv --split 2026-05-01      before / after the last audit
python analyze.py posts.csv --since 2026-02-01      only newer posts
"""
import argparse, csv, json, re, statistics as st, sys
from collections import defaultdict
from datetime import date, datetime, timedelta

NUM = ('views', 'likes', 'comments', 'shares', 'saves', 'follows', 'reach', 'hold3', 'watch', 'length')
ALIAS = {'url': 'link', 'com': 'comments', 'dur': 'length', 'duration': 'length', 'kind': 'type',
         'format': 'type', 'sends': 'shares', 'plays': 'views', 'hold': 'hold3', 'posted': 'date'}
MULT = {'k': 1e3, 'm': 1e6, 'b': 1e9, 'lakh': 1e5, 'lakhs': 1e5, 'lac': 1e5, 'l': 1e5, 'crore': 1e7, 'cr': 1e7}


def number(x):
    """'12.5K', '2 lakh', '1,234', '57%' -> number. Empty or unreadable -> None, never 0."""
    if x is None or isinstance(x, (int, float)):
        return x
    s = str(x).strip().lower().replace(',', '').replace('%', '')
    m = re.fullmatch(r'(\d+(?:\.\d+)?)\s*([a-z]*)', s)
    if not m or (m[2] and m[2] not in MULT):
        return None
    v = float(m[1]) * MULT.get(m[2], 1)
    return int(round(v)) if v >= 100 or v == int(v) else v


def when(x):
    s = str(x or '').strip().replace('T', ' ')
    for f, n in (('%Y-%m-%d %H:%M:%S', 19), ('%Y-%m-%d %H:%M', 16), ('%Y-%m-%d', 10)):
        try:
            return datetime.strptime(s[:n], f), n > 10
        except ValueError:
            pass
    return None, False


def load(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        raw = json.load(f) if path.lower().endswith('.json') else list(csv.DictReader(f))
    rows, problems, seen = [], [], set()
    for i, r in enumerate(raw, 2):
        r = {ALIAS.get(str(k).strip().lower(), str(k).strip().lower()): v for k, v in r.items() if k}
        for k in NUM:
            given, r[k] = r.get(k), number(r.get(k))
            if given not in (None, '') and r[k] is None:
                problems.append(f'row {i}: cannot read {k} "{given}"')
        r['when'], r['timed'] = when(r.get('date'))
        if r['when'] is None:
            problems.append(f'row {i}: date "{r.get("date")}" is not like 2026-05-14')
        link = str(r.get('link') or '').split('?')[0].rstrip('/')
        if link and link in seen:
            problems.append(f'row {i}: {link} is in the table twice, second one skipped')
            continue
        seen.add(link)
        if r['views'] is None:
            problems.append(f'row {i}: no views, left out of the counts')
            continue
        r['type'] = str(r.get('type') or '').strip() or 'Not sorted'
        r['joint'] = str(r.get('joint') or '').strip().lower() in ('yes', 'y', '1', 'true')
        rows.append(r)
    return rows, problems


def mid(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 1) if xs else None


def rate(rows, key):
    """Per 1,000 views, over the posts where the number is known."""
    k = [r for r in rows if r.get(key) is not None and r['views']]
    v = sum(r['views'] for r in k)
    return {'per_1000': round(sum(r[key] for r in k) / v * 1000, 1), 'posts': len(k)} if v else None


def name(r):
    return {'link': r.get('link') or '', 'date': str(r['when'].date()) if r['when'] else '', 'views': r['views'],
            'type': r['type'], 'note': r.get('note') or ''}


def summary(rows):
    out = {'posts': len(rows), 'views': sum(r['views'] for r in rows), 'typical_views': mid(r['views'] for r in rows)}
    for k in ('likes', 'comments', 'shares', 'saves', 'follows'):
        out[k] = rate(rows, k)
    for k in ('hold3', 'watch'):
        out[k] = mid(r[k] for r in rows)
    return out


def analyze(rows, followers=None, today=None):
    today = today or date.today()
    s = summary(rows)
    total, typical = s['views'] or 1, s['typical_views'] or 1
    top = sorted(rows, key=lambda r: -r['views'])
    s['top_share'] = {str(n): round(sum(r['views'] for r in top[:n]) / total * 100, 1) for n in (1, 2, 5) if len(rows) > n}
    s['top'], s['bottom'] = [name(r) for r in top[:10]], [name(r) for r in top[-10:][::-1]]
    s['big_hits'] = [name(r) for r in top if r['views'] >= 5 * typical][:15]

    groups = defaultdict(list)
    for r in rows:
        groups[r['type']].append(r)
    s['types'] = sorted(({'type': t, 'posts': len(g), 'share_of_posts': round(len(g) / len(rows) * 100, 1),
                          'typical_views': mid(r['views'] for r in g), 'best': max(r['views'] for r in g),
                          'share_of_views': round(sum(r['views'] for r in g) / total * 100, 1),
                          'joint': sum(r['joint'] for r in g),
                          'likes': rate(g, 'likes'), 'shares': rate(g, 'shares'), 'saves': rate(g, 'saves'),
                          'follows': rate(g, 'follows'), 'hold3': mid(r['hold3'] for r in g),
                          'enough': len(g) >= 3} for t, g in groups.items()), key=lambda t: (not t['enough'], -t['typical_views']))

    dated = sorted((r for r in rows if r['when']), key=lambda r: r['when'])
    if dated:
        s['from'], s['to'] = str(dated[0]['when'].date()), str(dated[-1]['when'].date())
        months = defaultdict(list)
        for r in dated:
            months[r['when'].strftime('%Y-%m')].append(r['views'])
        s['months'] = [{'month': m, 'posts': len(v), 'typical_views': mid(v)} for m, v in sorted(months.items())]
        s['silences'] = [{'from': str(a['when'].date()), 'to': str(b['when'].date()), 'days': (b['when'].date() - a['when'].date()).days}
                         for a, b in zip(dated, dated[1:]) if (b['when'].date() - a['when'].date()).days >= 14]
        bursts, run = [], []
        for r in [r for r in dated if r['timed']]:
            if run and r['when'] - run[0]['when'] > timedelta(hours=1):
                if len(run) >= 3:
                    bursts.append(run)
                run = []
            run.append(r)
        if len(run) >= 3:
            bursts.append(run)
        s['bursts'] = [{'start': str(b[0]['when']), 'posts': len(b), 'views': [r['views'] for r in b]} for b in bursts]
        s['still_young'] = [name(r) for r in dated if (today - r['when'].date()).days < 3]

    likes = mid(r['likes'] / r['views'] * 1000 for r in rows if r['likes'] is not None and r['views'])
    s['ask_if_boosted'] = [dict(name(r), likes=r['likes']) for r in top if likes and r['likes'] is not None
                           and r['views'] >= 5 * typical and r['likes'] / r['views'] * 1000 < likes / 3][:10]
    if followers is not None:
        s['followers'] = followers
        s['views_per_follower'] = round(total / followers) if followers else None
    return s


def show(s):
    f = lambda x: '-' if x is None else f'{x:,.0f}'
    p = lambda x: '-' if not x else f'{x["per_1000"]:g}'
    print(f'{s["posts"]} posts, {s.get("from", "?")} to {s.get("to", "?")}, {f(s["views"])} views')
    print(f'Typical post: {f(s["typical_views"])} views')
    for n, v in s['top_share'].items():
        print(f'  top {n}: {v:g}% of all views')
    if s.get('followers'):
        print(f'{f(s["followers"])} followers, one for every {f(s["views_per_follower"])} views')
    print(f'\n{"Type":<44}{"Posts":>6}{"Typical":>10}{"Best":>12}{"Likes":>7}{"Shares":>8}{"Saves":>7}{"Follows":>9}   per 1,000 views')
    for t in s['types']:
        print(f'{t["type"][:43]:<44}{t["posts"]:>6}{f(t["typical_views"]):>10}{f(t["best"]):>12}{p(t["likes"]):>7}{p(t["shares"]):>8}'
              f'{p(t["saves"]):>7}{p(t["follows"]):>9}' + ('' if t['enough'] else '   only a hint: under 3 posts'))
    for key, title in (('silences', 'Silences of 14 days or more'), ('bursts', '3 or more posts within an hour'),
                       ('ask_if_boosted', 'Many views, few likes: ask if boosted'), ('still_young', 'Under 3 days old, still counting')):
        if s.get(key):
            print(f'\n{title}: {len(s[key])}')
            for x in s[key][:6]:
                print('  ' + ', '.join(f'{k} {v}' for k, v in x.items() if v not in ('', None)))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('posts'); a.add_argument('--followers', type=number); a.add_argument('--out')
    a.add_argument('--since'); a.add_argument('--split'); a.add_argument('--today')
    a = a.parse_args()
    for flag in ('since', 'split', 'today'):
        if getattr(a, flag) and when(getattr(a, flag))[0] is None:
            sys.exit(f'--{flag} needs a date like 2026-05-14')
    rows, problems = load(a.posts)
    if a.since:
        rows = [r for r in rows if r['when'] and r['when'] >= when(a.since)[0]]
    if not rows:
        sys.exit('No posts with views found.\n' + '\n'.join(problems))
    s = analyze(rows, a.followers, when(a.today)[0].date() if a.today else None)
    if a.split:
        d = when(a.split)[0]
        s['split'] = {'date': a.split, **{k: summary(g) if g else None for k, g in (
            ('before', [r for r in rows if r['when'] and r['when'] < d]), ('after', [r for r in rows if r['when'] and r['when'] >= d]))}}
    s['problems'] = problems
    show(s)
    if a.split:
        print(f'\nBefore and after {a.split}')
        for k in ('posts', 'typical_views', 'likes', 'shares', 'saves', 'follows', 'hold3', 'watch'):
            v = [(x or {}).get(k) for x in (s['split']['before'], s['split']['after'])]
            v = [x['per_1000'] if isinstance(x, dict) else x for x in v]
            if any(x is not None for x in v):
                unit = ' per 1,000 views' if k in ('likes', 'shares', 'saves', 'follows') else ''
                print(f'  {k + unit:<26}{"-" if v[0] is None else v[0]!s:>10}{"-" if v[1] is None else v[1]!s:>10}')
    if problems:
        print(f'\nCheck these {len(problems)}:'); print('\n'.join('  ' + x for x in problems[:20]))
    if a.out:
        with open(a.out, 'w', encoding='utf-8') as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
        print(f'\nSaved {a.out}')
