import json, os, urllib.request
from pathlib import Path

query = """query {
 user(login:"Pratik327654") {
   repositories(privacy:PUBLIC, ownerAffiliations:[OWNER]) {totalCount}
   contributionsCollection {
     totalCommitContributions totalPullRequestContributions
     contributionCalendar {
       totalContributions
       weeks { contributionDays {weekday date contributionCount contributionLevel} }
     }
   }
 }
}"""

LEVELS = ['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
COLORS = ['#203351','#585ec4','#8767ff','#429fff','#5cf7e9']


def render(user):
    activity = user['contributionsCollection']
    calendar = activity['contributionCalendar']
    weeks = calendar['weeks']
    first = weeks[0]['contributionDays'][0]['date']
    last = weeks[-1]['contributionDays'][-1]['date']
    stats = [(calendar['totalContributions'],'Contributions'),
             (activity['totalCommitContributions'],'Commits'),
             (activity['totalPullRequestContributions'],'Pull requests'),
             (user['repositories']['totalCount'],'Public repos now')]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="362" viewBox="0 0 1000 362">',
           f'<title>GitHub activity from {first} to {last}. Height shows contribution level.</title>',
           '<style>@media (prefers-reduced-motion: reduce){.snake{display:none}}</style>',
           '<rect width="1000" height="362" rx="22" fill="#080f21"/>',
           '<g font-family="Arial,sans-serif" fill="#deebff">']
    for i,(value,label) in enumerate(stats):
        x = 42 + i*236
        svg.append(f'<text x="{x}" y="55" font-size="39" font-weight="700" fill="#6eefff">{value:,}</text>'
                   f'<text x="{x}" y="85" font-size="23">{label}</text>')

    # Project the seven days in each week onto a sloping plane.
    route = []
    for i,week in enumerate(weeks):
        stops = []
        for day in week['contributionDays']:
            level = LEVELS.index(day['contributionLevel'])
            x = 107 + 16*i - 10*day['weekday']
            y = 195 + 15*day['weekday']
            height = 15*level
            if height:
                svg.append(f'<path d="M{x-11} {y-height+6}h14v{height}h-14z" fill="#414ba6"/>'
                           f'<path d="M{x+3} {y-height+6}l8 -12v{height}l-8 12z" fill="#263b85"/>')
                stops.append((x,y-height))
            svg.append(f'<path d="M{x-11} {y-height+6}h14l8 -12h-14z" fill="{COLORS[level]}"/>')
        # Weave through active days, crossing quiet weeks along a gentle curve.
        if not stops:
            stops = [(107+16*i-10*d,195+15*d) for d in [(2,2,3,4,4,3)[i%6]]]
        route.extend(stops if i%2==0 else reversed(stops))

    if len(route)>1:
        path = 'M'+' L'.join(f'{x} {y}' for x,y in route)
        svg.append('<g class="snake">')
        for k in range(11,-1,-1):
            color = '#ffffff' if k==0 else ('#5dfaff' if k<5 else '#ad92ff')
            svg.append(f'<circle cx="0" cy="0" r="{7-k*.39:.1f}" fill="{color}" stroke="#091630" stroke-width="1">'
                       f'<animateMotion path="{path}" dur="20s" begin="-{2-k*.082:.3f}s" repeatCount="indefinite" calcMode="paced"/></circle>')
        svg.append('</g>')
    svg.append(f'<text x="40" y="337" font-size="21">{first}   —   {last}</text>'
               '<text x="617" y="337" font-size="20">Less</text>')
    for i,color in enumerate(COLORS):
        svg.append(f'<rect x="{675+i*42}" y="{329-i*4}" width="36" height="{8+i*4}" rx="3" fill="{color}"/>')
    return ''.join(svg)+'<text x="897" y="337" font-size="20">More</text></g></svg>'


if __name__ == "__main__":
    req = urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":query}).encode(),
        {"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = json.load(response)
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    Path("assets/activity.svg").write_text(render(data["data"]["user"]),encoding="utf-8")
