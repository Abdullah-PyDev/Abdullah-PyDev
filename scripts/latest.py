import json, os, re, urllib.request
from pathlib import Path

USER = "Abdullah-PyDev"
url = f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed"
headers = {"Authorization": f"Bearer {os.environ['GH_TOKEN']}"} if os.environ.get("GH_TOKEN") else {}
repos = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30))
own = [r for r in repos if not r["fork"] and r["name"] not in (USER, "Git_Classic")][:5]
rows = "\n".join(f"- [**{r['name']}**]({r['html_url']}) · {r['language'] or 'Docs'} · {r['pushed_at'][:10]}" for r in own)
p = Path("README.md")
p.write_text(re.sub(r"(<!--LATEST:START-->).*?(<!--LATEST:END-->)",
    lambda m: f"{m[1]}\n{rows}\n{m[2]}", p.read_text(), flags=re.S))
