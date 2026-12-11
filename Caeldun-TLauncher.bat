@echo off
setlocal
title Caeldun - atualizando
rem Rode este arquivo antes de jogar (pode deixar na area de trabalho).
rem Ele instala/atualiza o Caeldun em %APPDATA%\.minecraft. No TLauncher, escolha a versao neoforge-21.1.268.
set "MC=%APPDATA%\.minecraft"
set "NEO=21.1.268"
set "JAVA=%MC%\caeldun-java\bin\java.exe"
if not exist "%MC%" mkdir "%MC%"
cd /d "%MC%" || goto erro

if not exist "%JAVA%" (
  echo Baixando o Java 21, so na primeira vez...
  curl -fL -o "%TEMP%\caeldun-jre.zip" "https://api.adoptium.net/v3/binary/latest/21/ga/windows/x64/jre/hotspot/normal/eclipse" || goto erro
  if exist caeldun-java-tmp rmdir /s /q caeldun-java-tmp
  mkdir caeldun-java-tmp
  tar -xf "%TEMP%\caeldun-jre.zip" -C caeldun-java-tmp || goto erro
  for /d %%D in (caeldun-java-tmp\*) do move "%%D" caeldun-java >nul
  rmdir /s /q caeldun-java-tmp
  del "%TEMP%\caeldun-jre.zip"
)
if not exist "%JAVA%" goto erro

if not exist "versions\neoforge-%NEO%\neoforge-%NEO%.json" (
  echo Instalando o NeoForge %NEO%, so na primeira vez...
  if not exist launcher_profiles.json echo {"profiles":{}}> launcher_profiles.json
  curl -fL -o "%TEMP%\neoforge-installer.jar" "https://maven.neoforged.net/releases/net/neoforged/neoforge/%NEO%/neoforge-%NEO%-installer.jar" || goto erro
  "%JAVA%" -jar "%TEMP%\neoforge-installer.jar" --install-client "%MC%" || goto erro
  del "%TEMP%\neoforge-installer.jar"
)

rem Primeira vez: tira da frente mods de outros modpacks, para nao misturar.
if not exist packwiz.json if exist mods\*.jar (
  echo Guardando os mods antigos em mods-antigos...
  if not exist mods-antigos mkdir mods-antigos
  move /y mods\*.jar mods-antigos\ >nul
)

if not exist packwiz-installer-bootstrap.jar curl -fL -o packwiz-installer-bootstrap.jar https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/v0.0.3/packwiz-installer-bootstrap.jar || goto erro
echo Atualizando o modpack...
"%JAVA%" -jar packwiz-installer-bootstrap.jar -g https://raw.githubusercontent.com/aalps87/caeldun/pack/pack.toml || goto erro

echo.
echo Pronto! No TLauncher escolha a versao neoforge-%NEO% e clique em Jogar.
timeout /t 8
exit /b 0

:erro
echo.
echo Deu erro. Tire um print desta janela e mande no grupo.
pause
exit /b 1
