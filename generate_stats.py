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
    tgt = C * (1 - pct)
    spark = ""
    import random
    random.seed(7)
    for i in range(9):
        x = 40 + i * 90 + random.randint(-15, 15); d = 4 + random.random() * 3; b = random.random() * 4
        spark += (f'<circle cx="{x}" cy="196" r="{1.5+random.random()*1.5:.1f}" fill="#e0aaff" opacity="0">'
                  f'<animate attributeName="cy" values="196;60" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;0.9;0" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></circle>')
    def col(x, big, label, sub, cls):
        return (f'<g class="float {cls}"><text x="{x}" y="92" class="big pulse {cls}">{big}</text>'
                f'<text x="{x}" y="124" class="lbl">{label}</text><text x="{x}" y="148" class="sub">{sub}</text></g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <style>
    text{{font-family:'Segoe UI',Ubuntu,Arial,sans-serif;text-anchor:middle}}
    .big{{font-size:38px;font-weight:700;fill:#fff}} .lbl{{font-size:16px;fill:#e0aaff}} .sub{{font-size:13px;fill:#9d4edd}}
    .title{{font-size:15px;font-weight:600;fill:#c77dff;letter-spacing:2px}}
    .float{{animation:fl 3.2s ease-in-out infinite}} @keyframes fl{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}
    .pulse{{animation:pu 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
    @keyframes pu{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.12)}}}}
    .a{{animation-delay:0s}} .b{{animation-delay:.6s}} .c{{animation-delay:1.2s}}
    .glow{{animation:gl 3s ease-in-out infinite}} @keyframes gl{{50%{{stroke-opacity:.35}}}}
  </style>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#7b2cbf" stroke-width="2" class="glow"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="#e0aaff" stroke-width="3" stroke-linecap="round" pathLength="1000" stroke-dasharray="140 860">
    <animate attributeName="stroke-dashoffset" from="0" to="-1000" dur="5s" repeatCount="indefinite"/></rect>
  {spark}
  <text x="{W/2}" y="34" class="title">CONTRIBUTION STATS - @{USER}</text>
  {col(135, total, "Total (12 bulan)", "Data 1 tahun terakhir", "a")}
  {col(665, lng, "Streak Terpanjang", rng(lr), "c")}
  <g class="float b">
    <circle cx="400" cy="92" r="{R}" fill="none" stroke="#2a1442" stroke-width="8"/>
    <circle cx="400" cy="92" r="{R}" fill="none" stroke="#c77dff" stroke-width="8" stroke-linecap="round" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}" transform="rotate(-90 400 92)">
      <animate attributeName="stroke-dashoffset" values="{C:.1f};{tgt:.1f};{tgt:.1f};{C:.1f}" keyTimes="0;0.3;0.85;1" dur="7s" repeatCount="indefinite"/></circle>
    <text x="400" y="104" class="big pulse b" style="font-size:34px">{cur}</text>
    <text x="400" y="162" class="lbl" style="font-weight:700">Streak Sekarang</text>
    <text x="400" y="184" class="sub">{rng(cr)}</text>
  </g>
  <text x="135" y="176" class="sub">{active} hari aktif | terbaik: {best[1]} ({fmt(best[0])})</text>
</svg>
"""

def activity_svg(days):
    last = [(d, c) for d, c in days if d <= dt.date.today()][-30:]
    W, H = 800, 240; L, R, T, B = 50, 30, 50, 40
    mx = max(max(c for _, c in last), 3)
    iw, ih = W - L - R, H - T - B
    n = len(last)
    pts = [(L + i * iw / (n - 1), T + ih - c / mx * ih) for i, (_, c) in enumerate(last)]
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = line + f" L{pts[-1][0]:.1f},{T+ih} L{pts[0][0]:.1f},{T+ih} Z"
    length = sum(((pts[i+1][0]-pts[i][0])**2 + (pts[i+1][1]-pts[i][1])**2) ** .5 for i in range(n-1)) + 10
    grid = "".join(f'<line x1="{L}" x2="{W-R}" y1="{T+ih-k*ih/4:.1f}" y2="{T+ih-k*ih/4:.1f}" stroke="#2a1442" stroke-dasharray="4 5"/>'
                   f'<text x="{L-10}" y="{T+ih-k*ih/4+4:.1f}" class="ax" style="text-anchor:end">{round(mx*k/4)}</text>' for k in range(5))
    xl = "".join(f'<text x="{pts[i][0]:.1f}" y="{H-14}" class="ax">{fmt(last[i][0])}</text>' for i in range(0, n, 6))
    D = 7
    dots = ""
    for i, (x, y) in enumerate(pts):
        t = 0.3 * i / (n - 1)
        dots += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#fff" stroke="#c77dff" stroke-width="2" opacity="0">'
                 f'<title>{fmt(last[i][0])}: {last[i][1]}</title>'
                 f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{t:.3f};{t+0.02:.3f};0.88;0.96;1" dur="{D}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="r" values="3.5;5.5;3.5" dur="1.6s" begin="{i*0.05:.2f}s" repeatCount="indefinite"/></circle>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="ag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9d4edd" stop-opacity=".6"/><stop offset="1" stop-color="#9d4edd" stop-opacity="0"/></linearGradient>
    <filter id="gl"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>
  <style>
    text{{font-family:'Segoe UI',Ubuntu,Arial,sans-serif;text-anchor:middle}}
    .title{{font-size:15px;font-weight:600;fill:#c77dff;letter-spacing:2px}} .ax{{font-size:12px;fill:#9d4edd}}
    .glow{{animation:gl 3s ease-in-out infinite}} @keyframes gl{{50%{{stroke-opacity:.35}}}}
  </style>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#7b2cbf" stroke-width="2" class="glow"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="#e0aaff" stroke-width="3" stroke-linecap="round" pathLength="1000" stroke-dasharray="140 860">
    <animate attributeName="stroke-dashoffset" from="0" to="-1000" dur="5s" repeatCount="indefinite"/></rect>
  <text x="{W/2}" y="32" class="title">AKTIVITAS 30 HARI TERAKHIR</text>
  {grid}{xl}
  <path d="{area}" fill="url(#ag)" opacity="0">
    <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.28;0.4;0.88;1" dur="{D}s" repeatCount="indefinite"/></path>
  <path d="{line}" fill="none" stroke="#c77dff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{length:.0f}" stroke-dashoffset="{length:.0f}">
    <animate attributeName="stroke-dashoffset" values="{length:.0f};0;0;-{length:.0f}" keyTimes="0;0.3;0.88;1" dur="{D}s" repeatCount="indefinite"/></path>
  {dots}
  <circle r="7" fill="#ffffff" filter="url(#gl)" opacity="0">
    <animateMotion path="{line}" dur="{D}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;0.3;1"/>
    <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.3;0.34;1" dur="{D}s" repeatCount="indefinite"/></circle>
</svg>
"""

if __name__ == "__main__":
    days = fetch_days(USER)
    open("stats.svg", "w", encoding="utf-8").write(stats_svg(days))
    open("activity.svg", "w", encoding="utf-8").write(activity_svg(days))
    print("OK:", len(days), "hari data")
