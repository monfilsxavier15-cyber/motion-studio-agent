#!/usr/bin/env bash
# Diagnostic du studio. `--hook` : sortie compacte pour le hook SessionStart (toujours exit 0).
# Sans option : rapport complet, exit 1 si un prérequis bloquant manque.
set -u
cd "$(dirname "$0")/.." || exit 0
MODE="${1:-}"
fails=0; warns=(); lines=()

ver_ge() { [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -1)" = "$2" ]; }
need() {  # nom, commande de version, version min, bloquant(1/0), indice
  local name="$1" v
  v="$(eval "$2" 2>/dev/null | head -1)"
  if [ -z "$v" ]; then
    if [ "$4" = 1 ]; then fails=$((fails+1)); lines+=("✗ $name absent — $5"); else warns+=("$name absent — $5"); fi
  elif [ -n "$3" ] && ! ver_ge "$v" "$3"; then
    if [ "$4" = 1 ]; then fails=$((fails+1)); lines+=("✗ $name $v < $3 — $5"); else warns+=("$name $v < $3 — $5"); fi
  else lines+=("✓ $name $v"); fi
}

need node    "node -v | tr -d v"                                     22    1 "requis par Remotion, HyperFrames, Hallmark (Node ≥ 22)"
need python3 "python3 -c 'import sys;print(\"%d.%d\"%sys.version_info[:2])'" 3.10 1 "requis par ffmpeg-skill et les scripts du studio"
need ffmpeg  "ffmpeg -version | sed -n 's/^ffmpeg version \([0-9.]*\).*/\1/p'" 6.1 1 "requis pour le montage et la QA"
need ffprobe "ffprobe -version | sed -n 's/^ffprobe version \([0-9.]*\).*/\1/p'" 6.1 1 "livré avec ffmpeg"
need git     "git --version | awk '{print \$3}'"                     ""    1 "requis pour la synchro des skills"
CHROME=""
for c in /opt/pw-browsers/chromium /opt/pw-browsers/chromium-*/chrome-linux/chrome "$(command -v chromium 2>/dev/null)" "$(command -v google-chrome 2>/dev/null)" "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; do
  [ -n "$c" ] && [ -e "$c" ] && { CHROME="$c"; break; }
done
[ -n "$CHROME" ] && lines+=("✓ chrome/chromium") || warns+=("Chrome/Chromium introuvable — rendu HyperFrames/Remotion le téléchargera au premier rendu")
command -v whisper >/dev/null 2>&1 || command -v whisper-cli >/dev/null 2>&1 || python3 -c 'import faster_whisper' 2>/dev/null \
  && lines+=("✓ moteur de transcription") || warns+=("aucun moteur Whisper — sous-titres auto indisponibles (pip install faster-whisper)")

skills_total=$(find .claude/skills -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
if python3 scripts/sync_skills.py --check >/dev/null 2>&1; then lines+=("✓ $skills_total skills (conformes au lock)")
else warns+=("skills non conformes au lock — python3 scripts/sync_skills.py --check pour le détail"); fi
if python3 scripts/build_tokens.py --check >/dev/null 2>&1; then lines+=("✓ design system généré à jour")
else warns+=("design system périmé — lancer python3 scripts/build_tokens.py"); fi
ds_status=$(python3 - <<'PY' 2>/dev/null
import json, pathlib
cfg = json.load(open("studio.config.json")).get("brands", {})
out = []
for d in sorted(pathlib.Path("design-system/brands").iterdir()):
    if (d / "tokens.json").is_file():
        m = json.load(open(d / "tokens.json"))["meta"]
        b = cfg.get(d.name, {})
        rem = "" if b.get("remotion_allowed", True) else ", Remotion bloqué"
        out.append(f"{d.name}={m['status']} (moteur {b.get('default_engine', '?')}{rem})")
print(" · ".join(out))
PY
)
case "$ds_status" in *placeholder*|*draft*) warns+=("charte(s) PROVISOIRE(S) ou BROUILLON — à faire valider avant une livraison (/charte)");; esac
active=$(ls -d projects/*/ 2>/dev/null | wc -l | tr -d ' ')

if [ "$MODE" = "--hook" ]; then
  echo "[studio] prêt · $skills_total skills · chartes : ${ds_status:-?} · $active projet(s) dans projects/"
  [ $fails -gt 0 ] && printf '[studio] BLOQUANT : %s\n' "${lines[@]}" | grep '✗'
  for w in "${warns[@]+"${warns[@]}"}"; do echo "[studio] ⚠ $w"; done
  exit 0
fi
echo "== Studio doctor =="; printf '%s\n' "${lines[@]}"
for w in "${warns[@]+"${warns[@]}"}"; do echo "! $w"; done
echo "Chartes : ${ds_status:-?} · Projets : $active"
[ $fails -eq 0 ] && echo "Prêt." || echo "$fails prérequis bloquant(s)."
exit $([ $fails -eq 0 ] && echo 0 || echo 1)
