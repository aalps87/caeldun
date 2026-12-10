import json, sys, urllib.request, urllib.parse
UA = {"User-Agent": "caeldun-pack-builder/0.1"}
def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
q = urllib.parse.urlencode({"loaders": json.dumps(["neoforge"]), "game_versions": json.dumps(["1.21.1"])})
out = {}
for slug in sys.argv[1:]:
    try:
        vs = get(f"https://api.modrinth.com/v2/project/{slug}/version?{q}")
    except Exception as e:
        print(f"{slug}: ERRO {e}"); continue
    if not vs:
        print(f"{slug}: SEM versão neoforge 1.21.1"); continue
    rel = [v for v in vs if v["version_type"] == "release"] or vs
    v = rel[0]
    deps = [d["project_id"] for d in v["dependencies"] if d["dependency_type"] == "required"]
    f = next((f for f in v["files"] if f["primary"]), v["files"][0])
    print(f"{slug}: {v['version_number']} ({v['date_published'][:10]}, {v['version_type']}) deps={deps}")
    out[slug] = {"version": v["version_number"], "id": v["id"], "file": f["filename"], "url": f["url"], "sha512": f["hashes"]["sha512"], "deps": deps}
json.dump(out, open("tools/resolved.json", "w"), indent=1)
