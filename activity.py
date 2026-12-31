"""Render a year of GitHub activity as a looping pixel cat chase."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

QUERY = """{user(login:"ChandruWritesCode"){contributionsCollection{
  contributionCalendar{totalContributions weeks{contributionDays{
    weekday date contributionCount contributionLevel
  }}}
}}}"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


def render(calendar):
    weeks = calendar["weeks"]
    width = 18 * len(weeks) + 48
    points = []
    colors = ["#344259", "#586e95", "#87b9dc", "#f3a7c8", "#ffdaea"]
    total = calendar["totalContributions"]
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="217" viewBox="0 0 {width} 217">
<title>{total} contributions in the past year</title>
<style>text{{font:16px monospace;fill:#f3d0e2}}@media(prefers-reduced-motion:reduce){{.runner{{display:none}}.dot{{opacity:1!important}}}}</style>
<rect width="100%" height="100%" rx="16" fill="#151d30"/>
<text x="25" y="31">❯ ./activity --year</text>
<text x="{width-25}" y="31" text-anchor="end">{total:,} contributions</text>"""]
    for row in range(7):
        for col in (range(len(weeks)) if row % 2 == 0 else reversed(range(len(weeks)))):
            x, y = 33 + col * 18, 59 + row * 18
            points.append(f"{x},{y}")
            day = next((d for d in weeks[col]["contributionDays"] if d["weekday"] == row), None)
            if not day:
                continue
            level = LEVELS.index(day["contributionLevel"])
            svg.append(f'<rect x="{x-7}" y="{y-7}" width="14" height="14" rx="4" fill="{colors[level]}"/>')
            if level:
                t = (len(points)-1)/(7*len(weeks))
                svg.append(f'<circle class="dot" cx="{x}" cy="{y}" r="3" fill="#17223b"><animate attributeName="opacity" values="1;0;1" keyTimes="0;{max(t,0.0001):.5f};1" calcMode="discrete" dur="32s" repeatCount="indefinite"/></circle>')
    for i, color in enumerate(colors):
        svg.append(f'<rect x="{width-164+18*i}" y="190" width="13" height="13" rx="3" fill="{color}"/>')
    svg.append(f"""<text x="25" y="202" style="fill:#9edbcf;font-size:14px">chandru@github</text>
<text x="{width-211}" y="202" style="font-size:14px">Less</text>
<text x="{width-66}" y="202" style="font-size:14px">More</text>
<g class="runner"><animateMotion dur="32s" repeatCount="indefinite" path="M{' L'.join(points)}"/>
<path fill="#fff1d3" stroke="#12192a" stroke-width="1.6" d="M-10 -11L-4 -6H4L10 -11V5L5 9H-5L-10 5Z"/>
<path stroke="#151d30" stroke-width="2.6" d="M-5 -2v4M5 -2v4"/>
<path stroke="#e6759d" stroke-width="3" d="M-2 4h4"/></g></svg>""")
    return "\n".join(svg)


if __name__ == "__main__":
    req = Request("https://api.github.com/graphql", json.dumps({"query": QUERY}).encode(),
                  {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Content-Type": "application/json"})
    with urlopen(req, timeout=25) as response:
        cal = json.load(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    if len(cal["weeks"]) < 52:
        raise ValueError("Incomplete calendar")
    Path("activity.svg").write_text(render(cal), encoding="utf8")
