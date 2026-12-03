#!/usr/bin/env bash
# Prepare the CLI for the current user and print a path usable by the next Agent shell.
set -eu

verify_bl() {
  local executable="$1" version help
  executable="$(cd -- "$(dirname -- "$executable")" && pwd -P)/$(basename -- "$executable")"
  if ! version=$("$executable" --version) || [[ -z "$version" ]]; then
    printf '无法验证 %s --version\n' "$executable" >&2
    return 1
  fi
  if ! help=$("$executable" finetune --help 2>&1) || [[ "$help" != *finetune* ]]; then
    printf '无法验证 %s finetune --help\n%s\n' "$executable" "$help" >&2
    return 1
  fi
  printf 'bl_path=%s\nbl_version=%s\nbl finetune --help: OK\n' "$executable" "$version"
}

cli_prefix="$HOME/.local/share/bailian-ft/cli"
binary_dir="${BAILIAN_BIN_DIR:-$HOME/.local/bin}"
for candidate in "$(type -P bl || true)" "$cli_prefix/bin/bl" "$binary_dir/bl" "$HOME/.local/bin/bl"; do
  if [[ -e "$candidate" || -L "$candidate" ]]; then
    verify_bl "$candidate"
    exit 0
  fi
done

has_npm=false
if command -v node >/dev/null && command -v npm >/dev/null && npm --version >/dev/null 2>&1; then
  has_npm=true
  if npm_prefix=$(npm prefix --global) && [[ "$npm_prefix" == /* ]]; then
    if [[ -e "$npm_prefix/bin/bl" || -L "$npm_prefix/bin/bl" ]]; then
      verify_bl "$npm_prefix/bin/bl"
      exit 0
    fi
  fi
fi

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
if [[ "$has_npm" == true ]]; then
  if npm install --global --prefix "$cli_prefix" --engine-strict --ignore-scripts bailian-cli@latest 2>"$scratch/npm.err"; then
    verify_bl "$cli_prefix/bin/bl"
    exit 0
  else
    status=$?
    cat "$scratch/npm.err" >&2
    # Only an incompatible runtime calls for a different distribution.
    if ! grep -Eq 'code EBADENGINE([[:space:]]|$)' "$scratch/npm.err"; then
      exit "$status"
    fi
  fi
fi

curl -fsSL https://bailian.aliyun.com/cli/install.sh -o "$scratch/install.sh"
BAILIAN_SKIP_SKILL_INIT=1 bash "$scratch/install.sh"
verify_bl "$binary_dir/bl"
