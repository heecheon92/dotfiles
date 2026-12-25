#!/usr/bin/env bash
# Claude Code status line: model · effort, OS and host, directory, git branch and status.
# Colors, order and glyphs follow the Starship prompt (~/.config/starship.toml).

fields=$(jq -r '.model.display_name // "", .effort.level // "", .workspace.current_dir // .cwd // ""')
{
  IFS= read -r model
  IFS= read -r effort
  IFS= read -r dir
} <<<"$fields"

# Model and effort come first so they stay visible when the line is cut off.
# Models without effort levels send no .effort.level.
line=$model
[ -n "$effort" ] && line="$line · $effort"

# Inside a repository the path starts at the repository root.
branch=
if top=$(git --no-optional-locks -C "$dir" rev-parse --show-toplevel 2>/dev/null); then
  prefix=$(git --no-optional-locks -C "$dir" rev-parse --show-prefix 2>/dev/null)
  path=${top##*/}${prefix:+/${prefix%/}}
  branch=$(git --no-optional-locks -C "$dir" symbolic-ref --quiet --short HEAD 2>/dev/null ||
    git --no-optional-locks -C "$dir" rev-parse --short HEAD 2>/dev/null)
else
  case $dir in
    "$HOME") path="~" ;;
    "$HOME"/*) path="~${dir#"$HOME"}" ;;
    *) path=$dir ;;
  esac
fi

# Keep at most the last three path components.
IFS=/ read -ra parts <<<"$path"
count=${#parts[@]}
if [ "$count" -gt 3 ]; then
  path="${parts[count-3]}/${parts[count-2]}/${parts[count-1]}"
fi

# Working tree state with Starship's default symbols. The index is left alone,
# and the Git LFS filter is switched off so that git-lfs never runs.
state=
if [ -n "$branch" ]; then
  state=$(git --no-optional-locks -c filter.lfs.process= -c filter.lfs.clean= \
    -c filter.lfs.required=false -C "$dir" status --porcelain=v2 --branch --show-stash 2>/dev/null |
    awk '
      $1 == "#" && $2 == "stash" { stashed = 1 }
      $1 == "#" && $2 == "branch.ab" { ahead = $3 + 0; behind = -($4 + 0) }
      $1 == "u" { conflicted = 1 }
      $1 == "?" { untracked = 1 }
      $1 == "2" { renamed = 1 }
      $1 == "1" || $1 == "2" {
        if ($2 ~ /D/) deleted = 1
        if ($2 ~ /^[MAT]/) staged = 1
        if ($2 ~ /^.M/) modified = 1
      }
      END {
        s = (conflicted ? "=" : "") (stashed ? "$" : "") (deleted ? "✘" : "") \
          (renamed ? "»" : "") (modified ? "!" : "") (staged ? "+" : "") (untracked ? "?" : "")
        if (ahead && behind) s = s "⇕"
        else if (ahead) s = s "⇡"
        else if (behind) s = s "⇣"
        printf "%s", s
      }')
fi

# Glyphs are read from the Starship config so both stay the same.
config=${STARSHIP_CONFIG:-$HOME/.config/starship.toml}
glyph() { [ -r "$config" ] && sed -n "$1" "$config" | head -n 1; }
os_icon=
[ "$(uname -s)" = Darwin ] && os_icon=$(glyph 's/^Macos = "\(.*\)"$/\1/p')
host_sep=$(glyph 's/^format = .*\$hostname\[\([^]]*\)\](muted).*/\1/p')
branch_sep=$(glyph 's/^format = "\[\([^]]*\)\](muted)\[\$symbol.*/\1/p')
branch_icon=$(glyph 's/^symbol = "\(.*\)"$/\1/p')
lock_icon=$(glyph 's/^read_only = "\(.*\)"$/\1/p')

blue=$'\033[38;2;88;166;255m'
purple=$'\033[38;2;188;140;255m'
muted=$'\033[38;2;110;118;129m'
text=$'\033[38;2;201;209;217m'
yellow=$'\033[38;2;227;179;65m'
reset=$'\033[0m'

printf '%s' "$line"
printf '  %s%s%s%s%s' "$blue" "$os_icon" "$text" "$(hostname -s)" "$reset"
if [ -n "$path" ]; then
  printf '%s%s%s%s%s' "$muted" "${host_sep:-  }" "$blue" "$path" "$reset"
  [ -d "$dir" ] && [ ! -w "$dir" ] && printf '%s%s%s' "$yellow" "$lock_icon" "$reset"
fi
[ -n "$branch" ] && printf '%s%s%s%s%s%s' "$muted" "${branch_sep:-  }" "$purple" "$branch_icon" "$branch" "$reset"
[ -n "$state" ] && printf ' %s%s%s' "$yellow" "$state" "$reset"
printf '\n'
