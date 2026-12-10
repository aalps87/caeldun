#!/usr/bin/env python3
"""Sobe o pack para o servidor na host (painel Pterodactyl, ex.: BlazeHosting) pela API de cliente.

  PTERO_KEY=ptlc_... python3 tools/deploy_host.py [--dry-run] [--sem-reiniciar] [--aviso SEGUNDOS]

Variáveis: PTERO_KEY (obrigatória), PTERO_URL (padrão https://painel.blazebr.com),
PTERO_SERVER (padrão 147e8315, o id que aparece na URL do painel).

O que faz:
  1. Compara /mods da host com pack/lock.json (só o que roda no servidor) + pack/cf_lock.json.
  2. Compara pack/overrides + o datapack com o último deploy (hash guardado em /.caeldun-deploy na host).
  3. Se nada mudou, para aqui. Se mudou: avisa no chat, espera, desliga o servidor,
     apaga os jars que saíram, envia os que entraram (sha512 conferido), envia overrides + datapack
     num zip e descompacta na raiz, recria world/datapacks/caeldun do zero e liga o servidor.
Só mexe em mods/*.jar, nos arquivos de pack/overrides e em world/datapacks/caeldun.
"""
import hashlib, io, json, os, sys, time, urllib.error, urllib.parse, urllib.request, uuid, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("PTERO_URL", "https://painel.blazebr.com").rstrip("/")
SERVER = os.environ.get("PTERO_SERVER", "147e8315")
KEY = os.environ.get("PTERO_KEY", "")
DRY = "--dry-run" in sys.argv
RESTART = "--sem-reiniciar" not in sys.argv
AVISO = int(sys.argv[sys.argv.index("--aviso") + 1]) if "--aviso" in sys.argv else 60
UA = "caeldun-deploy/0.1"
MARCA = "/.caeldun-deploy"
DATAPACK_DST = "world/datapacks/caeldun"


def api(method, path, body=None, raw=None, ok404=False, raiz=False):
    url = f"{URL}/api/client{path}" if raiz else f"{URL}/api/client/servers/{SERVER}{path}"
    data, ctype = None, "application/json"
    if body is not None:
        data = json.dumps(body).encode()
    elif raw is not None:
        data, ctype = raw, "text/plain"
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {KEY}", "Accept": "application/json", "Content-Type": ctype, "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            out = r.read()
    except urllib.error.HTTPError as e:
        if ok404 and e.code == 404:
            return None
        raise SystemExit(f"{method} {path}: HTTP {e.code} {e.read()[:300]!r}")
    if not out:
        return b""
    try:
        return json.loads(out)
    except ValueError:
        return out


def listar(pasta, ok404=False):
    r = api("GET", "/files/list?" + urllib.parse.urlencode({"directory": pasta}), ok404=ok404)
    return [] if r is None else [f["attributes"] for f in r["data"]]


def enviar(pasta, nome, dados):
    alvo = api("GET", "/files/upload")["attributes"]["url"]
    alvo += ("&" if "?" in alvo else "?") + urllib.parse.urlencode({"directory": pasta})
    b = uuid.uuid4().hex
    corpo = (f"--{b}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"{nome}\"\r\n"
             f"Content-Type: application/octet-stream\r\n\r\n").encode() + dados + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(alvo, data=corpo, method="POST", headers={
        "Content-Type": f"multipart/form-data; boundary={b}", "User-Agent": UA})
    urllib.request.urlopen(req, timeout=600).read()


def estado():
    return api("GET", "/resources")["attributes"]["current_state"]


def desligar(limite=180):
    """Espera o servidor fechar. Servidor com mods às vezes salva tudo e trava ao sair:
    passado o limite, força o encerramento (o mundo já foi salvo no 'stop')."""
    t = time.time()
    while time.time() - t < limite:
        if estado() == "offline":
            return
        time.sleep(5)
    print(f"o servidor não fechou em {limite}s depois do stop: forçando (kill)")
    api("POST", "/power", {"signal": "kill"})
    t = time.time()
    while time.time() - t < 60:
        if estado() == "offline":
            return
        time.sleep(3)
    raise SystemExit("o servidor não desligou nem com kill")


def baixar(m):
    req = urllib.request.Request(m["url"], headers={"User-Agent": UA})
    dados = urllib.request.urlopen(req, timeout=300).read()
    if m.get("sha512") and hashlib.sha512(dados).hexdigest() != m["sha512"]:
        raise SystemExit(f"sha512 não confere: {m['file']}")
    if m.get("size") and len(dados) != m["size"]:
        raise SystemExit(f"tamanho não confere: {m['file']}")
    return dados


# --- o que o servidor deve ter
lock = json.load(open(f"{ROOT}/pack/lock.json", encoding="utf-8"))
cf_lock = json.load(open(f"{ROOT}/pack/cf_lock.json", encoding="utf-8"))
mods = {m["file"]: m for m in lock.values() if m["server"] != "unsupported"}
mods.update({m["file"]: m for m in cf_lock.values()})

# overrides + datapack num zip só (o painel descompacta na raiz)
arquivos = []
for base, pasta_destino in ((f"{ROOT}/pack/overrides", ""), (f"{ROOT}/pack/datapack/caeldun", DATAPACK_DST + "/")):
    for d, _, nomes in os.walk(base):
        for n in nomes:
            full = os.path.join(d, n)
            arquivos.append((pasta_destino + os.path.relpath(full, base).replace(os.sep, "/"), full))
arquivos.sort()
h = hashlib.sha256()
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for rel, full in arquivos:
        dados = open(full, "rb").read()
        h.update(rel.encode() + b"\0" + hashlib.sha256(dados).digest())
        z.writestr(rel, dados)
hash_arquivos = h.hexdigest()
versao = open(f"{ROOT}/pack/version.txt").read().strip()
print(f"pack {versao}: {len(mods)} mods no servidor, {len(arquivos)} arquivos de config/datapack (hash {hash_arquivos[:12]})")

if not KEY:
    if DRY:
        print("--dry-run sem PTERO_KEY: só montei a lista local")
        sys.exit(0)
    raise SystemExit("falta PTERO_KEY")

# --- confere o acesso antes de tudo
if api("GET", "/resources", ok404=True) is None:
    vistos = api("GET", "", raiz=True).get("data", [])
    print(f"servidor '{SERVER}' não encontrado para esta chave. Servidores que ela enxerga:")
    for v in vistos:
        a = v["attributes"]
        print(f"  identifier={a['identifier']} uuid={a['uuid']} nome={a['name']!r}")
    raise SystemExit("ajuste PTERO_SERVER (variável do repositório) ou gere a chave na conta dona do servidor")

# --- o que a host tem
na_host = {f["name"] for f in listar("/mods") if f["is_file"] and f["name"].endswith(".jar")}
sair = sorted(na_host - set(mods))
entrar = sorted(set(mods) - na_host)
marca = api("GET", "/files/contents?" + urllib.parse.urlencode({"file": MARCA}), ok404=True)
marca = json.loads(marca) if isinstance(marca, (bytes, bytearray)) and marca else (marca or {})
mudou_cfg = marca.get("hash") != hash_arquivos
print("sai:", sair or "-")
print("entra:", entrar or "-")
print("config/datapack:", "mudou" if mudou_cfg else "igual")
if not (sair or entrar or mudou_cfg):
    print("nada a fazer")
    sys.exit(0)
if DRY:
    print("--dry-run: não alterei nada")
    sys.exit(0)

# baixa antes de derrubar o servidor, para a parada ser curta
novos = {f: baixar(mods[f]) for f in entrar}

agora = estado()
ligado = agora in ("running", "starting", "stopping")
print("estado do servidor:", agora)
if ligado and RESTART:
    if agora == "running" and AVISO > 0:
        api("POST", "/command", {"command": f"say Atualização do pack {versao}: o servidor reinicia em {AVISO} segundos."})
        time.sleep(AVISO)
    if agora != "stopping":
        api("POST", "/power", {"signal": "stop"})
    desligar()

if sair:
    api("POST", "/files/delete", {"root": "/mods", "files": sair})
for f, dados in novos.items():
    print(f"enviando {f} ({len(dados) // 1024} KB)")
    enviar("/mods", f, dados)
if mudou_cfg:
    pai, nome = DATAPACK_DST.rsplit("/", 1)
    if any(f["name"] == nome for f in listar("/" + pai, ok404=True)):
        api("POST", "/files/delete", {"root": "/" + pai, "files": [nome]})
    nome_zip = f"caeldun-deploy-{versao}.zip"
    enviar("/", nome_zip, buf.getvalue())
    api("POST", "/files/decompress", {"root": "/", "file": nome_zip})
    api("POST", "/files/delete", {"root": "/", "files": [nome_zip]})
api("POST", "/files/write?" + urllib.parse.urlencode({"file": MARCA}),
    raw=json.dumps({"versao": versao, "hash": hash_arquivos, "commit": os.environ.get("GITHUB_SHA", "")}).encode())

if ligado and RESTART:
    api("POST", "/power", {"signal": "start"})
    print("servidor religado")
elif ligado:
    print("arquivos enviados; reinicie o servidor para aplicar")
print("deploy concluído")
