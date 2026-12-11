#!/bin/sh
# Compila sem Gradle, contra as libs da instância NeoForge 21.1.268 do Prism e o jar do Encumbered.
# Uso: ./build.sh <libraries do Prism> <jar do encumbered>   -> ../caeldun-mochila-<versão>.jar
set -e
L=$1; ENC=$2; JDK=${JDK:-/usr/lib/jvm/java-21-openjdk/bin}
cd "$(dirname "$0")"
V=$(sed -n 's/^version = "\(.*\)"/\1/p' res/META-INF/neoforge.mods.toml)
CP=$(find "$L/net/neoforged/neoforge/21.1.268" "$L/net/neoforged/fancymodloader/loader" "$L/net/fabricmc/sponge-mixin/0.17.5+mixin.0.8.7" \
  "$L/net/minecraft/client" "$L/com/mojang/datafixerupper" "$L/com/mojang/brigadier" -name '*.jar' ! -name '*installer*' ! -name '*-slim.jar' ! -name '*-extra.jar' | tr '\n' ':')$ENC
rm -rf out && mkdir out
"$JDK/javac" --release 21 -nowarn -proc:none -cp "$CP" -d out $(find src -name '*.java')
cp -r res/. out/
(cd out && "$JDK/jar" --create --file "../../caeldun-mochila-$V.jar" --date 2026-01-01T00:00:00Z .)
rm -rf out
echo "../caeldun-mochila-$V.jar"
