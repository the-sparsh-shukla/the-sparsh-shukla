"""Turn the-sparsh-shukla's last-year contributions into a skyline SVG.
Run (maintainer, with gh auth):  gh api graphql ... > /tmp/contrib.json  (see repo notes)
or simply: python3 scripts/contribution-skyline.py /tmp/contrib.json assets/contribution-skyline.svg
Each week = one building; height ~ that week's contributions; lit windows ~ active days that week.
"""
import json, math, random, sys
src = sys.argv[1] if len(sys.argv) > 1 else "/tmp/contrib.json"
out = sys.argv[2] if len(sys.argv) > 2 else "assets/contribution-skyline.svg"
d = json.load(open(src))
cal = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = cal["weeks"][-52:]
total = cal["totalContributions"]
active = sum(1 for w in weeks for x in w["contributionDays"] if x["contributionCount"] > 0)
week_totals = [sum(x["contributionCount"] for x in w["contributionDays"]) for w in weeks]
mx = max(week_totals) or 1
W, H, base = 1000, 300, 262
bw = W / 52
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Skyline built from my last 52 weeks of GitHub contributions">',
 '<defs><linearGradient id="bld" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b4a7a"/><stop offset="1" stop-color="#101d33"/></linearGradient>',
 '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1424"/><stop offset="1" stop-color="#16283f"/></linearGradient></defs>',
 f'<rect x="0" y="0" width="{W}" height="{H}" rx="18" fill="url(#sky)"/>']
rng = random.Random(42)
# stars + moon
for _ in range(90):
    parts.append(f'<circle cx="{rng.uniform(8,W-8):.0f}" cy="{rng.uniform(8,120):.0f}" r="{rng.uniform(0.6,1.6):.1f}" fill="#cfe9ff" opacity="{rng.uniform(0.25,0.8):.2f}"/>')
parts.append(f'<circle cx="{W-72}" cy="42" r="20" fill="#f4ecd2"/><circle cx="{W-80}" cy="36" r="17" fill="#12233a"/>')
for i, (w, tot) in enumerate(zip(weeks, week_totals)):
    h = 14 + 168 * math.sqrt(tot / mx)
    x = i * bw + 1.5
    y = base - h
    parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-3:.1f}" height="{h:.1f}" rx="2" fill="url(#bld)"/>')
    if tot == mx:
        parts.append(f'<rect x="{x:.1f}" y="{y-4:.1f}" width="{bw-3:.1f}" height="4" fill="#42D9FF"/>')
    # windows: rows from top, 7 weekday slots; lit if that day had contributions, else sparse dim
    rows = max(2, int(h // 16))
    for r in range(rows):
        for c in range(2):
            wx, wy = x + 3.2 + c * (bw - 9) / 1.4, y + 6 + r * 16
            day = w["contributionDays"][r % len(w["contributionDays"])] if r < 7 else None
            lit = day and day["contributionCount"] > 0
            if lit:
                col = "#FFC46B" if day["contributionCount"] >= 5 else "#42D9FF"
                parts.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="3.4" height="5" fill="{col}"/>')
            elif rng.random() < 0.35:
                parts.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="3.4" height="5" fill="#38506e"/>')
parts.append(f'<rect x="0" y="{base}" width="{W}" height="4" fill="#42D9FF" opacity="0.55"/>')
parts.append(f'<text x="20" y="{H-14}" font-family="monospace" font-size="15" fill="#9fd8ff">{total} contributions · {active} active days · last 52 weeks — every lit window is a day I showed up</text>')
parts.append('</svg>')
open(out, "w").write("\n".join(parts))
print(f"wrote {out}: total={total} active={active} maxweek={mx}")
