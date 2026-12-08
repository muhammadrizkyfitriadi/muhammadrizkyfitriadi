#!/usr/bin/env python3
"""Generate stats.svg & activity.svg (tema ungu, animasi) dari kalender kontribusi publik GitHub."""
import os, re, sys, datetime as dt, urllib.request

USER = os.environ.get("GH_USER", "muhammadrizkyfitriadi")

def fetch_days(user):
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions",
                                 headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    ids = {m.group(2): m.group(1) for m in re.finditer(
        r'data-date="(\d{4}-\d{2}-\d{2})"\s+id="(contribution-day-component-\d+-\d+)"', html)}
    days = {}
    for m in re.finditer(r'for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]*)</tool-tip>', html):
        cid, text = m.group(1), m.group(2)
        n = re.match(r"\s*(\d+)\s+contribution", text)
        if cid in ids:
            days[ids[cid]] = int(n.group(1)) if n else 0
    if not days:
        raise RuntimeError("Data kontribusi tidak ditemukan")
    return sorted((dt.date.fromisoformat(d), c) for d, c in days.items())

def streaks(days):
    today = dt.date.today()
    days = [(d, c) for d, c in days if d <= today]
    longest = run = 0; ls = le = None; rs = None
    best = (None, 0)
    for d, c in days:
        if c > 0:
            if run == 0: rs = d
            run += 1
            if run > longest: longest, ls, le = run, rs, d
        else:
            run = 0
        if c > best[1]: best = (d, c)
    cur = 0; cs = ce = None
    i = len(days) - 1
    if i >= 0 and days[i][1] == 0: i -= 1      # hari ini belum ada -> mulai dari kemarin
    if i >= 0: ce = days[i][0]
    while i >= 0 and days[i][1] > 0:
        cur += 1; cs = days[i][0]; i -= 1
    return cur, (cs, ce), longest, (ls, le), best, days

def fmt(d): return d.strftime("%b %-d") if d else "-"
def rng(r): return f"{fmt(r[0])} - {fmt(r[1])}" if r[0] else "-"

def stats_svg(days):
    cur, cr, lng, lr, best, days = streaks(days)
    total = sum(c for _, c in days)
    active = sum(1 for _, c in days if c)
    W, H = 800, 210
    R = 42; C = 2 * 3.14159 * R
    pct = min(cur / max(lng, 1), 1)
    def col(x, big, label, sub, delay):
        return f'''<g class="fade" style="animation-delay:{delay}s"><text x="{x}" y="92" class="big">{big}</text>
      <text x="{x}" y="124" class="lbl">{label}</text><text x="{x}" y="148" class="sub">{sub}</text></g>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <style>
    text{{font-family:'Segoe UI',Ubuntu,Arial,sans-serif;text-anchor:middle}}
    .big{{font-size:38px;font-weight:700;fill:#fff}} .lbl{{font-size:16px;fill:#e0aaff}} .sub{{font-size:13px;fill:#9d4edd}}
    .title{{font-size:15px;font-weight:600;fill:#c77dff;letter-spacing:2px}}
    .fade{{opacity:0;animation:up .8s ease-out forwards}}
    @keyframes up{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
    .ring{{stroke-dasharray:{C:.1f};stroke-dashoffset:{C:.1f};animation:draw 1.6s .4s ease-out forwards}}
    @keyframes draw{{to{{stroke-dashoffset:{C*(1-pct):.1f}}}}}
    .flame{{animation:bob 1.6s ease-in-out infinite;transform-origin:center;transform-box:fill-box}}
    @keyframes bob{{0%,100%{{transform:translateY(0) scale(1)}}50%{{transform:translateY(-3px) scale(1.12)}}}}
    .glow{{animation:pulse 3s ease-in-out infinite}} @keyframes pulse{{50%{{stroke-opacity:.35}}}}
  </style>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#7b2cbf" stroke-width="2" class="glow"/>
  <text x="{W/2}" y="34" class="title">CONTRIBUTION STATS - @{USER}</text>
  {col(135, total, "Total (12 bulan)", "Data 1 tahun terakhir", 0.1)}
  {col(665, lng, "Streak Terpanjang", rng(lr), 0.5)}
  <g class="fade" style="animation-delay:.3s">
    <circle cx="400" cy="92" r="{R}" fill="none" stroke="#2a1442" stroke-width="8"/>
    <circle cx="400" cy="92" r="{R}" fill="none" stroke="#c77dff" stroke-width="8" stroke-linecap="round" class="ring" transform="rotate(-90 400 92)"/>
    <text x="400" y="104" class="big" style="font-size:34px">{cur}</text>
    <text x="400" y="162" class="lbl" style="font-weight:700">Streak Sekarang</text>
    <text x="400" y="184" class="sub">{rng(cr)}</text>
  </g>
  <text x="135" y="176" class="sub fade" style="animation-delay:.9s">{active} hari aktif | terbaik: {best[1]} ({fmt(best[0])})</text>
</svg>
'''

def activity_svg(days):
    last = [(d, c) for d, c in days if d <= dt.date.today()][-30:]
    W, H = 800, 240; L, R, T, B = 50, 30, 50, 40
    mx = max(max(c for _, c in last), 3)
    iw, ih = W - L - R, H - T - B
    pts = [(L + i * iw / (len(last) - 1), T + ih - c / mx * ih) for i, (_, c) in enumerate(last)]
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = line + f" L{pts[-1][0]:.1f},{T+ih} L{pts[0][0]:.1f},{T+ih} Z"
    length = sum(((pts[i+1][0]-pts[i][0])**2 + (pts[i+1][1]-pts[i][1])**2) ** .5 for i in range(len(pts)-1)) + 10
    grid = "".join(f'<line x1="{L}" x2="{W-R}" y1="{T+ih-k*ih/4:.1f}" y2="{T+ih-k*ih/4:.1f}" stroke="#2a1442" stroke-dasharray="4 5"/>'
                   f'<text x="{L-10}" y="{T+ih-k*ih/4+4:.1f}" class="ax" style="text-anchor:end">{round(mx*k/4)}</text>' for k in range(5))
    xl = "".join(f'<text x="{pts[i][0]:.1f}" y="{H-14}" class="ax">{fmt(last[i][0])}</text>' for i in range(0, len(last), 6))
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#fff" stroke="#c77dff" stroke-width="2" class="dot" style="animation-delay:{1.2+i*0.03:.2f}s"><title>{fmt(last[i][0])}: {last[i][1]}</title></circle>'
                   for i, (x, y) in enumerate(pts))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs><linearGradient id="ag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9d4edd" stop-opacity=".6"/><stop offset="1" stop-color="#9d4edd" stop-opacity="0"/></linearGradient></defs>
  <style>
    text{{font-family:'Segoe UI',Ubuntu,Arial,sans-serif;text-anchor:middle}}
    .title{{font-size:15px;font-weight:600;fill:#c77dff;letter-spacing:2px}} .ax{{font-size:12px;fill:#9d4edd}}
    .ln{{stroke-dasharray:{length:.0f};stroke-dashoffset:{length:.0f};animation:d 2.2s ease-out forwards}}
    @keyframes d{{to{{stroke-dashoffset:0}}}}
    .ar{{opacity:0;animation:f 1.2s 1.2s forwards}} @keyframes f{{to{{opacity:1}}}}
    .dot{{opacity:0;animation:f .4s forwards}}
    .glow{{animation:pulse 3s ease-in-out infinite}} @keyframes pulse{{50%{{stroke-opacity:.35}}}}
  </style>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#7b2cbf" stroke-width="2" class="glow"/>
  <text x="{W/2}" y="32" class="title">AKTIVITAS 30 HARI TERAKHIR</text>
  {grid}{xl}
  <path d="{area}" fill="url(#ag)" class="ar"/>
  <path d="{line}" fill="none" stroke="#c77dff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" class="ln"/>
  {dots}
</svg>
'''

if __name__ == "__main__":
    days = fetch_days(USER)
    open("stats.svg", "w", encoding="utf-8").write(stats_svg(days))
    open("activity.svg", "w", encoding="utf-8").write(activity_svg(days))
    print("OK:", len(days), "hari data")
