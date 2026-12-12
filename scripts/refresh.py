"""Refresh just the data blocks of the public profile. Run with Python 3 and gh."""

import json
import subprocess
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

README = Path(__file__).resolve().parents[1] / "README.md"
QUERY = """
query($endCursor: String) {
  user(login: "yashashwi-s") {
    repositories(first: 100, after: $endCursor, privacy: PUBLIC,
                 ownerAffiliations: OWNER, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        id name url homepageUrl isArchived isPrivate isFork pushedAt stargazerCount
        primaryLanguage { name }
        latestRelease { tagName url }
      }
    }
  }
}
"""

APPS = {
    "R_kgDOS5hvHQ": (
        "Arras",
        "Put photos, collages and slideshows on your desktop without cropping them to fit a widget.",
    ),
    "R_kgDOWIlDWw": (
        "SonoKeep",
        "Play lossless music and bring your playlists, ratings and play counts along without moving your files.",
    ),
}
ARCHIVED = {"R_kgDOTMmZDg"}


def repositories():
    result = subprocess.check_output(
        ["gh", "api", "graphql", "--paginate", "--slurp", "-f", f"query={QUERY}"],
        timeout=90,
    )
    public = {}
    for page in json.loads(result):
        if page.get("errors"):
            raise RuntimeError("Incomplete GitHub response")
        for repo in page["data"]["user"]["repositories"]["nodes"]:
            if not repo["isPrivate"] and not repo["isFork"]:
                public[repo["id"]] = repo
    if not public:
        raise RuntimeError("No public repositories returned")
    return public


def link(url, text):
    if urlsplit(url).scheme != "https":
        raise ValueError("Expected an HTTPS link")
    return f'<a href="{escape(url, quote=True)}">{escape(text)}</a>'


def app_card(repo):
    name, description = APPS[repo["id"]]
    url = repo["url"]
    site = repo["homepageUrl"] or url
    links = [link(url, "Source")]
    if site != url:
        links.insert(0, link(site, "Website"))
    release = repo["latestRelease"]
    if release:
        links.append(link(release["url"], release["tagName"]))
    stars = repo["stargazerCount"]
    return f"""<td width="50%" valign="top">
  <a href="{escape(site, quote=True)}"><img src="./assets/{name.lower()}.png" alt="{name} for Mac" width="100%"></a>
  <h3>{link(url, name)} &nbsp; <sub>★ {stars:,}</sub></h3>
  <p>{description}</p>
  <p>{" · ".join(links)}</p>
</td>"""


def activity(repos):
    rows = []
    for repo in repos.values():
        if repo["id"] in ARCHIVED or repo["name"] == "yashashwi-s" or not repo["pushedAt"]:
            continue
        name = link(repo["url"], repo["name"])
        language = (repo["primaryLanguage"] or {}).get("name", "—")
        day = datetime.fromisoformat(repo["pushedAt"].replace("Z", "+00:00"))
        rows.append(f"| {name} | {escape(language)} | {day:%d %b %Y} |")
        if len(rows) == 5:
            break
    if not rows:
        raise RuntimeError("No activity returned")
    return "\n".join(["| Repository | Main language | Pushed (UTC) |", "| :--- | :--- | ---: |", *rows])


def codeforces():
    with urlopen("https://codeforces.com/api/user.info?handles=hackerman15", timeout=12) as response:
        user = json.load(response)["result"][0]
    if user["handle"] != "hackerman15":
        raise ValueError("Unexpected Codeforces handle")
    rating, peak = int(user["rating"]), int(user["maxRating"])
    return (
        f"**[Codeforces](https://codeforces.com/profile/hackerman15)** · "
        f"{escape(user['rank'].title())} · {rating} rating · {peak} peak"
    )


def replace_block(document, name, content):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if document.count(start) != 1 or document.count(end) != 1 or document.index(start) > document.index(end):
        raise ValueError(f"Invalid README markers for {name}")
    return document.split(start)[0] + start + "\n" + content + "\n" + end + document.split(end)[1]


def main():
    repos = {key: repo for key, repo in repositories().items() if not repo["isArchived"]}
    cards = [app_card(repos[key]) for key in APPS if key in repos]
    if not cards:
        raise RuntimeError("Featured repositories missing; leaving README unchanged")
    document = README.read_text(encoding="utf-8")
    document = replace_block(document, "apps", "<table><tr>\n" + "\n".join(cards) + "\n</tr></table>")
    document = replace_block(document, "activity", activity(repos))
    try:
        rating = codeforces()
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        print("::warning::Codeforces unavailable; retaining the previous rating.")
    else:
        document = replace_block(document, "competitive", rating)
    month = datetime.now(timezone.utc).strftime("%B %Y")
    workflow = "https://github.com/yashashwi-s/yashashwi-s/actions/workflows/refresh.yml"
    footer = f'<sub>{link(workflow, "Automatic updates")} · GitHub &amp; Codeforces · {month}</sub>'
    README.write_text(replace_block(document, "snapshot", footer), encoding="utf-8")


if __name__ == "__main__":
    main()
