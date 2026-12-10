import json, sys, urllib.request, urllib.parse
UA = {"User-Agent": "caeldun-pack-builder/0.1"}
def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
facets = json.dumps([["versions:1.21.1"], ["categories:neoforge"], ["project_type:mod"]])
for q in sys.argv[1:]:
    url = "https://api.modrinth.com/v2/search?" + urllib.parse.urlencode({"query": q, "facets": facets, "limit": 3})
    hits = get(url)["hits"]
    print(f"## {q}: " + " | ".join(f"{h['slug']} ({h['title']}, {h['downloads']})" for h in hits))
