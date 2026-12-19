#!/usr/bin/env bash
set -euo pipefail

usage() {
    echo 'Usage: bash scripts/remote.sh {status | run COMMAND [ARG...] | start NAME COMMAND [ARG...] | job NAME}' >&2
    exit 2
}

case ${1:-} in
    status) (( $# == 1 )) || usage ;;
    run) (( $# >= 2 )) || usage ;;
    start|job)
        [[ ${2:-} =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$ ]] || usage
        [[ $1 == start && $# -ge 3 || $1 == job && $# == 2 ]] || usage
        ;;
    *) usage ;;
esac

host=$(git config --local --get sentbench.sshHost || true)
if [[ ! $host =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ ]]; then
    echo 'Set the verified SSH alias with git config --local sentbench.sshHost ALIAS' >&2
    exit 2
fi

# Send one Bash script over stdin so SSH never joins command arguments as shell code.
{
    printf 'set --'
    printf ' %q' "$@"
    printf '\n'
    cat <<'REMOTE'
set -euo pipefail
umask 077
export PATH="$HOME/.local/bin:$PATH"
export GIT_TERMINAL_PROMPT=0
export GIT_SSH_COMMAND='ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ForwardAgent=no -o ConnectTimeout=10'
cd "$HOME/nlp"
[[ -d .git || -f .git ]] && [[ -f pyproject.toml ]] || {
    echo 'Expected the project checkout at ~/nlp' >&2
    exit 1
}

action=$1
shift
case $action in
    status)
        git branch --show-current
        git rev-parse HEAD
        changes=$(git --no-optional-locks status --porcelain --untracked-files=no)
        if [[ -n $changes ]]; then echo 'Tracked changes present'; else echo 'Tracked files clean'; fi
        uv --version
        tmux -V
        free -h | head -n 2
        df -h --output=avail .
        nvidia-smi --query-gpu=index,name,memory.free,memory.total,utilization.gpu --format=csv
        ;;
    run) exec -- "$@" </dev/null ;;
    start|job)
        name=$1
        shift
        dir="$PWD/private/remote/$name"
        if [[ $action == start ]]; then
            mkdir -p private/remote
            mkdir "private/remote/$name"
            tmux -L sentbench new-session -d -s "$name" -c "$PWD" bash -c '
                umask 077
                dir=$1
                shift
                "$@" </dev/null >"$dir/output.log" 2>&1
                printf "%d\n" "$?" >"$dir/exit.tmp"
                mv "$dir/exit.tmp" "$dir/exit"
            ' bash "$dir" "$@"
            echo "Started $name"
        elif [[ ! -d $dir ]]; then
            echo "Unknown job: $name" >&2
            exit 1
        elif tmux -L sentbench has-session -t "=$name" 2>/dev/null; then
            echo "$name running"
        elif [[ -f $dir/exit ]]; then
            code=$(<"$dir/exit")
            echo "$name exited $code"
            exit "$code"
        else
            echo "$name interrupted: no exit status" >&2
            exit 1
        fi
        ;;
esac
REMOTE
} | ssh -T -o BatchMode=yes -o StrictHostKeyChecking=yes -o UpdateHostKeys=no \
    -o ForwardAgent=no -o ClearAllForwardings=yes -o ConnectTimeout=10 \
    -o ServerAliveInterval=30 -o ServerAliveCountMax=3 "$host" 'bash -s'
