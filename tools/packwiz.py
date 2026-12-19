#!/usr/bin/env python3
"""Gera o pack no formato packwiz a partir dos lock files (o mesmo conteúdo do .mrpack).

  python3 tools/packwiz.py [--url URL_BASE] [--bootstrap packwiz-installer-bootstrap.jar]

Saída em build/packwiz/:
  pack.toml, index.toml, mods/*.pw.toml, resourcepacks/..., config/, kubejs/  -> o que o jogo instala
  Caeldun-Prism.zip  -> instância pronta para importar no Prism (precisa de --url e --bootstrap)
  atualizar.bat / atualizar.sh -> para quem usa outro launcher

Quem joga aponta o packwiz-installer para URL_BASE/pack.toml. No GitHub, o workflow
.github/workflows/pack.yml roda isto a cada push e publica build/packwiz/ na branch `pack`.
"""
import hashlib, json, os, re, shutil, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/build/packwiz"
MC = "1.21.1"
# iguais ao build.py
CLIENT_OPTIONAL = {"chunky", "c2me-neoforge"}       # só faz sentido no servidor
CLIENT_FORCE = {"lithostitched"}   # Modrinth diz "só servidor", mas queremos no cliente também


def arg(nome):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else None


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def q(s):  # string TOML
    return json.dumps(s, ensure_ascii=False)


def slug_arquivo(s):
    return re.sub(r"[^a-z0-9._-]+", "-", s.lower()).strip("-")


lock = json.load(open(f"{ROOT}/pack/lock.json"))
cf_lock = json.load(open(f"{ROOT}/pack/cf_lock.json"))
rp_lock = json.load(open(f"{ROOT}/pack/rp_lock.json")) if os.path.exists(f"{ROOT}/pack/rp_lock.json") else {}
PACK_VERSION = open(f"{ROOT}/pack/version.txt").read().strip()
NEOFORGE = open(f"{ROOT}/pack/neoforge-version.txt").read().split()[-1]

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
arquivos = {}  # caminho relativo -> (bytes, metafile)


def metafile(caminho, nome, filename, side, url, sha512, update=None):
    t = [f"name = {q(nome)}", f"filename = {q(filename)}", f"side = {q(side)}", "",
         "[download]", f"url = {q(url)}", 'hash-format = "sha512"', f"hash = {q(sha512)}"]
    if update:
        t += ["", f"[update.{update[0]}]"] + [f"{k} = {v}" for k, v in update[1].items()]
    arquivos[caminho] = ("\n".join(t) + "\n").encode(), True


# --- mods do Modrinth
for s, m in sorted(lock.items()):
    if m["client"] == "unsupported" and s not in CLIENT_FORCE:
        side = "server"
    elif m["server"] == "unsupported":
        side = "client"
    elif s in CLIENT_OPTIONAL:
        side = "server"
    else:
        side = "both"
    ids = re.search(r"/data/([^/]+)/versions/([^/]+)/", m["url"])
    upd = ("modrinth", {"mod-id": q(ids.group(1)), "version": q(ids.group(2))}) if ids else None
    metafile(f"mods/{s}.pw.toml", m["title"], m["file"], side, m["url"], m["sha512"], upd)

# --- mods do CurseForge: link direto do CDN (não precisa de chave de API)
for s, m in sorted(cf_lock.items()):
    metafile(f"mods/{s}.pw.toml", s, m["file"], "both", m["url"], m["sha512"],
             ("curseforge", {"project-id": m["project"], "file-id": m["file_id"]}))

# --- pacotes de textura agrupados (Packed Packs)
for folder, packs in rp_lock.items():
    pasta = f"resourcepacks/{folder}"
    for r in packs:
        metafile(f"{pasta}/{slug_arquivo(r['slug'])}.pw.toml", r["slug"], r["file"], "client", r["url"], r["sha512"])
    arquivos[f"{pasta}/packed_packs.folderpack.json"] = (json.dumps(
        {"module": True, "packIds": [f"file/{folder}/{r['file']}" for r in packs]}, indent=1, ensure_ascii=False).encode(), False)

# --- configs e scripts (pack/overrides)
OVR = f"{ROOT}/pack/overrides"
for base, _, nomes in os.walk(OVR):
    for n in nomes:
        full = os.path.join(base, n)
        arquivos[os.path.relpath(full, OVR).replace(os.sep, "/")] = (open(full, "rb").read(), False)

# --- grava tudo + index.toml + pack.toml
idx = ['hash-format = "sha256"', ""]
for caminho in sorted(arquivos):
    dados, meta = arquivos[caminho]
    dst = os.path.join(OUT, caminho)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write(dados)
    idx += ["[[files]]", f"file = {q(caminho)}", f"hash = {q(sha256(dados))}"] + (["metafile = true"] if meta else []) + [""]
index = "\n".join(idx).encode()
open(f"{OUT}/index.toml", "wb").write(index)
open(f"{OUT}/pack.toml", "w").write("\n".join([
    'name = "Caeldun"', f"version = {q(PACK_VERSION)}", 'pack-format = "packwiz:1.1.0"', "",
    "[index]", 'file = "index.toml"', 'hash-format = "sha256"', f"hash = {q(sha256(index))}", "",
    "[versions]", f"minecraft = {q(MC)}", f"neoforge = {q(NEOFORGE)}", ""]))
n_meta = sum(1 for d, m in arquivos.values() if m)
print(f"{OUT}: versão {PACK_VERSION}, {n_meta} downloads (mods + texturas), {len(arquivos) - n_meta} arquivos de config/scripts")

# --- instância do Prism e scripts para outros launchers
url = arg("--url")
if url:
    url = url.rstrip("/") + "/pack.toml"
    boot = arg("--bootstrap")
    if boot:
        with zipfile.ZipFile(f"{OUT}/Caeldun-Prism.zip", "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("Caeldun/instance.cfg", "\n".join([
                "InstanceType=OneSix", "name=Caeldun", "iconKey=default",
                "OverrideCommands=true",
                f'PreLaunchCommand="$INST_JAVA" -jar packwiz-installer-bootstrap.jar {url}',
                "OverrideMemory=true", "MinMemAlloc=2048", "MaxMemAlloc=6144", ""]))
            z.writestr("Caeldun/mmc-pack.json", json.dumps({"formatVersion": 1, "components": [
                {"uid": "net.minecraft", "version": MC, "important": True},
                {"uid": "net.neoforged", "version": NEOFORGE}]}, indent=1))
            z.write(boot, "Caeldun/.minecraft/packwiz-installer-bootstrap.jar")
        print(f"{OUT}/Caeldun-Prism.zip")
    boot_url = "https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/v0.0.3/packwiz-installer-bootstrap.jar"
    open(f"{OUT}/atualizar.bat", "w", newline="\r\n").write(f"""@echo off
rem Atualiza o Caeldun. Coloque este arquivo DENTRO da pasta do jogo da instancia
rem (a que tem as pastas mods e config) e rode antes de jogar. Precisa do Java 21 instalado.
cd /d "%~dp0"
if not exist packwiz-installer-bootstrap.jar curl -L -o packwiz-installer-bootstrap.jar {boot_url}
java -jar packwiz-installer-bootstrap.jar -g {url}
pause
""")
    open(f"{OUT}/atualizar.sh", "w").write(f"""#!/bin/sh
# Atualiza o Caeldun. Coloque este arquivo DENTRO da pasta do jogo da instância
# (a que tem as pastas mods e config) e rode antes de jogar. Precisa do Java 21.
cd "$(dirname "$0")" || exit 1
[ -f packwiz-installer-bootstrap.jar ] || curl -L -o packwiz-installer-bootstrap.jar {boot_url}
exec java -jar packwiz-installer-bootstrap.jar -g {url}
""")
    os.chmod(f"{OUT}/atualizar.sh", 0o755)
    # TLauncher (ou o launcher oficial): instala tudo na .minecraft padrão. Na primeira vez baixa um Java 21
    # portátil e instala o NeoForge; depois só atualiza o pack. Texto sem acento por causa do cmd.
    open(f"{OUT}/Caeldun-TLauncher.bat", "w", newline="\r\n").write(f"""@echo off
setlocal
title Caeldun - atualizando
rem Rode este arquivo antes de jogar (pode deixar na area de trabalho).
rem Ele instala/atualiza o Caeldun em %APPDATA%\\.minecraft. No TLauncher, escolha a versao neoforge-{NEOFORGE}.
set "MC=%APPDATA%\\.minecraft"
set "NEO={NEOFORGE}"
set "JAVA=%MC%\\caeldun-java\\bin\\java.exe"
if not exist "%MC%" mkdir "%MC%"
cd /d "%MC%" || goto erro

if not exist "%JAVA%" (
  echo Baixando o Java 21, so na primeira vez...
  curl -fL -o "%TEMP%\\caeldun-jre.zip" "https://api.adoptium.net/v3/binary/latest/21/ga/windows/x64/jre/hotspot/normal/eclipse" || goto erro
  if exist caeldun-java-tmp rmdir /s /q caeldun-java-tmp
  mkdir caeldun-java-tmp
  tar -xf "%TEMP%\\caeldun-jre.zip" -C caeldun-java-tmp || goto erro
  for /d %%D in (caeldun-java-tmp\\*) do move "%%D" caeldun-java >nul
  rmdir /s /q caeldun-java-tmp
  del "%TEMP%\\caeldun-jre.zip"
)
if not exist "%JAVA%" goto erro

if not exist "versions\\neoforge-%NEO%\\neoforge-%NEO%.json" (
  echo Instalando o NeoForge %NEO%, so na primeira vez...
  if not exist launcher_profiles.json echo {{"profiles":{{}}}}> launcher_profiles.json
  curl -fL -o "%TEMP%\\neoforge-installer.jar" "https://maven.neoforged.net/releases/net/neoforged/neoforge/%NEO%/neoforge-%NEO%-installer.jar" || goto erro
  "%JAVA%" -jar "%TEMP%\\neoforge-installer.jar" --install-client "%MC%" || goto erro
  del "%TEMP%\\neoforge-installer.jar"
)

rem Primeira vez: tira da frente mods de outros modpacks, para nao misturar.
if not exist packwiz.json if exist mods\\*.jar (
  echo Guardando os mods antigos em mods-antigos...
  if not exist mods-antigos mkdir mods-antigos
  move /y mods\\*.jar mods-antigos\\ >nul
)

if not exist packwiz-installer-bootstrap.jar curl -fL -o packwiz-installer-bootstrap.jar {boot_url} || goto erro
echo Atualizando o modpack...
"%JAVA%" -jar packwiz-installer-bootstrap.jar -g {url} || goto erro

echo.
echo Pronto! No TLauncher escolha a versao neoforge-%NEO% e clique em Jogar.
timeout /t 8
exit /b 0

:erro
echo.
echo Deu erro. Tire um print desta janela e mande no grupo.
pause
exit /b 1
""")
