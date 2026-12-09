#!/bin/sh
# Copy the pinned agent-readiness skill into a git checkout. Does not edit it.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
PIN=$ROOT/PIN

commit=$(awk '$1=="commit"{print $2}' "$PIN")
version=$(awk '$1=="version"{print $2}' "$PIN")
url=$(awk '$1=="url"{print $2}' "$PIN")
skill=$(awk '$1=="skill"{print $2}' "$PIN")
if [ -z "$commit" ] || [ -z "$version" ] || [ -z "$url" ] || [ -z "$skill" ]; then
  echo "install.sh: $PIN is incomplete" >&2
  exit 1
fi

force=0
from=
print_pin=0
target=

while [ $# -gt 0 ]; do
  case $1 in
    --force) force=1 ;;
    --print-pin) print_pin=1 ;;
    --from)
      shift
      from=${1:-}
      if [ -z "$from" ]; then
        echo "install.sh: --from needs a directory" >&2
        exit 2
      fi
      ;;
    --) shift; break ;;
    -*)
      echo "install.sh: unknown option: $1" >&2
      exit 2
      ;;
    *) target=$1 ;;
  esac
  shift
done

if [ "$print_pin" -eq 1 ]; then
  printf '%s %s\n' "$commit" "$version"
  exit 0
fi

if [ -z "$target" ] || [ ! -d "$target" ]; then
  echo "usage: install.sh [--force] [--from DIR] <repo>" >&2
  exit 2
fi
target=$(CDPATH= cd -- "$target" && pwd)
if [ ! -d "$target/.git" ]; then
  echo "install.sh: $target is not a git checkout" >&2
  exit 2
fi

dest=$target/.agents/skills/agent-readiness
if [ -e "$dest" ] && [ "$force" -ne 1 ]; then
  echo "install.sh: $dest already exists. Pass --force to replace it." >&2
  exit 3
fi

tmp=
cleanup() {
  if [ -n "$tmp" ]; then
    rm -rf "$tmp"
  fi
}
trap cleanup EXIT

if [ -n "$from" ]; then
  src=$from
  got=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$src/RELEASE.json")
  if [ "$got" != "$version" ]; then
    echo "install.sh: $src is version $got, pin is $version" >&2
    exit 1
  fi
else
  tmp=$(mktemp -d)
  git clone --filter=blob:none --sparse "$url" "$tmp/repo"
  git -C "$tmp/repo" sparse-checkout set "$skill"
  git -C "$tmp/repo" fetch --depth 1 origin "$commit"
  git -C "$tmp/repo" checkout --detach "$commit"
  got=$(git -C "$tmp/repo" rev-parse HEAD)
  if [ "$got" != "$commit" ]; then
    echo "install.sh: fetched $got, pin is $commit" >&2
    exit 1
  fi
  src=$tmp/repo/$skill
fi

if [ ! -f "$src/SKILL.md" ] || [ ! -x "$src/scripts/readiness" ]; then
  echo "install.sh: $src is not the agent-readiness skill" >&2
  exit 1
fi

rm -rf "$dest"
mkdir -p "$target/.agents/skills" "$target/.claude/skills" "$target/.cursor/skills"
cp -a "$src" "$dest"
ln -sfn ../../.agents/skills/agent-readiness "$target/.claude/skills/agent-readiness"
ln -sfn ../../.agents/skills/agent-readiness "$target/.cursor/skills/agent-readiness"
if [ -f "$target/skills/readiness/SKILL.md" ]; then
  ln -sfn ../../skills/readiness "$target/.agents/skills/readiness"
  ln -sfn ../../skills/readiness "$target/.claude/skills/readiness"
  ln -sfn ../../skills/readiness "$target/.cursor/skills/readiness"
fi

printf 'installed agent-readiness %s %s\n' "$version" "$commit"
printf 'next: %s/scripts/readiness check --layer 0\n' "$dest"
