#!/bin/bash
# tools/shots.sh SCRIPT : runs the client under Xvfb in a flat world (run/world from a server run) and plays a ShotTest script; pictures land in run/shots
cd "$(dirname "$0")/.." || exit 1
export JAVA_HOME=${JAVA_HOME:-/usr/lib/jvm/java-17-openjdk-amd64} L4D_SHOT=$(realpath "$1") LIBGL_ALWAYS_SOFTWARE=1 DISPLAY=:97
rm -rf run/saves/shot run/shots; mkdir -p run/saves; cp -r run/world run/saves/shot; rm -rf run/saves/shot/entities run/saves/shot/session.lock
[ -f run/options.txt ] || printf 'onboardAccessibility:false\ntutorialStep:none\nrenderDistance:5\nsimulationDistance:5\nmaxFps:60\nskipMultiplayerWarning:true\nsoundCategory_master:0.0\nnarrator:0\nguiScale:2\nfov:0.0\n' > run/options.txt
Xvfb :97 -screen 0 1280x720x24 & X=$!
timeout "${T:-420}" ./gradlew runClient --offline 2>&1; kill $X
