#!/bin/zsh
# 拷 template 到任务工作目录并替换包名 / Composition id。
# 可移植约定：只用 POSIX/zsh 共有的语法，且包名替换走占位符，便于静态扫描器完整解析。
set -u
DEST=""; NAME=""; ID=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dest) DEST=$2; shift 2;;
    --name) NAME=$2; shift 2;;
    --id) ID=$2; shift 2;;
    *) echo "unknown arg: $1"; exit 2;;
  esac
done
[[ -n $DEST && -n $NAME && -n $ID ]] || {
  echo "usage: scaffold.sh --dest <dir> --name <pkg-name> --id <CompositionId>"
  exit 2
}
[[ $NAME =~ ^[a-z0-9@/._-]+$ ]] || { echo "invalid pkg name: $NAME"; exit 2; }
[[ $ID =~ ^[A-Za-z][A-Za-z0-9]*$ ]] || { echo "invalid composition id: $ID"; exit 2; }
# Resolve the skill root without zsh-only parameter expansion (${0:A:h:h}
# is valid zsh but unparsable by POSIX shell analysers such as Semgrep).
SCRIPT_PATH="$0"
SCRIPT_DIR="$(cd "${SCRIPT_PATH%/*}" && pwd)"
SKILL_ROOT="$(dirname "$SCRIPT_DIR")"
TEMPLATE="$SKILL_ROOT/template"
[[ -d $TEMPLATE ]] || { echo "template missing: $TEMPLATE"; exit 1; }
[[ -e $DEST/package.json ]] && { echo "dest already a project: $DEST"; exit 1; }
mkdir -p "$DEST"
cp -R "$TEMPLATE/." "$DEST/"
# Replace the placeholders with a fixed delimiter so any package name,
# including a scoped one such as @team/name, is substituted literally.
BEV_PKG="$NAME" BEV_ID="$ID" perl -pi -e 'BEGIN{$P=$ENV{BEV_PKG}; $I=$ENV{BEV_ID}} s{\Q__PROJECT_NAME__\E}{$P}g; s{\Q__COMPOSITION_ID__\E}{$I}g;' "$DEST/package.json"
BEV_ID="$ID" perl -pi -e 'BEGIN{$I=$ENV{BEV_ID}} s{\Q__COMPOSITION_ID__\E}{$I}g;' "$DEST/src/Root.tsx"
mkdir -p "$DEST/public/audio" "$DEST/out"
echo "scaffolded: $DEST"
echo "next: cd $DEST && pnpm install"
echo "then: notes.md -> script.md(G1) -> lines.json/voices.json -> synth -> build -> render"
