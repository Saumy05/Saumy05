"""Write month labels and a last-updated caption into the snk snake SVGs.

The snake SVG uses viewBox "-16 -32 880 192": 53 week-columns, 16px pitch, first
column at x=2, so labels placed at x=2+16*col line up exactly with the grid.
They are drawn inside the empty margin above and below the grid.
"""
import sys
from datetime import date, datetime, timedelta, timezone

out = sys.argv[1] if len(sys.argv) > 1 else "dist"
now = datetime.now(timezone.utc)
today = now.date()
last_start = today - timedelta(days=(today.weekday() + 1) % 7)  # Sunday-start weeks
starts = [last_start - timedelta(weeks=52 - i) for i in range(53)]

labels, prev_month, last_i = [], None, None
for i, s in enumerate(starts):
    # month of the day in the column's middle, like GitHub's own graph
    mid = s + timedelta(days=3)
    if prev_month is not None and mid.month != prev_month:
        labels.append((2 + i * 16, mid.strftime("%b")))
        last_i = i
    prev_month = mid.month
# label the very first column only if the next label is far enough away
if labels and (labels[0][0] - 2) // 16 >= 3:
    labels.insert(0, (2, (starts[0] + timedelta(days=3)).strftime("%b")))

first = starts[0].strftime("%b %Y")
caption = f"Last 12 months  ·  {first} – {today.strftime('%b %Y')}  ·  updated {today.strftime('%d %b %Y')} (UTC)"

for name, color in (
    ("github-contribution-grid-snake.svg", "#57606a"),
    ("github-contribution-grid-snake-dark.svg", "#8b949e"),
):
    path = f"{out}/{name}"
    svg = open(path, encoding="utf-8").read()
    months = "".join(f'<text x="{x}" y="-20">{t}</text>' for x, t in labels)
    extra = (
        f'<g fill="{color}" font-size="11" '
        f'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif">'
        f'{months}<text x="432" y="146" text-anchor="middle">{caption}</text></g>'
    )
    assert svg.rstrip().endswith("</svg>"), path
    svg = svg.rstrip()[: -len("</svg>")] + extra + "</svg>"
    open(path, "w", encoding="utf-8").write(svg)
    print("patched", path)
print("labels:", [t for _, t in labels])
