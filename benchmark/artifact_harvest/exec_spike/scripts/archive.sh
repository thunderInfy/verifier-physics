# EXPLORATORY: execution-extraction spike helper (not a round-2 result); run with bash
# archive each repo at its pinned commit into /tmp/w0644/src/<owner>__<name>
set -e
mk() {
  local name=$1 commit=$2
  rm -rf /tmp/w0644/src/$name
  mkdir -p /tmp/w0644/src/$name
  git -C /tmp/harvest/clones/$name archive --format=tar $commit | tar -x -C /tmp/w0644/src/$name
  echo "$name $(git -C /tmp/harvest/clones/$name rev-parse $commit)"
}
for spec in "$@"; do mk ${spec%%:*} ${spec##*:}; done
