"""Resolve pack/mods.txt no Modrinth (NeoForge 1.21.1), grava pack/lock.json,
baixa os jars para build/server/mods e gera build/caeldun-<ver>.mrpack.

  python3 tools/build.py              só resolve e grava o lock
  python3 tools/build.py --download   + baixa e monta build/server/mods
  python3 tools/build.py --mrpack     + gera o .mrpack do cliente (Prism / Modrinth App)
  python3 tools/build.py --deploy     + copia overrides e o datapack para build/server
"""
import hashlib, json, os, sys, urllib.request, urllib.parse, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "caeldun-pack-builder/0.1"}
MC, LOADER = "1.21.1", "neoforge"
def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
q = urllib.parse.urlencode({"loaders": json.dumps([LOADER]), "game_versions": json.dumps([MC])})
def best(pid):
    vs = get(f"https://api.modrinth.com/v2/project/{pid}/version?{q}")
    if not vs: raise SystemExit(f"sem versão {LOADER} {MC}: {pid}")
    rel = [v for v in vs if v["version_type"] == "release"]
    return (rel or vs)[0]
pins = {}
if os.path.exists(f"{ROOT}/pack/pins.json"):
    pins = json.load(open(f"{ROOT}/pack/pins.json"))  # slug -> version id fixo
wanted = [l.split("#")[0].strip() for l in open(f"{ROOT}/pack/mods.txt")]
wanted = [w for w in wanted if w]
# mods nossos (mods-proprios/) não estão no Modrinth: ficam no lock como estão
lock = {k: v for k, v in json.load(open(f"{ROOT}/pack/lock.json")).items() if v.get("proprio")}
queue, seen = list(wanted), set()
while queue:
    pid = queue.pop(0)
    proj = get(f"https://api.modrinth.com/v2/project/{pid}")
    if proj["id"] in seen: continue
    seen.add(proj["id"])
    v = get(f"https://api.modrinth.com/v2/version/{pins[proj['slug']]}") if proj["slug"] in pins else best(proj["id"])
    f = next((f for f in v["files"] if f["primary"]), v["files"][0])
    lock[proj["slug"]] = {"title": proj["title"], "version": v["version_number"], "type": v["version_type"],
        "client": proj["client_side"], "server": proj["server_side"], "file": f["filename"], "url": f["url"],
        "sha1": f["hashes"]["sha1"], "sha512": f["hashes"]["sha512"], "size": f["size"],
        "dep_of": None if proj["slug"] in wanted else "dependência"}
    for d in v["dependencies"]:
        if d["dependency_type"] == "required" and d.get("project_id"):
            queue.append(d["project_id"])
json.dump(lock, open(f"{ROOT}/pack/lock.json", "w"), indent=1, ensure_ascii=False)
for s, m in sorted(lock.items()):
    print(f"{s:40} {m['version']:35} {m['type']:8} cli={m['client']:11} srv={m['server']:11} {m['dep_of'] or ''}")
if "--download" in sys.argv:
    cache = f"{ROOT}/build/cache"; os.makedirs(cache, exist_ok=True)
    sm = f"{ROOT}/build/server/mods"; os.makedirs(sm, exist_ok=True)
    for f in os.listdir(sm): os.remove(f"{sm}/{f}")
    for s, m in lock.items():
        p = f"{cache}/{m['file']}"
        if not os.path.exists(p) or hashlib.sha512(open(p, "rb").read()).hexdigest() != m["sha512"]:
            data = urllib.request.urlopen(urllib.request.Request(m["url"], headers=UA), timeout=120).read()
            assert hashlib.sha512(data).hexdigest() == m["sha512"], s
            open(p, "wb").write(data)
        if m["server"] != "unsupported":
            os.link(p, f"{sm}/{m['file']}")
    print("jars do servidor em build/server/mods")

# --- mods do CurseForge (sem versão 1.21.1 no Modrinth): vão como overrides/mods no .mrpack
CF = f"{ROOT}/pack/curseforge.json"
cf_lock_path = f"{ROOT}/pack/cf_lock.json"
cf_lock = json.load(open(cf_lock_path)) if os.path.exists(cf_lock_path) else {}
if os.path.exists(CF):
    cf_api = "https://www.curseforge.com/api/v1/mods"
    for slug, c in json.load(open(CF)).items():
        if slug.startswith("_"): continue
        fs = get(f"{cf_api}/{c['project']}/files?gameVersion={MC}&pageSize=50")["data"]
        fs = [f for f in fs if "NeoForge" in f["gameVersions"] and (not c.get("file") or f["id"] == c["file"])]
        if not fs: raise SystemExit(f"sem arquivo NeoForge {MC} no CurseForge: {slug}")
        f = max(fs, key=lambda f: f["dateCreated"])
        old = cf_lock.get(slug, {})
        cf_lock[slug] = {"project": c["project"], "file_id": f["id"], "file": f["fileName"], "size": f["fileLength"],
            "url": f"https://edge.forgecdn.net/files/{f['id'] // 1000}/{f['id'] % 1000:03d}/{f['fileName']}",
            "sha512": old.get("sha512") if old.get("file_id") == f["id"] else None}
        print(f"{slug:40} {f['fileName']:50} curseforge")
    cf_lock = {k: v for k, v in cf_lock.items() if k in json.load(open(CF))}
if "--download" in sys.argv:
    for s, m in cf_lock.items():
        p = f"{cache}/{m['file']}"
        ok = os.path.exists(p) and os.path.getsize(p) == m["size"] and (
            not m["sha512"] or hashlib.sha512(open(p, "rb").read()).hexdigest() == m["sha512"])
        if not ok:
            data = urllib.request.urlopen(urllib.request.Request(m["url"], headers=UA), timeout=300).read()
            assert len(data) == m["size"], s
            if m["sha512"]: assert hashlib.sha512(data).hexdigest() == m["sha512"], s
            open(p, "wb").write(data)
        m["sha512"] = hashlib.sha512(open(p, "rb").read()).hexdigest()
        os.link(p, f"{sm}/{m['file']}")
    print("jars do CurseForge em build/server/mods")
json.dump(cf_lock, open(cf_lock_path, "w"), indent=1, ensure_ascii=False)

# --- pacotes de textura agrupados (Packed Packs): baixados do Modrinth pelo launcher em resourcepacks/<pasta>/
RP = f"{ROOT}/pack/resourcepacks.json"
rp_lock = {}
if os.path.exists(RP):
    def best_rp(slug):
        for gv in (MC, "1.21"):  # 1.21 e 1.21.1 usam o mesmo formato de pacote
            vs = get(f"https://api.modrinth.com/v2/project/{slug}/version?" + urllib.parse.urlencode(
                {"loaders": json.dumps(["minecraft"]), "game_versions": json.dumps([gv])}))
            if vs:
                rel = [v for v in vs if v["version_type"] == "release"]
                return (rel or vs)[0]
        raise SystemExit(f"sem versão de pacote de textura {MC}: {slug}")
    for folder, slugs in json.load(open(RP)).items():
        if folder.startswith("_"): continue
        rp_lock[folder] = []
        for slug in slugs:
            v = best_rp(slug)
            f = next((f for f in v["files"] if f["primary"]), v["files"][0])
            rp_lock[folder].append({"slug": slug, "version": v["version_number"], "file": f["filename"], "url": f["url"],
                "sha1": f["hashes"]["sha1"], "sha512": f["hashes"]["sha512"], "size": f["size"]})
            print(f"{folder:22} {slug:42} {v['version_number']}")
    json.dump(rp_lock, open(f"{ROOT}/pack/rp_lock.json", "w"), indent=1, ensure_ascii=False)

PACK_VERSION = open(f"{ROOT}/pack/version.txt").read().strip() if os.path.exists(f"{ROOT}/pack/version.txt") else "0.1.0"
NEOFORGE = open(f"{ROOT}/pack/neoforge-version.txt").read().split()[-1]
OVR = f"{ROOT}/pack/overrides"
ENV = {"required": "required", "optional": "optional", "unsupported": "unsupported", "unknown": "optional"}
CLIENT_OPTIONAL = {"chunky", "c2me-neoforge"}  # só faz sentido no servidor
CLIENT_FORCE = {"lithostitched"}  # Modrinth diz "só servidor", mas queremos no cliente também
if "--mrpack" in sys.argv:
    files = []
    for s, m in sorted(lock.items()):
        if m["client"] == "unsupported" and s not in CLIENT_FORCE: continue
        files.append({"path": f"mods/{m['file']}", "hashes": {"sha1": m["sha1"], "sha512": m["sha512"]},
                      # Prism importa "optional" desativado: tudo que roda nos dois lados vai como required no cliente
                      "env": {"client": "optional" if s in CLIENT_OPTIONAL else "required", "server": ENV.get(m["server"], "required")},
                      "downloads": [m["url"]], "fileSize": m["size"]})
    for folder, packs in rp_lock.items():
        for r in packs:
            files.append({"path": f"resourcepacks/{folder}/{r['file']}", "hashes": {"sha1": r["sha1"], "sha512": r["sha512"]},
                          "env": {"client": "required", "server": "unsupported"}, "downloads": [r["url"]], "fileSize": r["size"]})
    index = {"formatVersion": 1, "game": "minecraft", "versionId": PACK_VERSION, "name": "Caeldun",
             "summary": "Settlers III + Create, NeoForge 1.21.1", "files": files,
             "dependencies": {"minecraft": MC, "neoforge": NEOFORGE}}
    out = f"{ROOT}/build/caeldun-{PACK_VERSION}.mrpack"
    os.makedirs(f"{ROOT}/build", exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("modrinth.index.json", json.dumps(index, indent=1, ensure_ascii=False))
        for base, _, names in os.walk(OVR):
            for n in names:
                full = os.path.join(base, n)
                z.write(full, "overrides/" + os.path.relpath(full, OVR))
        for folder, packs in rp_lock.items():  # pasta travada (module): ativa tudo junto, na ordem da lista
            z.writestr(f"overrides/resourcepacks/{folder}/packed_packs.folderpack.json", json.dumps(
                {"module": True, "packIds": [f"file/{folder}/{r['file']}" for r in packs]}, indent=1, ensure_ascii=False))
        for s, m in cf_lock.items():
            p = f"{ROOT}/build/cache/{m['file']}"
            if not os.path.exists(p): raise SystemExit(f"falta {m['file']}: rode com --download")
            z.write(p, f"overrides/mods/{m['file']}")
    print(f"{out}: {len(files)} arquivos do Modrinth (mods + {sum(map(len, rp_lock.values()))} texturas) + {len(cf_lock)} do CurseForge")
if "--deploy" in sys.argv:
    import shutil
    srv = f"{ROOT}/build/server"
    shutil.copytree(OVR, srv, dirs_exist_ok=True)
    dp = f"{ROOT}/pack/datapack/caeldun"
    if os.path.isdir(dp):
        dst = f"{srv}/world/datapacks/caeldun"
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(dp, dst)
    print("overrides e datapack copiados para build/server")
