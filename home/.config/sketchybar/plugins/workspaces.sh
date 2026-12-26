#!/bin/bash

CONFIG_DIR="${CONFIG_DIR:-$HOME/.config/sketchybar}"
source "$CONFIG_DIR/environment.sh"

source "$CONFIG_DIR/colors.sh"

# Unmodified icon_map.sh from sketchybar-app-font v3.0.58; keep it on the same release as the
# font pinned in home.nix. Local names go in set_app_icon below.
source "$CONFIG_DIR/plugins/icon_map.sh"

# Do not use here-documents or here-strings in this file. macOS's bash 3.2 writes each one to
# a new file in /private/var/tmp. This script runs all day, and that many new files in one
# folder keep fseventsd at a full core once it falls behind.
newline=$'\n'

focused=${FOCUSED_WORKSPACE:-}
if [ -z "$focused" ]; then
  focused=$(aerospace list-workspaces --focused 2>/dev/null)
fi

workspace_list=$(aerospace list-workspaces --all 2>/dev/null)
[ -n "$workspace_list" ] || exit 0

separator=$(printf '\034')
windows=$(aerospace list-windows --all --format "%{workspace}${separator}%{app-name}" 2>/dev/null)

# Sets icon_result. macOS reports its own apps by their Korean names on a Korean system, and
# the published list lacks these.
set_app_icon() {
  case "$1" in
    "캘린더") icon_result=":calendar:" ;;
    "메모") icon_result=":notes:" ;;
    "미리 알림") icon_result=":reminders:" ;;
    "메시지") icon_result=":messages:" ;;
    "시스템 설정") icon_result=":gear:" ;;
    "미리보기") icon_result=":preview:" ;;
    "텍스트 편집기") icon_result=":textedit:" ;;
    "터미널") icon_result=":terminal:" ;;
    "활성 상태 보기") icon_result=":activity_monitor:" ;;
    "계산기") icon_result=":calculator:" ;;
    "사진") icon_result=":photos:" ;;
    "음악") icon_result=":music:" ;;
    "지도") icon_result=":maps:" ;;
    "암호") icon_result=":passwords:" ;;
    "연락처") icon_result=":contacts:" ;;
    "단축어") icon_result=":shortcuts:" ;;
    *) __icon_map "$1" ;;
  esac
}

item_exists() {
  sketchybar --query "$1" >/dev/null 2>&1
}

workspace_is_current() {
  case "$newline$workspace_list$newline" in
    *"$newline$1$newline"*) return 0 ;;
  esac
  return 1
}

refresh_workspace_bracket() {
  sketchybar --remove spaces \
             --add bracket spaces '/space\..*/' \
             --set spaces background.color="$BACKGROUND_1" \
                          background.border_color="$BACKGROUND_2" \
                          background.border_width=2 \
                          background.drawing=on
}

add_workspace_item() {
  workspace=$1
  item="space.$workspace"

  space=(
    icon="$workspace"
    icon.padding_left=10
    icon.padding_right=15
    padding_left=2
    padding_right=2
    label.padding_right=20
    icon.highlight_color=$RED
    label.font="sketchybar-app-font:Regular:16.0"
    label.background.height=26
    label.background.drawing=on
    label.background.color=$BACKGROUND_2
    label.background.corner_radius=8
    label.drawing=off
    script="$CONFIG_DIR/plugins/space.sh"
  )

  sketchybar --add item "$item" left \
             --set "$item" "${space[@]}" \
             --subscribe "$item" mouse.clicked \
             --move "$item" before separator
  topology_changed=true
}

topology_changed=false
existing_items=$(sketchybar --query bar 2>/dev/null \
  | jq -r '.items[]? | select(startswith("space."))')
while IFS= read -r item; do
  [ -n "$item" ] || continue
  workspace=${item#space.}
  case "$workspace" in
    [1-9]) continue ;;
  esac
  if ! workspace_is_current "$workspace"; then
    sketchybar --remove "$item"
    topology_changed=true
  fi
done < <(printf '%s\n' "$existing_items")

window_workspaces=()
window_apps=()
while IFS="$separator" read -r window_workspace app; do
  window_workspaces+=("$window_workspace")
  window_apps+=("$app")
done < <(printf '%s\n' "$windows")

args=()
while IFS= read -r workspace; do
  [ -n "$workspace" ] || continue

  occupied=false
  icon_strip=" "
  for i in "${!window_workspaces[@]}"; do
    [ "${window_workspaces[$i]}" = "$workspace" ] || continue
    occupied=true
    app=${window_apps[$i]}
    [ -n "$app" ] || continue
    set_app_icon "$app"
    icon_strip="$icon_strip $icon_result"
  done

  case "$workspace" in
    [1-9]) drawing=on ;;
    *)
      if [ "$workspace" = "$focused" ] || [ "$occupied" = true ]; then
        drawing=on
      else
        drawing=off
      fi
      ;;
  esac

  item="space.$workspace"
  if [ "$drawing" = on ] && ! item_exists "$item"; then
    add_workspace_item "$workspace"
  fi

  if item_exists "$item"; then
    if [ "$occupied" = true ]; then
      label_drawing=on
    else
      label_drawing=off
    fi

    if [ "$workspace" = "$focused" ]; then
      selected=true
      label_width=0
    else
      selected=false
      label_width=dynamic
    fi

    args+=(--set "$item"
      drawing="$drawing"
      icon.highlight="$selected"
      label="$icon_strip"
      label.drawing="$label_drawing"
      label.width="$label_width")
  fi
done < <(printf '%s\n' "$workspace_list")

[ "${#args[@]}" -gt 0 ] && sketchybar --animate tanh 20 "${args[@]}"

[ "$topology_changed" = false ] || refresh_workspace_bracket
