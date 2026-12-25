"""Draw an ink snake over 52 complete weeks of public contributions.

Call render(days) or render(days, still=True). A day is (ISO date, count).
No network requests, no fonts, no third-party modules, no embedded scripts.
"""
from __future__ import annotations

from datetime import date
from math import exp, sin
from random import Random

W, H = 52, 7
X, Y, SIDE = 90, 50, 20
INK = ("#d2e2dc", "#7dba9e", "#57a38d", "#298073", "#15544f")


def _route(counts):
    """Enter each column once, sweep through all active cells, then turn east.

    Dynamic programming keeps empty stretches meandering gently, without
    revisiting an eaten cell or letting the head cross its own tail.
    """
    best = {y: (.35 * abs(y - 3), [y]) for y in range(H)}
    for x in range(W):
        ink = [y for y in range(H) if counts[x * H + y]]
        target = 3 + 1.9 * sin((x + 1) * .375) + .65 * sin(x * .8)
        nxt = {}
        for a, (cost, rows) in best.items():
            for b in range(H):
                if ink and (min(a, b) > ink[0] or max(a, b) < ink[-1]):
                    continue
                value = cost + abs(a - b) + .25 * (b - target) ** 2
                if b not in nxt or value < nxt[b][0]:
                    nxt[b] = value, rows + [b]
        best = nxt
    rows = min(best.values())[1]
    path = [(x, rows[0]) for x in range(-5, 0)]
    for x, (a, b) in enumerate(zip(rows, rows[1:])):
        step = 1 if b >= a else -1
        path.extend((x, y) for y in range(a, b + step, step))
    path.extend((x, rows[-1]) for x in range(W, W + 12))
    return path


def _paper():
    rng = Random(71)
    pieces = ['''<defs>
<linearGradient id="paper" x1="0" y1="0" x2="1" y2=".63"><stop stop-color="#dfece4"/><stop offset=".38" stop-color="#f9f6eb"/><stop offset="1" stop-color="#ecf2ea"/></linearGradient>
<linearGradient id="fog" x2="0" y2="1"><stop stop-color="#619488"/><stop offset="1" stop-color="#a2bbb0" stop-opacity="0"/></linearGradient>
<clipPath id="frame"><rect width="1200" height="220" rx="14"/></clipPath>
<clipPath id="field"><rect x="23" y="25" width="1117" height="170" rx="24"/></clipPath>
<rect id="tile" x="-8" y="-8" width="16" height="16" rx="4"/>
<path id="leaf" d="M0 0Q22 -12 46 -6Q31 -5 17 0Q4 4 0 0Z"/>
</defs>
<g clip-path="url(#frame)"><rect width="1200" height="220" fill="url(#paper)"/>
<circle cx="1026" cy="31" r="18" fill="#d76a4c" opacity=".85"/>''']
    for side in (0, 1):
        tr = 'translate(0 174)' if side else 'translate(1200 0) scale(-1 1)'
        pieces.append(f'<g transform="{tr}">')
        for layer in range(3):
            peaks = [(rng.uniform(0, 470), rng.uniform(12, 60), rng.uniform(6, 24)) for _ in range(11)]
            line = []
            for x in range(0, 640, 4):
                high = max(h * exp(-((x - c) / w) ** 2) for c, w, h in peaks)
                y = 37 + layer * 7 - high + 1.3 * sin(x / 7) + rng.uniform(-1, 1)
                y += 38 * (x / 640) ** 2
                line.append(f'{x} {round(y)}')
            pieces.append(f'<path fill="url(#fog)" opacity="{.33 - .04 * layer:.2f}" d="M{"L".join(line)}V72H0Z"/>')
        pieces.append('</g>')
    for x, y, radius in ((44, 149, 34), (486, 207, 48), (859, 193, 37), (1137, 81, 40), (688, 19, 28)):
        for ratio in (1, .65, .32):
            pieces.append(f'<ellipse cx="{x}" cy="{y}" rx="{radius * ratio:.1f}" ry="{radius * ratio / 5:.1f}" fill="none" stroke="#7caaa1" opacity=".24"/>')
    pieces.append('''<g fill="#345f57" opacity=".89">
<path d="M-9 20Q47 -1 121 26Q42 4 -9 24ZM16 9Q33 28 47 71Q36 30 23 9ZM52 11Q82 5 119 -1Q77 4 61 11Z"/>
<path d="M116 25Q138 27 176 24Q142 30 116 27M57 10Q82 24 91 39Q76 22 57 10"/>
</g>''')
    for x,y,a,s in [(17,19,89,.9),(24,17,51,1.18),(37,43,82,.78),(40,46,59,1.03),(45,10,45,.8),(72,9,-18,.91),(83,14,30,.85),(102,21,16,.88),(116,25,-16,1.08),(131,26,17,.92),(152,26,-6,.8),(89,4,19,.73)]:
        pieces.append(f'<use xlink:href="#leaf" transform="translate({x} {y}) rotate({a}) scale({s})" opacity="{rng.uniform(.62,.95):.2f}" fill="{rng.choice(("#22564d","#60937d","#306657"))}"/>')
    pieces.append('''<path fill="#335e56" d="M907 21Q916 19 923 24Q926 16 939 13L924 29Q917 23 907 21M945 12Q953 10 957 14Q963 9 970 9Q960 14 957 19Z"/>
<g transform="translate(1150 165) rotate(-5)"><rect width="32" height="37" rx="3" fill="#b54c36"/>
<rect x="3" y="3" width="26" height="31" rx="2" stroke="#ffedcb" fill="none" stroke-width="1.25"/>
<path d="M8 9H24M7 29V14H25V29M16 9V29M10 18L13 20M19 18L22 20M10 24L13 26M19 24L22 26" stroke="#ffedcb" fill="none" stroke-width="1.7"/></g>''')
    return ''.join(pieces)


def render(days: list[tuple[str, int]], still: bool = False) -> str:
    """Render 364 consecutive dates starting on Sunday as a standalone SVG."""
    if len(days) != W * H:
        raise ValueError("Expected 52 weeks of dates")
    counts = []
    for i, (iso, n) in enumerate(days):
        dt = date.fromisoformat(iso)
        if (not i and dt.weekday() != 6) or (i and (dt - prev).days != 1):
            raise ValueError("Expected consecutive dates starting on Sunday")
        if not isinstance(n, int) or n < 0:
            raise ValueError("Contribution counts must be nonnegative integers")
        counts.append(n)
        prev = dt
    path = _route(counts)
    at = {pt:i for i,pt in enumerate(path)}
    steps = len(path) - 1
    span = max(14., min(42., steps * .148))
    tick = span * .91 / steps
    start = next(i for i, p in enumerate(path) if p[0] == 16)
    css, body = [], [_paper()]
    def pct(i):
        return f'{91 * i / steps:.4f}%'
    def coords(pt):
        return X + SIDE * pt[0], Y + SIDE * pt[1]
    def heading(i):
        x, y = path[i]
        a, b = path[min(i+1, steps)]
        return 0 if x != a else 90 if b > y else -90 if b < y else 0
    def anim(name, lag=0, easing='linear'):
        return f'{name} {span:.4f}s {easing} {-tick * (start - lag):.4f}s infinite'
    css.append('@keyframes walk{')
    turns = [0]+[i for i in range(1,steps) if heading(i)!=heading(i-1)]+[steps]
    for i in turns:
        x,y=coords(path[i])
        css.append(f'{pct(i)}{{transform:translate({x}px,{y}px)}}')
    css.append(f'100%{{transform:translate({x}px,{y}px)}}}}')
    css.append('@keyframes look{')
    for i in turns:
        css.append(f'{pct(i)}{{transform:rotate({heading(i)}deg)}}')
    css.append('100%{transform:rotate(0deg)}}')
    css.append('.eyes{animation:'+anim('look',0,'step-end')+'}')
    body.append(f'<g fill="{INK[0]}">')
    live=[]
    for i, count in enumerate(counts):
        pos=divmod(i,H)
        x,y=coords(pos)
        body.append(f'<use xlink:href="#tile" x="{x}" y="{y}"/>')
        if count:
            level = min(4,count.bit_length())
            k=at[pos]
            live.append(f'<use class="g{i}" xlink:href="#tile" x="{x}" y="{y}" fill="{INK[level]}"/>')
            css.append(f'@keyframes eat{i}{{0%,{pct(k-.45)}{{opacity:1}}{pct(k+.12)},94%{{opacity:0}}99%,100%{{opacity:1}}}}')
            css.append(f'.g{i}{{animation:{anim("eat"+str(i))}}}')
    body.append('</g>'+''.join(live)+'<g clip-path="url(#field)">')
    for i in range(13,-1,-1):
        lag=i*.51
        k=start-int(lag)
        ax,ay=coords(path[k])
        bx,by=coords(path[k-1])
        f=lag%1
        px,py=ax+(bx-ax)*f,ay+(by-ay)*f
        rad=10.7 if i==0 else 9.2 - 5.7*(i/13)**2
        color=('#114e48','#12554e','#b94a32','#16655b','#1c7266','#237b6d','#2c8576','#338c7b','#459681','#4e9c86','#61a48d','#70ad96','#7bb49c','#86bda5')[i]
        css.append(f'.s{i}{{animation:{anim("walk",lag)}}}')
        body.append(f'<g class="s{i}" transform="translate({px:.2f} {py:.2f})"><circle r="{rad:.2f}" fill="{color}"/>')
        if i==0:
            body.append(f'<g class="eyes" transform="rotate({heading(start)})">')
            body.append('''<path d="M9 0H16L20 3M16 0L20 -3" fill="none" stroke="#b33c28" stroke-linecap="round" stroke-width="2"/>
<g fill="#fff7db"><circle cx="3" cy="-5" r="3.5"/><circle cx="3" cy="5" r="3.5"/></g>
<g fill="#091f21"><circle cx="4" cy="-5" r="1.9"/><circle cx="4" cy="5" r="1.9"/></g></g>''')
        elif i%2==0:
            body.append(f'<circle r="{rad*.29:.2f}" fill="#ffedbd" opacity=".72"/>')
        body.append('</g>')

    style='' if still else '<style>@media (prefers-reduced-motion:no-preference){'+''.join(css)+'}</style>'
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="220" viewBox="0 0 1200 220" role="img" aria-label="水墨贪吃蛇与公开贡献格">'+style+''.join(body)+'</g></g></svg>')


