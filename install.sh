#!/bin/sh
# 把本仓库的 5 个 Skill 装到 AI 助手的目录。
# 用法：sh install.sh [目标目录]    默认 ~/.claude/skills；Codex 等用 ~/.agents/skills
set -eu
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
dst=${1:-"$HOME/.claude/skills"}
set -- skill:paper-architecture-figure result-figures:paper-result-figures \
  tables:paper-tables-captions figure-review:paper-figure-review \
  graphical-abstract:paper-graphical-abstract
# 先查再装：有同名目录就停，不覆盖你改过的内容
for p in "$@"; do
  if [ -e "$dst/${p#*:}" ]; then
    echo "已存在：$dst/${p#*:}。要更新请先移走旧目录，再运行一次。" >&2
    exit 1
  fi
done
mkdir -p "$dst"
for p in "$@"; do
  cp -R "$src/${p%%:*}" "$dst/${p#*:}"
  echo "已安装 ${p#*:}"
done
