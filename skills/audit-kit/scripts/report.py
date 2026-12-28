"""report.json -> designed PDF, using Chrome, Edge or Chromium. Standard library only.

python report.py report.json --out audit.pdf --png preview
"""
import argparse, html, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

W, H = 1600, 1000
THEME = {'paper': '#f4f6f8', 'ink': '#15181d', 'accent': '#1746d1', 'good': '#0f7a4d', 'bad': '#c8321f',
         'display': 'Archivo', 'body': 'Archivo', 'pattern': 'plain'}
CSS = Path(__file__).resolve().parent.parent / 'assets' / 'report.css'


def t(x):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(str(x if x is not None else ''))).replace('\n', '<br>')


def num(x):
    return f'{x:,.0f}' if isinstance(x, (int, float)) and abs(x) >= 100 else (f'{x:g}' if isinstance(x, (int, float)) else t(x))


def tone(x):
    return 't-' + re.sub(r'\W', '', str(x or 'plain'))


class Report:
    def __init__(self, d, base):
        self.d, self.base = d, base

    def img(self, src):
        if not src:
            return ''
        p = (self.base / src).resolve()
        if not p.is_file():
            sys.exit(f'Picture not found: {p}')
        return f'<div class="shot"><img src="{p.as_uri()}" alt=""></div>'

    def head(self, p):
        return f'<h1>{t(p.get("title"))}</h1>' + (f'<p class="lead">{t(p["text"])}</p>' if p.get('text') else '')

    def cover(self, p):
        m = p.get('marks', [])
        rows = ''.join(f'<tr><td>{t(x[0])}</td><td class="pp">{"page " + t(x[2]) if len(x) > 2 else ""}</td><td class="mk">{t(x[1])}</td><td class="of">/10</td></tr>' for x in m)
        total = f'<div class="total"><b>{sum(x[1] for x in m):g}</b><span>out of {len(m) * 10}</span></div>' if m else ''
        facts = ''.join(f'<div><span>{t(a)}</span><b>{t(b)}</b></div>' for a, b in p.get('facts', []))
        return (f'<div class="cl"><p class="kick">{t(p.get("subtitle"))}</p><h1>{t(p.get("title"))}</h1><div class="facts">{facts}</div></div>'
                f'<div class="cr">{total}<table>{rows}</table><p class="verdict">{t(p.get("verdict"))}</p></div>')

    def dots(self, p):
        total, gs = int(p['total']), p['groups']
        if sum(int(g['n']) for g in gs) != total:
            sys.exit(f'"{p.get("title")}": the groups add up to {sum(int(g["n"]) for g in gs)}, not {total}')
        cols = max(20, min(60, round((total * 2.9) ** .5)))
        cells = ''.join(f'<i class="{tone(g.get("tone"))}"></i>' * int(g['n']) for g in gs)
        keys = ''.join(f'<div class="{tone(g.get("tone"))}"><b>{t(g["label"])}</b><p>{t(g.get("text"))}</p></div>' for g in gs)
        return (self.head(p) + f'<div class="dots" style="grid-template-columns:repeat({cols},1fr)">{cells}</div>'
                f'<p class="unit">{t(p.get("unit"))}</p><div class="keys">{keys}</div>')

    def bars(self, p):
        top = max([r['value'] for r in p['rows']] + [1])
        a, b, c = (p.get('labels') or ['Type of post', 'Posted', 'Views on a typical post'])
        rows = ''.join(f'<div class="bar {tone(r.get("tone"))}"><span>{t(r["name"])}</span><em>{num(r.get("posted", ""))}</em>'
                       f'<div><i style="width:{max(.6, r["value"] / top * 84):.1f}%"></i><b>{num(r["value"])}</b></div></div>' for r in p['rows'])
        return self.head(p) + f'<div class="bar hd"><span>{t(a)}</span><em>{t(b)}</em><div>{t(c)}</div></div>{rows}' + (f'<p class="note">{t(p["note"])}</p>' if p.get('note') else '')

    def posts(self, p):
        return self.head(p) + '<div class="posts">' + ''.join(
            f'<div>{self.img(x.get("img"))}<b class="big">{num(x.get("value"))}</b><p>{t(x.get("text"))}</p></div>' for x in p['items']) + '</div>'

    def compare(self, p):
        side = lambda x, c: f'<div class="side {c}">{self.img(x.get("img"))}<div><b class="big">{num(x.get("value"))}</b><h2>{t(x.get("name"))}</h2><p>{t(x.get("text"))}</p></div></div>'
        return self.head(p) + f'<div class="pair">{side(p["left"], "t-good")}{side(p["right"], "t-bad")}</div>' + (f'<p class="lesson">{t(p["lesson"])}</p>' if p.get('lesson') else '')

    def list(self, p):
        return self.head(p) + '<div class="list">' + ''.join(
            f'<div><h2>{t(x["name"])}</h2><p>{t(x.get("text"))}</p>' + (f'<p class="fix">{t(x["fix"])}</p>' if x.get('fix') else '') + '</div>' for x in p['items']) + '</div>'

    def fixes(self, p):
        return self.head(p) + '<table class="fixes"><tr><th></th><th>Now</th><th>Change it to</th></tr>' + ''.join(
            f'<tr><th>{t(x["name"])}</th><td>{t(x.get("now"))}</td><td class="new">{t(x.get("new"))}</td></tr>' for x in p['items']) + '</table>'

    def calendar(self, p):
        shows = p.get('shows', {})
        head = '<tr><th></th>' + ''.join(f'<th>{t(d)}</th>' for d in p['days']) + '</tr>'
        body = ''
        for w in p['weeks']:
            body += f'<tr><th>{t(w["name"])}</th>' + ''.join(
                f'<td class="{tone(shows.get(c.get("show")))}"><b>{t(c.get("show"))}</b>{t(c.get("idea"))}</td>' if c else '<td></td>' for c in w['cells']) + '</tr>'
        return self.head(p) + f'<table class="cal">{head}{body}</table>'

    def goals(self, p):
        tb = '<tr>' + ''.join(f'<th>{t(c)}</th>' for c in p.get('columns', [])) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{num(c)}</td>' for c in r) + '</tr>' for r in p.get('rows', []))
        return self.head(p) + f'<table class="goals">{tb}</table><div class="blocks">' + ''.join(
            f'<div><h2>{t(b["name"])}</h2><p>{t(b["text"])}</p></div>' for b in p.get('blocks', [])) + f'</div><p class="checked">{t(p.get("checked"))}</p>'

    def html(self, p):
        return self.head(p) + p['html']

    def build(self):
        th = {**THEME, **self.d.get('theme', {})}
        fonts = '&'.join('family=' + quote(f).replace('%20', '+') + ':wght@400;500;600;700;800' for f in dict.fromkeys((th['display'], th['body'])))
        root = ':root{' + ''.join(f'--{k}:{th[k]};' for k in ('paper', 'ink', 'accent', 'good', 'bad')) + f'--display:"{th["display"]}";--body:"{th["body"]}"}}'
        kinds = ('cover', 'dots', 'bars', 'posts', 'compare', 'list', 'fixes', 'calendar', 'goals', 'html')
        out = ''
        for i, p in enumerate(self.d['pages'], 1):
            if p.get('type') not in kinds:
                sys.exit(f'Page {i}: unknown type "{p.get("type")}". Use one of: {", ".join(kinds)}')
            try:
                body = getattr(self, p['type'])(p)
            except KeyError as e:
                sys.exit(f'Page {i} ({p["type"]}): {e} is missing')
            foot = '' if i == 1 else f'<footer><span>{t(self.d.get("footer"))}</span><span>{i}</span></footer>'
            out += f'<section class="pg p-{p["type"]} bg-{th["pattern"]}{" few" if len(p.get("items") or p.get("rows") or []) <= {"list": 4, "fixes": 4, "goals": 4, "bars": 7}.get(p["type"], 0) or p["type"] == "compare" else ""}"><div class="in">{body}</div>{foot}</section>'
        # Marks every page whose text runs out of its box, so the script can stop.
        check = ("addEventListener('load',()=>document.fonts.ready.then(()=>{const bad=[];document.querySelectorAll('.pg').forEach((p,i)=>{"
                 "const b=p.querySelector('.in'),r=b.getBoundingClientRect();let m=0;b.querySelectorAll('*').forEach(e=>{const q=e.getBoundingClientRect();"
                 "m=Math.max(m,q.bottom-r.bottom,q.right-r.right)});if(m>2)bad.push((i+1)+':'+Math.round(m))});"
                 "document.body.dataset.over=bad.join(',')||'none'}))")
        return (f'<!DOCTYPE html><html lang="{t(self.d.get("lang", "en"))}"><head><meta charset="utf-8"><title>{t(self.d.get("name", "Audit"))}</title>'
                f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&display=swap"><style>{CSS.read_text(encoding="utf-8")}{root}{self.d.get("css", "")}</style></head>'
                f'<body>{out}<script>{check}</script></body></html>')


def browser():
    env = os.environ
    c = [env.get('CHROME')] + [shutil.which(x) for x in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'msedge', 'microsoft-edge')]
    for b in (env.get('PROGRAMFILES'), env.get('PROGRAMFILES(X86)'), env.get('LOCALAPPDATA')):
        if b:
            c += [f'{b}/Google/Chrome/Application/chrome.exe', f'{b}/Microsoft/Edge/Application/msedge.exe']
    c += ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    return next((x for x in c if x and Path(x).is_file()), None) or sys.exit('Install Chrome or Edge, or set CHROME to its path.')


def run(exe, *args):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
        r = subprocess.run([exe, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--allow-file-access-from-files',
                            f'--user-data-dir={prof}', '--virtual-time-budget=9000', *args], capture_output=True, timeout=180)
    return r.stdout.decode('utf-8', 'replace')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('report'); a.add_argument('--out', default='audit.pdf'); a.add_argument('--png', help='folder for page previews')
    a = a.parse_args()
    src = Path(a.report).resolve()
    d = json.loads(src.read_text(encoding='utf-8-sig'))
    page = src.with_suffix('.html')
    page.write_text(Report(d, src.parent).build(), encoding='utf-8')
    exe, url, out = browser(), page.as_uri(), Path(a.out).resolve()
    over = re.search(r'<body data-over="([^"]*)"', run(exe, f'--window-size={W},{H}', '--dump-dom', url))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    run(exe, '--no-pdf-header-footer', f'--print-to-pdf={out}', url)
    if not out.is_file():
        sys.exit('The browser did not make the PDF. Close it and try again.')
    if a.png:
        folder = Path(a.png).resolve(); folder.mkdir(parents=True, exist_ok=True)

        def shot(i):
            one = page.with_name(f'_p{i}.html')
            one.write_text(page.read_text(encoding='utf-8').replace('</style>', f'.pg:not(:nth-of-type({i})){{display:none!important}}</style>', 1), encoding='utf-8')
            run(exe, f'--window-size={W},{H}', f'--screenshot={folder / f"page{i:02d}.png"}', one.as_uri())
            one.unlink()

        with ThreadPoolExecutor(3) as pool:
            list(pool.map(shot, range(1, len(d['pages']) + 1)))
        print(f'Previews: {folder}')
    print(f'{len(d["pages"])} pages: {out}')
    if not over:
        sys.exit('Could not check for text running out of a page. Look at every page yourself.')
    if over[1] != 'none':
        sys.exit('Too much on ' + ', '.join('page {} ({} px over)'.format(*x.split(':')) for x in over[1].split(',')) + '. Cut words, then run again.')
    print('Everything fits.')
