"""Fetch everything dynamic from the GitHub GraphQL API (or return demo data)."""
import datetime as dt
import random
import requests

QUERY = """
query($login:String!){
  user(login:$login){
    name
    followers{ totalCount }
    repositories(ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){ totalCount }
    contributionsCollection{
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      restrictedContributionsCount
      contributionCalendar{
        totalContributions
        weeks{ contributionDays{ date contributionCount weekday } }
      }
    }
    pinnedItems(first:6, types:REPOSITORY){
      nodes{ ... on Repository{
        name description url stargazerCount forkCount pushedAt
        primaryLanguage{ name color }
      }}
    }
    repos: repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC,
                        orderBy:{field:PUSHED_AT, direction:DESC}){
      nodes{
        name description url stargazerCount forkCount pushedAt
        primaryLanguage{ name color }
        languages(first:8, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name } } }
      }
    }
  }
}
"""


def _streaks(days):
    counts = [d["count"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today may not have contributions yet
        i -= 1
    while i >= 0 and counts[i]:
        cur += 1
        i -= 1
    return cur, longest


def _shape(user):
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [
        {"date": d["date"], "count": d["contributionCount"], "weekday": d["weekday"]}
        for w in cal["weeks"] for d in w["contributionDays"]
    ]
    cur, longest = _streaks(days)
    repos = user["repos"]["nodes"]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    return {
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "repos": user["repositories"]["totalCount"],
        "total_contrib": cal["totalContributions"],
        "days": days,
        "streak": cur,
        "longest": longest,
        "languages": [(n, round(v * 100 / total, 1)) for n, v in top],
        "pinned": user["pinnedItems"]["nodes"],
        "recent": repos,
    }


def fetch(login, token):
    r = requests.post(
        "https://api.github.com/graphql",
        json={"query": QUERY, "variables": {"login": login}},
        headers={"Authorization": f"Bearer {token}"},
        timeout=30,
    )
    r.raise_for_status()
    js = r.json()
    if "errors" in js:
        raise RuntimeError(js["errors"])
    return _shape(js["data"]["user"])


def demo():
    rnd = random.Random(3)
    start = dt.date.today() - dt.timedelta(days=364)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)  # back to Sunday
    days, d = [], start
    while d <= dt.date.today():
        c = 0 if rnd.random() < 0.45 else rnd.choice([1, 1, 2, 3, 5, 8, 12])
        days.append({"date": d.isoformat(), "count": c, "weekday": (d.weekday() + 1) % 7})
        d += dt.timedelta(days=1)
    cur, longest = _streaks(days)
    repo = lambda n, desc, lang, s: {
        "name": n, "description": desc, "url": f"https://github.com/demo/{n}",
        "stargazerCount": s, "forkCount": s // 3, "primaryLanguage": {"name": lang, "color": "#fff"},
    }
    recent = [
        repo("rubik-solver", "Solves a 3x3 Rubik's cube step by step and animates every move.", "Python", 12),
        repo("hackathon-starter", "Starter kit for weekend hackathons: auth, API and a tiny UI.", "JavaScript", 5),
    ]
    return {
        "commits": 412, "prs": 18, "issues": 7, "stars": 17, "repos": 6,
        "total_contrib": sum(x["count"] for x in days), "days": days,
        "streak": cur, "longest": longest,
        "languages": [("Python", 54.2), ("JavaScript", 27.5), ("HTML", 11.3), ("C++", 5.0), ("CSS", 2.0)],
        "pinned": recent, "recent": recent,
    }


def empty():
    return {
        "commits": 0, "prs": 0, "issues": 0, "stars": 0, "repos": 0, "total_contrib": 0,
        "days": [], "streak": 0, "longest": 0, "languages": [], "pinned": [], "recent": [],
    }
