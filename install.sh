#!/usr/bin/env bash
# Link every skill in this repo into the Claude Code skills folder
# (~/.claude/skills by default, or $CLAUDE_SKILLS_DIR). Re-run after a git pull
# only if a new skill folder was added; existing links follow the repo.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$dest"
for s in "$here"/skills/*/; do
  s="${s%/}"
  name="$(basename "$s")"
  target="$dest/$name"
  if [ -L "$target" ]; then
    rm "$target"
  elif [ -e "$target" ]; then
    echo "skip $name: $target exists and is not a symlink; move it away and re-run"
    continue
  fi
  ln -s "$s" "$target"
  echo "linked $target -> $s"
done
python3 -c "import matplotlib, numpy" 2>/dev/null \
  || echo "note: the figure scripts need matplotlib and numpy:  pip install matplotlib numpy"
