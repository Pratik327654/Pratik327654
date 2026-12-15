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

def render(user):
    activity = user["contributionsCollection"]
    calendar = activity["contributionCalendar"]
    weeks = calendar["weeks"]
    palette = dict(zip(["NONE","FIRST_QUARTILE","SECOND_QUARTILE","THIRD_QUARTILE","FOURTH_QUARTILE"],
                       ["#1c2944","#414598","#795aea","#549bff","#57f1ed"]))
    start = weeks[0]["contributionDays"][0]["date"]
    end = weeks[-1]["contributionDays"][-1]["date"]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="274" viewBox="0 0 1000 274">',
           '<rect width="1000" height="274" rx="20" fill="#080f21"/>',
           '<g font-family="sans-serif" fill="#e4efff">']
    stats = [(calendar["totalContributions"],"contributions"),(activity["totalCommitContributions"],"commits"),
             (activity["totalPullRequestContributions"],"pull requests"),(user["repositories"]["totalCount"],"public repos now")]
    for n,(value,label) in enumerate(stats):
        x = 36 + n*236
        svg.append(f'<text x="{x}" y="46" font-size="34" fill="#61efff">{value:,}</text><text x="{x}" y="74" font-size="21">{label}</text>')
    for i,week in enumerate(weeks):
        for day in week["contributionDays"]:
            svg.append(f'<rect x="{40+i*17}" y="{94+day["weekday"]*17}" width="14" height="14" rx="3" fill="{palette[day["contributionLevel"]]}"/>')
    svg.append(f'<text x="38" y="249" font-size="21">{start}   —   {end}</text><text x="727" y="249" font-size="19">Less</text>')
    for i,color in enumerate(palette.values()):
        svg.append(f'<rect x="{780+i*20}" y="235" width="14" height="14" fill="{color}"/>')
    return ''.join(svg) + '<text x="888" y="249" font-size="19">More</text></g></svg>'

if __name__ == "__main__":
    req = urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":query}).encode(),
        {"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = json.load(response)
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    Path("assets/activity.svg").write_text(render(data["data"]["user"]),encoding="utf-8")
