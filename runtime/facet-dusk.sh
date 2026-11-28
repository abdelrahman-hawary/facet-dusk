# shellcheck shell=bash
# Facet Dusk :: Bash integration layer
#
# Defines environment color variables (LS_COLORS, GREP_COLORS, LESS_TERMCAP_*, BAT_THEME,
# JQ_COLORS, RIPGREP_CONFIG_PATH), a TTY-safe `tree` connector colorizer, and an injection-safe
# two-line prompt. Colors come from generated `colors.sh`.
#
# Opt-outs / overrides:
#   FACET_DUSK_DISABLE=1  disable this file
#   FACET_DUSK_GIT=0            omit the Git status segment
#   FACET_DUSK_FRAME=0          omit ╭─ / ╰─ prompt frame
#   FACET_DUSK_DURATION_MIN=2   threshold in seconds before showing command duration
#   FACET_DUSK_PATH_DEPTH=3     number of trailing path segments shown before ellipsis

[[ $- == *i* ]] || return 0
[[ -n ${BASH_VERSION-} ]] || return 0
[[ -z ${FACET_DUSK_DISABLE-} ]] || return 0
(( BASH_VERSINFO[0] > 4 || (BASH_VERSINFO[0] == 4 && BASH_VERSINFO[1] >= 4) )) || return 0

_facet_dusk_home=${BASH_SOURCE[0]%/*}
[[ $_facet_dusk_home != "${BASH_SOURCE[0]}" ]] || _facet_dusk_home=.
_facet_dusk_root=$(cd -P "$_facet_dusk_home/.." 2>/dev/null && pwd -P) || _facet_dusk_root=$_facet_dusk_home/..
# shellcheck source=/dev/null
. "$_facet_dusk_home/colors.sh" || return 0

# ---------------------------------------------------------------- environment
export LS_COLORS=$FACET_DUSK_LS_COLORS
export GREP_COLORS=$FACET_DUSK_GREP_COLORS
if [[ -n ${FACET_DUSK_BAT_THEME-} ]]; then
  export BAT_THEME=$FACET_DUSK_BAT_THEME
elif [[ -z ${BAT_THEME-} || ${BAT_THEME-} == "${_FACET_DUSK_MANAGED_BAT_THEME-}" ]]; then
  if (( _facet_dusk_tc )); then BAT_THEME=$FACET_DUSK_THEME_SLUG; else BAT_THEME=ansi; fi
  export BAT_THEME _FACET_DUSK_MANAGED_BAT_THEME=$BAT_THEME
fi
export LESS_TERMCAP_md=$'\e[1;'"${FACET_DUSK_SGR[less.bold]}"m
export LESS_TERMCAP_us=$'\e[4;'"${FACET_DUSK_SGR[less.underline]}"m
export LESS_TERMCAP_so=$'\e['"${FACET_DUSK_SGR[less.standout_fg]};${FACET_DUSK_SGR[less.standout_bg]}"m
export LESS_TERMCAP_me=$'\e[0m' LESS_TERMCAP_ue=$'\e[0m' LESS_TERMCAP_se=$'\e[0m'
export JQ_COLORS=${JQ_COLORS:-$FACET_DUSK_JQ_COLORS}
if [[ -r $_facet_dusk_root/ripgrep/$FACET_DUSK_RG_CONFIG ]]; then
  case ${RIPGREP_CONFIG_PATH-} in
    ""|*/facet-dusk/*/ripgrep/*.rc|*/facet-dusk/ripgrep/*.rc)
      export RIPGREP_CONFIG_PATH=$_facet_dusk_root/ripgrep/$FACET_DUSK_RG_CONFIG ;;
  esac
fi

# ---------------------------------------------------------------- glyphs
declare -gA _FACET_DUSK_G
case ${LC_ALL:-${LC_CTYPE:-${LANG-}}} in
  *[Uu][Tt][Ff]-8*|*[Uu][Tt][Ff]8*)
    _FACET_DUSK_G=([sep]='·' [prompt]='❯' [ahead]='↑' [behind]='↓' [ellipsis]='…' [top]='╭─' [bottom]='╰─') ;;
  *)
    _FACET_DUSK_G=([sep]='-' [prompt]='>' [ahead]='^' [behind]='v' [ellipsis]='...' [top]=',-' [bottom]='`-') ;;
esac

# Wrap SGR sequences in \001..\002 so Readline calculates display column width accurately.
declare -gA _FACET_DUSK_E=()
for _facet_dusk_k in "${!FACET_DUSK_SGR[@]}"; do
  _FACET_DUSK_E[$_facet_dusk_k]=$'\001\e['"${FACET_DUSK_SGR[$_facet_dusk_k]}"$'m\002'
done
unset _facet_dusk_k
_FACET_DUSK_RST=$'\001\e[0m\002'
_FACET_DUSK_B_USER=$'\001\e[1;'"${FACET_DUSK_SGR[prompt.user]}"$'m\002'
_FACET_DUSK_B_ROOT=$'\001\e[1;'"${FACET_DUSK_SGR[prompt.root]}"$'m\002'
_FACET_DUSK_B_LEAF=$'\001\e[1;'"${FACET_DUSK_SGR[prompt.dir_leaf]}"$'m\002'

# ---------------------------------------------------------------- tree connectors
tree() {
  local arg
  if [[ ! -t 1 ]]; then command tree "$@"; return; fi
  for arg in "$@"; do
    case $arg in
      --json|--xml|--html|--html=*) command tree "$@"; return ;;
      --*) ;;
      -*[nJXHAi]*) command tree "$@"; return ;;
    esac
  done
  local esc=$'\e' nbsp=$'\xc2\xa0' rc
  command tree -C "$@" | command sed -E "s/^((│|├|└|─| |${nbsp})+)/${esc}[${FACET_DUSK_SGR[files.connector]}m\\1${esc}[0m/"
  rc=${PIPESTATUS[0]}
  return "$rc"
}

# ---------------------------------------------------------------- prompt
: "${FACET_DUSK_DURATION_MIN:=2}"

_facet_dusk_fmt_dur() {
  local s=$1
  if (( s < 60 )); then REPLY="${s}s"
  elif (( s < 3600 )); then REPLY="$(( s / 60 ))m$(( s % 60 ))s"
  else REPLY="$(( s / 3600 ))h$(( s % 3600 / 60 ))m"
  fi
}

_facet_dusk_git() {
  _FACET_DUSK_GIT=
  [[ ${FACET_DUSK_GIT-1} != 0 ]] || return 1
  local out line br= oid= xy ab_a=0 ab_b=0 add=0 mod=0 del=0 unt=0 con=0
  out=$(GIT_OPTIONAL_LOCKS=0 command git status --porcelain=v2 --branch 2>/dev/null) || return 1
  while IFS= read -r line; do
    case $line in
      '# branch.head '*) br=${line#'# branch.head '} ;;
      '# branch.oid '*)  oid=${line#'# branch.oid '} ;;
      '# branch.ab '*)   xy=${line#'# branch.ab '}; ab_a=${xy%% *}; ab_b=${xy##* }; ab_a=${ab_a#+}; ab_b=${ab_b#-} ;;
      '1 '*|'2 '*)
        xy=${line:2:2}
        if [[ ${xy:0:1} == A ]]; then add=$(( add + 1 ))
        elif [[ ${xy:0:1} == D || ${xy:1:1} == D ]]; then del=$(( del + 1 ))
        else mod=$(( mod + 1 ))
        fi ;;
      'u '*) con=$(( con + 1 )) ;;
      '? '*) unt=$(( unt + 1 )) ;;
    esac
  done <<<"$out"
  [[ -n $br ]] || return 1
  [[ $br != '(detached)' ]] || br="@${oid:0:7}"
  local seg="${_FACET_DUSK_E[prompt.branch]}${br}${_FACET_DUSK_RST}"
  if (( add )); then seg+=" ${_FACET_DUSK_E[prompt.git_added]}+${add}${_FACET_DUSK_RST}"; fi
  if (( mod )); then seg+=" ${_FACET_DUSK_E[prompt.git_modified]}~${mod}${_FACET_DUSK_RST}"; fi
  if (( del )); then seg+=" ${_FACET_DUSK_E[prompt.git_deleted]}-${del}${_FACET_DUSK_RST}"; fi
  if (( unt )); then seg+=" ${_FACET_DUSK_E[prompt.git_untracked]}?${unt}${_FACET_DUSK_RST}"; fi
  if (( con )); then seg+=" ${_FACET_DUSK_E[prompt.git_deleted]}!${con}${_FACET_DUSK_RST}"; fi
  if (( ab_a )); then seg+=" ${_FACET_DUSK_E[prompt.git_ahead]}${_FACET_DUSK_G[ahead]}${ab_a}${_FACET_DUSK_RST}"; fi
  if (( ab_b )); then seg+=" ${_FACET_DUSK_E[prompt.git_behind]}${_FACET_DUSK_G[behind]}${ab_b}${_FACET_DUSK_RST}"; fi
  _FACET_DUSK_GIT=$seg
}

_facet_dusk_path() {
  local p=${PWD//[[:cntrl:]]/?} depth=${FACET_DUSK_PATH_DEPTH:-3} anchor= i n start=0 out=
  local -a parts=()
  if [[ $PWD == "$HOME" ]]; then anchor='~'; p=
  elif [[ -n $HOME && $PWD == "$HOME"/* ]]; then anchor='~'; p=${p:${#HOME}+1}
  elif [[ $p == / ]]; then anchor='/'; p=
  else anchor='/'; p=${p#/}
  fi
  [[ -z $p ]] || IFS=/ read -ra parts <<<"$p"
  n=${#parts[@]}
  if (( n == 0 )); then REPLY="${_FACET_DUSK_B_LEAF}${anchor}${_FACET_DUSK_RST}"; return; fi
  local par=${_FACET_DUSK_E[prompt.dir]} sp="${_FACET_DUSK_E[prompt.dir_sep]}/${_FACET_DUSK_RST}"
  if [[ $anchor == '~' ]]; then out="${par}~${_FACET_DUSK_RST}${sp}"; else out=$sp; fi
  if (( n > depth )); then start=$(( n - depth )); out+="${par}${_FACET_DUSK_G[ellipsis]}${_FACET_DUSK_RST}${sp}"; fi
  for (( i = start; i < n - 1; i++ )); do out+="${par}${parts[i]}${_FACET_DUSK_RST}${sp}"; done
  REPLY="${out}${_FACET_DUSK_B_LEAF}${parts[n-1]}${_FACET_DUSK_RST}"
}

_facet_dusk_prompt() {
  local rc=$? dur=0
  if [[ -n ${_FACET_DUSK_T0-} ]]; then dur=$(( SECONDS - _FACET_DUSK_T0 )); _FACET_DUSK_T0=; fi
  local pu='\u' ph='\h'
  local sep="${_FACET_DUSK_E[prompt.sep]} ${_FACET_DUSK_G[sep]} ${_FACET_DUSK_RST}"
  local fr_top= fr_bot= ub=$_FACET_DUSK_B_USER
  if [[ ${FACET_DUSK_FRAME-1} != 0 ]]; then
    fr_top="${_FACET_DUSK_E[prompt.frame]}${_FACET_DUSK_G[top]}${_FACET_DUSK_RST} "
    fr_bot="${_FACET_DUSK_E[prompt.frame]}${_FACET_DUSK_G[bottom]}${_FACET_DUSK_RST}"
  fi
  (( EUID != 0 )) || ub=$_FACET_DUSK_B_ROOT
  local l1="${fr_top}${ub}${pu@P}${_FACET_DUSK_RST}${_FACET_DUSK_E[prompt.at]}@${_FACET_DUSK_E[prompt.host]}${ph@P}${_FACET_DUSK_RST}"
  _facet_dusk_path
  l1+="${sep}${REPLY}"
  if _facet_dusk_git; then l1+="${sep}${_FACET_DUSK_GIT}"; fi
  if (( dur >= FACET_DUSK_DURATION_MIN )); then
    _facet_dusk_fmt_dur "$dur"
    l1+="${sep}${_FACET_DUSK_E[prompt.duration]}${REPLY}${_FACET_DUSK_RST}"
  fi
  local mark=${_FACET_DUSK_E[prompt.ok]}
  if (( rc != 0 )); then
    l1+="${sep}${_FACET_DUSK_E[prompt.exit_code]}x ${rc}${_FACET_DUSK_RST}"
    mark=${_FACET_DUSK_E[prompt.fail]}
  fi
  _FACET_DUSK_L1=$l1
  _FACET_DUSK_L2="${fr_bot}${mark}${_FACET_DUSK_G[prompt]}${_FACET_DUSK_RST} "
  return "$rc"
}

_FACET_DUSK_PS2="${_FACET_DUSK_E[prompt.sep]}${_FACET_DUSK_G[prompt]}${_FACET_DUSK_RST} "
_FACET_DUSK_L1='\u@\h \w'
_FACET_DUSK_L2='\$ '

PS1='${_FACET_DUSK_L1}\n${_FACET_DUSK_L2}'
PS2='${_FACET_DUSK_PS2}'

_FACET_DUSK_T0=
case ${PS0-} in
  *_FACET_DUSK_T0*) ;;
  *) PS0=${PS0-}'${_FACET_DUSK_T0:$((_FACET_DUSK_T0=SECONDS,0)):0}' ;;
esac

if [[ $(declare -p PROMPT_COMMAND 2>/dev/null) == "declare -a"* ]]; then
  case " ${PROMPT_COMMAND[*]} " in
    *" _facet_dusk_prompt "*) ;;
    *) PROMPT_COMMAND=(_facet_dusk_prompt "${PROMPT_COMMAND[@]}") ;;
  esac
else
  case ";${PROMPT_COMMAND-};" in
    *";_facet_dusk_prompt;"*|*"; _facet_dusk_prompt;"*) ;;
    *) PROMPT_COMMAND="_facet_dusk_prompt${PROMPT_COMMAND:+;$PROMPT_COMMAND}" ;;
  esac
fi
