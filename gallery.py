"""Render the public gallery. No stars, account activity or external feeds are queried."""
import base64
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import subprocess
import sys
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET

import snake
from verse import choose

CST = timezone(timedelta(hours=8))
HERE = Path(__file__).resolve().parent

def calendar(day):
    """Four illustrated paper panels, one solar term and one couplet per day."""
    season, term, poem, name, title = choose(day)
    line1, line2 = poem.strip('。').split('，')
    image = base64.b64encode((HERE / 'seasons.jpg').read_bytes()).decode('ascii')
    top = (7, 321, 634, 947)['春夏秋冬'.index(season)]
    tint = {'春':'#506b4a','夏':'#28574e','秋':'#874431','冬':'#395368'}[season]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1254 298" width="1254" height="298" role="img">
<title>{term} · {escape(name)}《{escape(title)}》{escape(poem)}</title>
<defs>
 <clipPath id="frame"><rect width="1254" height="298" rx="16"/></clipPath>
 <linearGradient id="silk"><stop stop-color="#fffaea" stop-opacity=".25"/><stop offset=".32" stop-color="#fff5e3" stop-opacity=".36"/><stop offset=".5" stop-color="#fff9eb" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#frame)">
<image width="1254" height="1254" y="{-top}" xlink:href="data:image/jpeg;base64,{image}"/>
<rect width="1254" height="298" fill="url(#silk)"/>
<g fill="#162f31" font-family="STKaiti,KaiTi,Kaiti SC,FangSong,Noto Serif CJK SC,serif">
<rect x="64" y="39" width="76" height="38" rx="4" fill="#ae412f"/>
<text x="102" y="68" font-size="28" text-anchor="middle" fill="#fff7e4">{term}</text>
<text x="163" y="68" fill="{tint}" font-size="27" letter-spacing="4">{season}日诗笺</text>
<path d="M309 58H343" stroke="{tint}" stroke-width="1.5"/>
<text x="365" y="68" font-size="27" letter-spacing="3" fill="{tint}" font-family="Georgia,serif">{day:%m · %d}</text>
<g font-size="49" letter-spacing="5"><text x="63" y="143">{escape(line1)}，</text><text x="63" y="205">{escape(line2)}。</text></g>
<text x="65" y="261" fill="{tint}" font-size="29" letter-spacing="1.2">{escape(name)}《{escape(title)}》</text>
</g></g></svg>'''

def activity(today, repo):
    # Only the public first-parent history of this profile repository is used.
    since = today - timedelta(days=51*7 + (today.weekday()+1)%7)
    times = subprocess.check_output(['git','log','--first-parent','--format=%ct','HEAD'],cwd=repo,text=True)
    totals = Counter(datetime.fromtimestamp(int(t),CST).date() for t in times.splitlines() if t)
    dates = (since + timedelta(days=i) for i in range(364))
    return [(d.isoformat(),totals[d]) for d in dates]

def generate(dest,repo=HERE,day=None):
    day = day or datetime.now(CST).date()
    days = activity(day,repo)
    dest.mkdir(parents=True,exist_ok=True)
    for filename,svg in [('today.svg',calendar(day)),('trail.svg',snake.render(days)),('trail-still.svg',snake.render(days,still=True))]:
        ET.fromstring(svg)
        assert len(svg.encode('utf-8')) < 1000000
        (dest/filename).write_text(svg,encoding='utf-8')
    print(day,choose(day)[:2],sum(c for _,c in days),'main-branch commits')
if __name__=='__main__':
    generate(Path(sys.argv[1]))
