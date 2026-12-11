@echo off
rem Atualiza o Caeldun. Coloque este arquivo DENTRO da pasta do jogo da instancia
rem (a que tem as pastas mods e config) e rode antes de jogar. Precisa do Java 21 instalado.
cd /d "%~dp0"
if not exist packwiz-installer-bootstrap.jar curl -L -o packwiz-installer-bootstrap.jar https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/v0.0.3/packwiz-installer-bootstrap.jar
java -jar packwiz-installer-bootstrap.jar -g https://raw.githubusercontent.com/aalps87/caeldun/pack/pack.toml
pause
