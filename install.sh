#!/bin/sh
set -eu
root="$(CDPATH='' cd -P "$(dirname "$0")" && pwd)"
python3 -c 'import sys; sys.exit(sys.version_info < (3,10))' 2>/dev/null || {
  echo 'Install Python 3.10+ first.' >&2
  exit 1
}
command -v git >/dev/null || { echo 'Install Git first.' >&2; exit 1; }
bin="$HOME/.local/bin"
target="$bin/auto-project"
mkdir -p "$bin"
if [ -L "$target" ] && [ "$(readlink "$target")" = "$root/auto-project" ]; then
  echo 'Already linked.'
elif [ -e "$target" ] || [ -L "$target" ]; then
  echo "Refusing to replace $target. Inspect it first." >&2
  exit 1
else
  ln -s "$root/auto-project" "$target"
fi
chmod u+x "$root/auto-project"
echo "Installed $target"
case ":$PATH:" in
  *":$bin:"*) echo 'Run auto-project doctor' ;;
  *) echo 'Run this now and add it to ~/.bashrc or ~/.zshrc if needed'
     echo 'export PATH="$HOME/.local/bin:$PATH"' ;;
esac
