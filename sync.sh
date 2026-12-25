#!/usr/bin/env bash
# sync.sh - how far each branch is behind the project it follows, and which files a merge would touch in conflict.
# Changes no branch. Needs git 2.38 or later (merge-tree --write-tree).
set -euo pipefail

check() {   # branch, remote, url
    local branch=$1 remote=$2 url=$3 ref=$1 out
    git remote get-url "$remote" >/dev/null 2>&1 || git remote add "$remote" "$url"
    git fetch --quiet --no-tags "$remote" main
    git rev-parse --verify --quiet "refs/heads/$branch" >/dev/null || ref=origin/$branch
    echo "$branch: $(git rev-list --count "$ref..$remote/main") commits behind, $(git rev-list --count "$remote/main..$ref") of its own"
    echo "  newest there: $(git log -1 --format='%h %s' "$remote/main")"
    if out=$(git merge-tree --write-tree --name-only --no-messages "$ref" "$remote/main"); then
        echo "  merges without conflicts"
    else
        echo "  conflicts:"
        tail -n +2 <<<"$out" | sed '/^$/d; s/^/    /'
    fi
}

check qwen3.8-flash-next upstream-qwen    https://github.com/HelgeMagnusKeck/Nibbler.git
check mistral-5-flash    upstream-mistral https://github.com/HelgeMagnusKeck/Nibbler-Mistral-5-Nano.git
