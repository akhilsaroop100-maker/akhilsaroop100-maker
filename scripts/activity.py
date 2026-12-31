"""Draw a rolling 53-week calendar from GitHub's own contribution days."""
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path


def calendar(days):
    end = max(days)
    start = end - dt.timedelta(days=(end.weekday()+1)%7 + 52*7)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="286" viewBox="0 0 1200 286" role="img" aria-label="GitHub contribution calendar">',
             '<rect width="1200" height="286" rx="20" fill="#0b0d20"/>',
             '<style>text{font-family:monospace;font-size:16px;fill:#b3beda}.snake{opacity:0}@media(prefers-reduced-motion:no-preference){.snake{opacity:1;animation:travel 32s linear infinite}@keyframes travel{to{stroke-dashoffset:-1000}}}</style>']
    total = sum(n for d,n in days.items() if start <= d <= end)
    parts.append(f'<text x="43" y="43" style="font-size:23px;fill:#f1f3ff">{total} contributions</text>')
    parts.append(f'<text x="1157" y="43" text-anchor="end">GITHUB  /  THROUGH {end:%d %b %Y}</text>')
    for i,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:
        parts.append(f'<text x="40" y="{109+i*20}">{label}</text>')
    path = []
    for week in range(53):
        sunday = start + dt.timedelta(days=7*week)
        x = 99 + 20*week
        if sunday.day <= 7 and week < 52:
            parts.append(f'<text x="{x}" y="79">{sunday:%b}</text>')
        for row in (range(7) if week%2==0 else reversed(range(7))):
            day = sunday + dt.timedelta(days=row)
            if day > end:
                continue
            val = days.get(day,0)
            color = ['#20243f','#624bb4','#9061ff','#bf9eff','#84e5ff'][sum(val>=n for n in [1,2,4,7])]
            y = 96+row*20
            parts.append(f'<rect x="{x}" y="{y}" width="16" height="16" rx="4" fill="{color}"><title>{day}: {val}</title></rect>')
            path.append(f'{x+8},{y+8}')
    parts.append('<polyline class="snake" fill="none" stroke="#c4f5ff" stroke-linejoin="round" stroke-linecap="round" stroke-width="4" pathLength="1000" stroke-dasharray="0.1 1 10 988.9" points="'+' '.join(path)+'"/>')
    parts.append('<text x="99" y="263">Daily contributions</text><text x="903" y="263">Less</text><text x="1115" y="263">More</text>')
    for i,col in enumerate(['#20243f','#624bb4','#9061ff','#bf9eff','#84e5ff']):
        parts.append(f'<rect x="{960+i*29}" y="250" width="16" height="16" rx="4" fill="{col}"/>')
    return ''.join(parts)+'</svg>'


if __name__ == '__main__':
    query = 'query { user(login:"akhilsaroop100-maker"){ contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }'
    request = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query':query}).encode(), headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'], 'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=30) as response:
        weeks = json.load(response)['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    days = {dt.date.fromisoformat(d['date']): d['contributionCount'] for w in weeks for d in w['contributionDays']}
    if len(days) < 350:
        raise ValueError('Incomplete calendar from GitHub')
    Path('activity.svg').write_text(calendar(days),encoding='utf-8')
