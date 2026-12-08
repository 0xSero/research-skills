#!/usr/bin/env bash
# Answer a native file chooser (Omarchy/Hyprland + Folio as the xdg file-chooser portal) by typing an
# absolute path, for browser automation that cannot set <input type=file> (e.g. sitegeist).
# Flow: bring the browser tab to the front, CLICK the upload button with a real (trusted) click,
# then run:  pick.sh /abs/path/file
# Only types once the focused window is the chooser, so it never types into another app.
# If the chooser ignores every key (it happens occasionally, even Escape), kill its pid, re-show the
# tab, click again and re-run:  hyprctl clients -j | jq '.[]|select(.class=="folio-chooser")|.pid'
set -euo pipefail
f="$1"; [ -f "$f" ] || { echo "no such file: $f" >&2; exit 2; }
CLASS="${CHOOSER_CLASS:-folio-chooser}"
active() { hyprctl activewindow -j 2>/dev/null | python3 -c 'import sys,json; print(json.load(sys.stdin).get("class",""))' 2>/dev/null || true; }
for _ in $(seq 1 40); do [ "$(active)" = "$CLASS" ] && break; sleep 0.25; done
[ "$(active)" = "$CLASS" ] || { echo "Refusing: focused window is '$(active)', not $CLASS" >&2; exit 3; }
sleep 2.5  # let the chooser finish loading; typing earlier is what wedges it
wtype -M ctrl -k l -m ctrl; sleep 0.3
wtype "$f"; sleep 0.2
wtype -k Return; sleep 1
[ "$(active)" = "$CLASS" ] && { wtype -k Return; sleep 1; }
now="$(active)"
echo "picked $f (focus now: $now)"
[ "$now" != "$CLASS" ] || { echo "chooser still open: kill it and retry" >&2; exit 4; }
