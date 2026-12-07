# shellcheck shell=bash
# Facet Dusk :: Bash integration layer
#
# Defines environment color variables (LS_COLORS, GREP_COLORS, LESS_TERMCAP_*, BAT_THEME,
# JQ_COLORS, RIPGREP_CONFIG_PATH), a TTY-safe `tree` connector colorizer, and an injection-safe
# two-line prompt with OSC 133 semantic marks. Colors come from generated `colors.sh`.
#
# The prompt draws two connected lines. The context line opens with a long violet arrow and sets
# user@host where it matters, the path (anchored at the repository root inside Git), and the Git
# branch, operation, file and sync counts and stash on chamfered indigo segments; the Python or
# Conda environment, background jobs, slow-command duration and exit status follow on the canvas.
# The input line closes the connector with a short edge and a cyan input mark, magenta after a
# failure. The input mark and continuation marks share one column.
#
# Opt-outs / overrides:
#   FACET_DUSK_DISABLE=1        disable this file
#   FACET_DUSK_GIT=0            omit the Git status segment
#   FACET_DUSK_SPACING=0        omit the blank line between a command's output and the next prompt
#   FACET_DUSK_IDENTITY=auto    user@host only for root, SSH, or containers; 1 always, 0 never
#   FACET_DUSK_MARKS=0          omit OSC 133 prompt/command marks (Konsole, tmux prompt jumps)
#   FACET_DUSK_DURATION_MIN=2   threshold in whole seconds before showing command duration
#   FACET_DUSK_PATH_DEPTH=3     path segments kept before an ellipsis (below the repository root in Git)
#   FACET_DUSK_GLYPHS=auto      segment edges: geometric (default in Konsole), square (default elsewhere), ascii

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
# Shells inherited from a release before the JQ_COLORS marker existed carry the bat marker alone.
# Read that before the bat block below sets the bat marker for this shell.
_facet_dusk_legacy_jq=0
[[ -z ${_FACET_DUSK_MANAGED_JQ_COLORS+set} && -n ${_FACET_DUSK_MANAGED_BAT_THEME+set} ]] && _facet_dusk_legacy_jq=1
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
# Replace JQ_COLORS only when unset or exported by Facet Dusk itself, now or by a legacy release.
if [[ -z ${JQ_COLORS-} || ${JQ_COLORS-} == "${_FACET_DUSK_MANAGED_JQ_COLORS-}" ]] || (( _facet_dusk_legacy_jq )); then
  export JQ_COLORS=$FACET_DUSK_JQ_COLORS _FACET_DUSK_MANAGED_JQ_COLORS=$FACET_DUSK_JQ_COLORS
fi
unset _facet_dusk_legacy_jq
if [[ -r $_facet_dusk_root/ripgrep/$FACET_DUSK_RG_CONFIG ]]; then
  case ${RIPGREP_CONFIG_PATH-} in
    ""|*/facet-dusk/*/ripgrep/*.rc|*/facet-dusk/ripgrep/*.rc)
      export RIPGREP_CONFIG_PATH=$_facet_dusk_root/ripgrep/$FACET_DUSK_RG_CONFIG ;;
  esac
fi
# The prompt shows the active virtualenv itself; keep `activate` from prefixing it.
[[ -n ${VIRTUAL_ENV_DISABLE_PROMPT+set} ]] || export VIRTUAL_ENV_DISABLE_PROMPT=1

# ---------------------------------------------------------------- glyphs
# Three tiers draw one layout, cell for cell. `geometric` slants the segment edges with Unicode
# legacy-computing wedges, which Konsole draws itself at exact cell geometry. `square` ends them
# with filled cells, since fonts draw block glyphs shorter than many terminals' line height.
# `ascii` serves locales without UTF-8.
declare -gA _FACET_DUSK_G
_FACET_DUSK_TIER=${FACET_DUSK_GLYPHS:-auto}
case ${LC_ALL:-${LC_CTYPE:-${LANG-}}} in
  *[Uu][Tt][Ff]-8*|*[Uu][Tt][Ff]8*)
    case $_FACET_DUSK_TIER in
      geometric|square|ascii) ;;
      *) if [[ -n ${KONSOLE_VERSION-} && ${TERM-} != linux ]]; then _FACET_DUSK_TIER=geometric
         else _FACET_DUSK_TIER=square; fi ;;
    esac ;;
  *) _FACET_DUSK_TIER=ascii ;;
esac
if [[ $_FACET_DUSK_TIER == ascii ]]; then
  _FACET_DUSK_G=([top]='+--------' [head]='>' [bottom]='+-' [input]='>' [cont]='.' [fail]='x' [ahead]='^' [behind]='v' [stash]='=' [ellipsis]='...')
else
  _FACET_DUSK_G=([top]='┍━━━━━━━━' [head]='▶' [bottom]='└─' [input]='⟫' [cont]='⟫' [fail]='✗' [ahead]='↑' [behind]='↓' [stash]='≡' [ellipsis]='…')
fi

# Wrap SGR sequences in \001..\002 so Readline calculates display column width accurately.
declare -gA _FACET_DUSK_E=()
for _facet_dusk_k in "${!FACET_DUSK_SGR[@]}"; do
  _FACET_DUSK_E[$_facet_dusk_k]=$'\001\e['"${FACET_DUSK_SGR[$_facet_dusk_k]}"$'m\002'
done
unset _facet_dusk_k
_FACET_DUSK_RST=$'\001\e[0m\002'
# Inside a segment, a soft reset restores the default weight and foreground but keeps the fill.
_FACET_DUSK_SR=$'\001\e[22;39m\002'
_FACET_DUSK_B_USER=$'\001\e[1;'"${FACET_DUSK_SGR[prompt.user]}"$'m\002'
_FACET_DUSK_B_ROOT=$'\001\e[1;'"${FACET_DUSK_SGR[prompt.root]}"$'m\002'
_FACET_DUSK_B_LEAF=$'\001\e[1;'"${FACET_DUSK_SGR[prompt.dir_leaf]}"$'m\002'
_FACET_DUSK_B_REPO=$'\001\e[1;'"${FACET_DUSK_SGR[prompt.repo]}"$'m\002'
_FACET_DUSK_B_STATE=$'\001\e[1;'"${FACET_DUSK_SGR[prompt.git_state]}"$'m\002'
# Segment edges by fill: the two context fills, the input fill, and the failed-input fill. A wedge
# draws in the fill color on the canvas: the opening one leans into the segment, the closing one
# out of it, so each segment is a parallelogram. The other tiers switch to the fill, fill one lead
# cell where the wedge would stand at the start of a line, and leave the closing cell empty.
declare -ga _FACET_DUSK_OPEN=() _FACET_DUSK_CLOSE=()
_FACET_DUSK_LEAD=' '
[[ $_FACET_DUSK_TIER != geometric ]] || _FACET_DUSK_LEAD=
for _facet_dusk_k in seg_a seg_b input input_fail; do
  if [[ $_FACET_DUSK_TIER == geometric ]]; then
    _FACET_DUSK_OPEN+=("${_FACET_DUSK_E[prompt.$_facet_dusk_k]}🭋${_FACET_DUSK_E[prompt.${_facet_dusk_k}_bg]}")
    _FACET_DUSK_CLOSE+=("${_FACET_DUSK_RST}${_FACET_DUSK_E[prompt.$_facet_dusk_k]}🭛${_FACET_DUSK_RST}")
  else
    _FACET_DUSK_OPEN+=("${_FACET_DUSK_E[prompt.${_facet_dusk_k}_bg]}")
    _FACET_DUSK_CLOSE+=("${_FACET_DUSK_RST} ")
  fi
done
unset _facet_dusk_k
# The context line opens with one long violet arrow: the connector's corner turns into a heavy
# shaft eight cells long that ends in a sharp head pointing at the first segment, so it reads at a
# glance against the input line's short edge. In the geometric tier the head is the solid Powerline
# triangle, a full row high, and meets the segment's slanted edge; elsewhere it is a plain ▶, which
# every UTF-8 font carries, one cell clear of the fill.
_facet_dusk_k=' '
if [[ $_FACET_DUSK_TIER == geometric ]]; then
  _FACET_DUSK_G[head]=$'\uE0B0' _facet_dusk_k=
fi
_FACET_DUSK_HEAD="${_FACET_DUSK_E[prompt.connector]}${_FACET_DUSK_G[head]}${_FACET_DUSK_RST}${_facet_dusk_k}${_FACET_DUSK_OPEN[0]} "
unset _facet_dusk_k
# The input segment: a bold canvas-colored mark on a cyan fill, magenta after a failure.
_FACET_DUSK_INPUT_B=$'\001\e[1;'"${FACET_DUSK_SGR[prompt.input_glyph]}"$'m\002'
_FACET_DUSK_INPUT_OK="${_FACET_DUSK_OPEN[2]}${_FACET_DUSK_LEAD}${_FACET_DUSK_INPUT_B}${_FACET_DUSK_G[input]}${_FACET_DUSK_CLOSE[2]}"
_FACET_DUSK_INPUT_FAIL="${_FACET_DUSK_OPEN[3]}${_FACET_DUSK_LEAD}${_FACET_DUSK_INPUT_B}${_FACET_DUSK_G[input]}${_FACET_DUSK_CLOSE[3]}"

# OSC 133 semantic marks: A prompt start, B input start, C output start, D;status command end.
# Konsole uses them for prompt navigation and click-to-move; tmux for next-prompt/previous-prompt.
_FACET_DUSK_MARK_A= _FACET_DUSK_MARK_B= _FACET_DUSK_MARK_C=
if [[ ${FACET_DUSK_MARKS-1} != 0 && ${TERM-dumb} != dumb && ${TERM-} != linux ]]; then
  _FACET_DUSK_MARK_A=$'\001\e]133;A\a\002'
  _FACET_DUSK_MARK_B=$'\001\e]133;B\a\002'
  _FACET_DUSK_MARK_C=$'\e]133;C\a'
fi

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

_facet_dusk_now() {
  if [[ -n ${EPOCHREALTIME-} ]]; then REPLY=${EPOCHREALTIME/[.,]/}; else REPLY=$(( SECONDS * 1000000 )); fi
}

# Format a duration given in microseconds: 2.4s, 18s, 3m 07s, 1h 02m.
_facet_dusk_fmt_dur() {
  local us=$1 s=$(( $1 / 1000000 ))
  if (( s < 10 )); then REPLY="${s}.$(( us / 100000 % 10 ))s"
  elif (( s < 60 )); then REPLY="${s}s"
  elif (( s < 3600 )); then printf -v REPLY '%dm %02ds' $(( s / 60 )) $(( s % 60 ))
  else printf -v REPLY '%dh %02dm' $(( s / 3600 )) $(( s % 3600 / 60 ))
  fi
}

_facet_dusk_signal() {
  case $1 in
    129) REPLY=HUP ;; 130) REPLY=INT ;; 131) REPLY=QUIT ;; 134) REPLY=ABRT ;; 136) REPLY=FPE ;;
    137) REPLY=KILL ;; 139) REPLY=SEGV ;; 141) REPLY=PIPE ;; 143) REPLY=TERM ;; 148) REPLY=TSTP ;;
    *) REPLY= ;;
  esac
}

# Read the first line of a small file without starting a process.
_facet_dusk_line() {
  REPLY=
  [[ -f $1 && -r $1 ]] || return 1
  IFS= read -r REPLY <"$1" || [[ -n $REPLY ]]
}

# Find the enclosing work tree by walking up from $PWD, without starting a process. Sets
# _FACET_DUSK_ROOT and _FACET_DUSK_GITDIR; a `.git` file (worktree or submodule) is followed.
_facet_dusk_find_repo() {
  local d=$PWD
  while :; do
    if [[ -d $d/.git ]]; then
      _FACET_DUSK_ROOT=${d:-/} _FACET_DUSK_GITDIR=$d/.git
      return 0
    elif [[ -f $d/.git ]]; then
      _facet_dusk_line "$d/.git" && [[ $REPLY == 'gitdir: '* ]] || return 1
      REPLY=${REPLY#gitdir: }
      [[ $REPLY == /* ]] || REPLY=$d/$REPLY
      _FACET_DUSK_ROOT=${d:-/} _FACET_DUSK_GITDIR=$REPLY
      return 0
    fi
    [[ -n $d ]] || return 1
    d=${d%/*}
  done
}

_facet_dusk_git() {
  _FACET_DUSK_GIT= _FACET_DUSK_ROOT= _FACET_DUSK_GITDIR=
  [[ ${FACET_DUSK_GIT-1} != 0 ]] || return 1
  # Outside a work tree, skip `git` entirely unless the environment names a repository.
  if [[ -n ${GIT_DIR-}${GIT_WORK_TREE-} ]]; then
    :
  elif ! _facet_dusk_find_repo; then
    return 1
  fi
  local out line br= oid= xy ab_a=0 ab_b=0 add=0 mod=0 del=0 unt=0 con=0
  if ! out=$(GIT_OPTIONAL_LOCKS=0 command git status --porcelain=v2 --branch 2>/dev/null); then
    _FACET_DUSK_ROOT= _FACET_DUSK_GITDIR=
    return 1
  fi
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

  # An operation in progress, its step, and the branch a rebase is rewriting.
  local g=$_FACET_DUSK_GITDIR op= step= total= stash=0 common
  if [[ -n $g ]]; then
    if [[ -d $g/rebase-merge ]]; then
      op=rebase
      _facet_dusk_line "$g/rebase-merge/msgnum" && step=$REPLY
      _facet_dusk_line "$g/rebase-merge/end" && total=$REPLY
      _facet_dusk_line "$g/rebase-merge/head-name" && [[ $REPLY == refs/heads/* ]] && br=${REPLY#refs/heads/}
    elif [[ -d $g/rebase-apply ]]; then
      if [[ -e $g/rebase-apply/applying ]]; then op=am; else op=rebase; fi
      _facet_dusk_line "$g/rebase-apply/next" && step=$REPLY
      _facet_dusk_line "$g/rebase-apply/last" && total=$REPLY
      _facet_dusk_line "$g/rebase-apply/head-name" && [[ $REPLY == refs/heads/* ]] && br=${REPLY#refs/heads/}
    elif [[ -e $g/MERGE_HEAD ]]; then op=merge
    elif [[ -e $g/CHERRY_PICK_HEAD ]]; then op=cherry-pick
    elif [[ -e $g/REVERT_HEAD ]]; then op=revert
    elif [[ -e $g/BISECT_LOG ]]; then op=bisect
    fi
    [[ $step =~ ^[0-9]+$ && $total =~ ^[0-9]+$ ]] || step= total=
    # Linked worktrees keep the stash in the common directory.
    common=$g
    if _facet_dusk_line "$g/commondir"; then
      if [[ $REPLY == /* ]]; then common=$REPLY; else common=$g/$REPLY; fi
    fi
    if [[ -s $common/logs/refs/stash ]]; then
      local -a entries
      mapfile -t entries <"$common/logs/refs/stash"
      stash=${#entries[@]}
    fi
  fi

  br=${br//[[:cntrl:]]/?}
  local seg="${_FACET_DUSK_E[prompt.branch]}${br}${_FACET_DUSK_SR}"
  if [[ -n $op ]]; then seg+=" ${_FACET_DUSK_B_STATE}${op}${step:+ $step/$total}${_FACET_DUSK_SR}"; fi
  if (( con )); then seg+=" ${_FACET_DUSK_E[prompt.git_conflict]}!${con}${_FACET_DUSK_SR}"; fi
  if (( add )); then seg+=" ${_FACET_DUSK_E[prompt.git_added]}+${add}${_FACET_DUSK_SR}"; fi
  if (( mod )); then seg+=" ${_FACET_DUSK_E[prompt.git_modified]}~${mod}${_FACET_DUSK_SR}"; fi
  if (( del )); then seg+=" ${_FACET_DUSK_E[prompt.git_deleted]}-${del}${_FACET_DUSK_SR}"; fi
  if (( unt )); then seg+=" ${_FACET_DUSK_E[prompt.git_untracked]}?${unt}${_FACET_DUSK_SR}"; fi
  if (( ab_a )); then seg+=" ${_FACET_DUSK_E[prompt.git_ahead]}${_FACET_DUSK_G[ahead]}${ab_a}${_FACET_DUSK_SR}"; fi
  if (( ab_b )); then seg+=" ${_FACET_DUSK_E[prompt.git_behind]}${_FACET_DUSK_G[behind]}${ab_b}${_FACET_DUSK_SR}"; fi
  if (( stash )); then seg+=" ${_FACET_DUSK_E[prompt.git_stash]}${_FACET_DUSK_G[stash]}${stash}${_FACET_DUSK_SR}"; fi
  _FACET_DUSK_GIT=$seg
}

# Inside a repository the path starts at its root, in bold; elsewhere it starts at ~ or /, and
# the current directory is bold. Long paths keep the last FACET_DUSK_PATH_DEPTH segments.
_facet_dusk_path() {
  local p=${PWD//[[:cntrl:]]/?} depth=${FACET_DUSK_PATH_DEPTH:-3} root=${_FACET_DUSK_ROOT-} i n start=0 out
  local par=${_FACET_DUSK_E[prompt.dir]} sp="${_FACET_DUSK_E[prompt.dir_sep]}/${_FACET_DUSK_SR}"
  local -a parts=()
  # A repository at ~ or / (a dotfiles repository) keeps the ordinary form.
  if [[ -n $root && $root != / && $root != "$HOME" && ( $PWD == "$root" || $PWD == "$root"/* ) ]]; then
    p=${p:${#root}}
    p=${p#/}
    root=${root##*/}
    out="${_FACET_DUSK_B_REPO}${root//[[:cntrl:]]/?}${_FACET_DUSK_SR}"
    [[ -z $p ]] || IFS=/ read -ra parts <<<"$p"
    n=${#parts[@]}
    if (( n > depth )); then start=$(( n - depth )); out+="${sp}${par}${_FACET_DUSK_G[ellipsis]}${_FACET_DUSK_SR}"; fi
    for (( i = start; i < n; i++ )); do out+="${sp}${par}${parts[i]}${_FACET_DUSK_SR}"; done
    REPLY=$out
    return
  fi
  local anchor
  if [[ $PWD == "$HOME" ]]; then anchor='~'; p=
  elif [[ -n $HOME && $PWD == "$HOME"/* ]]; then anchor='~'; p=${p:${#HOME}+1}
  elif [[ $p == / ]]; then anchor='/'; p=
  else anchor='/'; p=${p#/}
  fi
  [[ -z $p ]] || IFS=/ read -ra parts <<<"$p"
  n=${#parts[@]}
  if (( n == 0 )); then REPLY="${_FACET_DUSK_B_LEAF}${anchor}${_FACET_DUSK_SR}"; return; fi
  if [[ $anchor == '~' ]]; then out="${par}~${_FACET_DUSK_SR}${sp}"; else out=$sp; fi
  if (( n > depth )); then start=$(( n - depth )); out+="${par}${_FACET_DUSK_G[ellipsis]}${_FACET_DUSK_SR}${sp}"; fi
  for (( i = start; i < n - 1; i++ )); do out+="${par}${parts[i]}${_FACET_DUSK_SR}${sp}"; done
  REPLY="${out}${_FACET_DUSK_B_LEAF}${parts[n-1]}${_FACET_DUSK_SR}"
}

_facet_dusk_show_identity() {
  case ${FACET_DUSK_IDENTITY-auto} in
    0|never) return 1 ;;
    1|always) return 0 ;;
  esac
  (( EUID == 0 )) || [[ -n ${SSH_CONNECTION-}${SSH_TTY-} || -e /run/.containerenv || -e /.dockerenv ]]
}

_facet_dusk_prompt() {
  local rc=$? last=$_ ran=0 dur=0
  if [[ -n ${_FACET_DUSK_T0-} ]]; then
    ran=1
    _facet_dusk_now
    dur=$(( REPLY - _FACET_DUSK_T0 ))
    _FACET_DUSK_T0=
  fi
  # Close the previous command's output region, then separate it from the next prompt.
  if (( ran )) && [[ -n $_FACET_DUSK_MARK_A ]]; then printf '\e]133;D;%d\a' "$rc"; fi
  if (( ran && _FACET_DUSK_PROMPTS )) && [[ ${FACET_DUSK_SPACING-1} != 0 && $last != clear && $last != reset ]]; then
    printf '\n'
  fi
  _FACET_DUSK_PROMPTS=1

  # Context sits on chamfered indigo segments that alternate two fills; status follows on the canvas.
  local -a segs=()
  local gap='  ' status= git=
  if _facet_dusk_show_identity; then
    local pu='\u' ph='\h' ub=$_FACET_DUSK_B_USER
    (( EUID != 0 )) || ub=$_FACET_DUSK_B_ROOT
    segs+=("${ub}${pu@P}${_FACET_DUSK_SR}${_FACET_DUSK_E[prompt.at]}@${_FACET_DUSK_E[prompt.host]}${ph@P}${_FACET_DUSK_SR}")
  fi
  # Git runs first: it finds the repository root that anchors the path.
  if _facet_dusk_git; then git=$_FACET_DUSK_GIT; fi
  _facet_dusk_path
  if [[ -d . && ! -w . ]]; then REPLY+=" ${_FACET_DUSK_E[prompt.readonly]}ro${_FACET_DUSK_SR}"; fi
  segs+=("$REPLY")
  [[ -z $git ]] || segs+=("$git")
  local env=${VIRTUAL_ENV-} kind=py
  if [[ -n $env ]]; then
    env=${env%/}
    case ${env##*/} in venv|.venv|env|.env) env=${env%/*} ;; esac
    env=${env##*/}
  elif [[ -n ${CONDA_DEFAULT_ENV-} && ${CONDA_DEFAULT_ENV} != base ]]; then
    env=$CONDA_DEFAULT_ENV kind=conda
  fi
  if [[ -n $env ]]; then
    status+="${gap}${_FACET_DUSK_E[prompt.label]}${kind} ${_FACET_DUSK_E[prompt.venv]}${env//[[:cntrl:]]/?}${_FACET_DUSK_RST}"
  fi
  local nj='\j'
  nj=${nj@P}
  if (( nj > 0 )); then status+="${gap}${_FACET_DUSK_E[prompt.jobs]}&${nj}${_FACET_DUSK_RST}"; fi
  if (( ran && dur >= FACET_DUSK_DURATION_MIN * 1000000 )); then
    _facet_dusk_fmt_dur "$dur"
    status+="${gap}${_FACET_DUSK_E[prompt.duration]}${REPLY}${_FACET_DUSK_RST}"
  fi
  local input=$_FACET_DUSK_INPUT_OK
  if (( ran && rc != 0 )); then
    _facet_dusk_signal "$rc"
    status+="${gap}${_FACET_DUSK_E[prompt.exit_code]}${_FACET_DUSK_G[fail]} ${rc}${REPLY:+ $REPLY}${_FACET_DUSK_RST}"
    input=$_FACET_DUSK_INPUT_FAIL
  fi

  # Segments alternate fills and stand apart by one cell of canvas.
  local i l1="${_FACET_DUSK_E[prompt.connector]}${_FACET_DUSK_G[top]}${_FACET_DUSK_RST}"
  l1+="${_FACET_DUSK_HEAD}${_FACET_DUSK_SR}${segs[0]} "
  for (( i = 1; i < ${#segs[@]}; i++ )); do
    l1+="${_FACET_DUSK_CLOSE[(i - 1) % 2]}${_FACET_DUSK_OPEN[i % 2]}${_FACET_DUSK_SR} ${segs[i]} "
  done
  l1+=${_FACET_DUSK_CLOSE[(i - 1) % 2]}
  # The closing edge already parts the segments from the status, so the first gap is one space.
  _FACET_DUSK_L1="${_FACET_DUSK_MARK_A}${l1}${status# }"
  _FACET_DUSK_L2="${_FACET_DUSK_E[prompt.connector]}${_FACET_DUSK_G[bottom]}${_FACET_DUSK_RST}${input}${_FACET_DUSK_MARK_B}"
  return "$rc"
}

# Continuation lines put a quiet mark in the input mark's column, so their text lines up above.
_FACET_DUSK_PS2="${_FACET_DUSK_MARK_A}   ${_FACET_DUSK_E[prompt.sep]}${_FACET_DUSK_G[cont]}${_FACET_DUSK_RST} ${_FACET_DUSK_MARK_B}"
_FACET_DUSK_L1='\u@\h \w'
_FACET_DUSK_L2='\$ '
_FACET_DUSK_PROMPTS=0

PS1='${_FACET_DUSK_L1}\n${_FACET_DUSK_L2}'
PS2='${_FACET_DUSK_PS2}'

# PS0 runs once per executed command: record its start time and open the output region.
_FACET_DUSK_T0=
if [[ -n ${EPOCHREALTIME-} ]]; then
  _facet_dusk_ps0='${_FACET_DUSK_T0:$((_FACET_DUSK_T0=${EPOCHREALTIME/[.,]/},0)):0}'
else
  _facet_dusk_ps0='${_FACET_DUSK_T0:$((_FACET_DUSK_T0=SECONDS*1000000,0)):0}'
fi
_facet_dusk_ps0+=$_FACET_DUSK_MARK_C
PS0=${PS0-}
PS0=${PS0//'${_FACET_DUSK_T0:$((_FACET_DUSK_T0=SECONDS,0)):0}'/}
PS0=${PS0//"${_FACET_DUSK_PS0_SNIPPET-}"/}
_FACET_DUSK_PS0_SNIPPET=$_facet_dusk_ps0
PS0+=$_facet_dusk_ps0
unset _facet_dusk_ps0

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
