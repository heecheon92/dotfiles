# Resume Claude Code and Codex sessions after `tern-refresh` restarts the Tern
# daemon. Tern retypes a restored pane's original command line (often plain
# `claude` or `codex`), which would start a new session; tern-refresh leaves a
# one-shot marker per pane with the session id these wrappers resume instead.
# This file only defines functions: markers are read when a command runs.
# The argument rules are mirrored by wrapper_args in home/bin/tern-refresh.py.

typeset -gi AGENT_RESUME_MAX_AGE=21600

# Sets reply=(agent session_id cwd created_at) from a tern-refresh marker.
_agent_resume_read() {
  emulate -L zsh
  local content agent id cwd created
  reply=()
  [[ -f $1 && -r $1 ]] || return 1
  { IFS= read -r -d '' content <"$1" } 2>/dev/null
  [[ $content =~ '"agent": *"([a-z]+)"' ]] && agent=$match[1]
  [[ $content =~ '"session_id": *"([A-Za-z0-9][A-Za-z0-9._:-]*)"' ]] && id=$match[1]
  [[ $content =~ '"cwd": *"([^"\\]*)"' ]] && cwd=$match[1]
  [[ $content =~ '"created_at": *([0-9]+)' ]] && created=$match[1]
  [[ -n $agent && -n $id && -n $cwd && -n $created ]] || return 1
  reply=($agent $id $cwd $created)
}

# Takes the marker for agent $1 in this pane: the pane's own marker, or else
# the only fresh marker for that agent whose directory is $PWD (in case the
# restored pane got a new id). Consumes it and sets REPLY to its session id.
_agent_resume_take() {
  emulate -L zsh
  local agent=$1 dir=${XDG_STATE_HOME:-$HOME/.local/state}/tern-refresh/pending
  local marker chosen= id=
  local -a found
  REPLY=
  [[ -n ${TERN_PANE:-} && -d $dir ]] || return 1
  zmodload -F zsh/datetime p:EPOCHSECONDS 2>/dev/null || return 1
  if _agent_resume_read $dir/$TERN_PANE.json && [[ $reply[1] == $agent ]] \
      && (( EPOCHSECONDS - reply[4] < AGENT_RESUME_MAX_AGE )); then
    chosen=$dir/$TERN_PANE.json id=$reply[2]
  else
    for marker in $dir/*.json(N); do
      _agent_resume_read $marker || continue
      [[ $reply[1] == $agent && ( $reply[3] == $PWD || $reply[3] == ${PWD:A} ) ]] || continue
      (( EPOCHSECONDS - reply[4] < AGENT_RESUME_MAX_AGE )) || continue
      found+=($marker)
      id=$reply[2]
    done
    (( $#found == 1 )) || return 1
    chosen=$found[1]
  fi
  zmodload -F zsh/files b:zf_rm 2>/dev/null && zf_rm -f -- $chosen 2>/dev/null
  [[ ! -e $chosen ]] || return 1
  REPLY=$id
}

# Sets reply to claude's arguments resuming session $1, or returns 1 when the
# command line selects its own session or is not an interactive start.
_agent_resume_claude_args() {
  emulate -L zsh
  local id=$1 arg
  shift
  reply=()
  [[ $# -gt 0 && $1 != -* ]] && return 1
  while (( $# )); do
    arg=$1
    shift
    case $arg in
      (-h|--help|-v|-V|--version|--session-id|--session-id=*|--fork-session|-p|--print) return 1 ;;
      (--resume|-r) [[ $# -gt 0 && $1 != -* ]] && shift ;;
      (--resume=*|--continue|-c) ;;
      (*) reply+=("$arg") ;;
    esac
  done
  reply+=(--resume $id)
}

# Same for codex: only options before an optional `resume [ID]` are kept.
_agent_resume_codex_args() {
  emulate -L zsh
  local id=$1 arg positional=0
  local -a before
  shift
  reply=()
  while (( $# )); do
    arg=$1
    shift
    case $arg in
      (-h|--help|-v|-V|--version) return 1 ;;
      (-c|--config|--enable|--disable|--remote|--remote-auth-token-env|-i|--image|-m|--model|--local-provider|-p|--profile|-s|--sandbox|-C|--cd|--add-dir|-a|--ask-for-approval)
        before+=("$arg")
        if (( $# )); then
          before+=("$1")
          shift
        fi
        ;;
      (resume)
        while (( $# )); do
          case $1 in
            (-h|--help|-v|-V|--version) return 1 ;;
            (--last|--all) ;;
            (-*) return 1 ;;
            (*) (( ++positional == 1 )) || return 1 ;;
          esac
          shift
        done
        ;;
      (-*) before+=("$arg") ;;
      (*) return 1 ;;
    esac
  done
  reply=("${before[@]}" resume $id)
}

claude() {
  if _agent_resume_take claude && _agent_resume_claude_args $REPLY "$@"; then
    print -u2 -r -- "Resuming claude session $REPLY (tern-refresh)"
    command claude "${reply[@]}"
    return
  fi
  command claude "$@"
}

codex() {
  if _agent_resume_take codex && _agent_resume_codex_args $REPLY "$@"; then
    print -u2 -r -- "Resuming codex session $REPLY (tern-refresh)"
    command codex "${reply[@]}"
    return
  fi
  command codex "$@"
}
