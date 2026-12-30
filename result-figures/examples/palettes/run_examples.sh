#!/usr/bin/env bash
# 低饱和自然色板最小示例：UCI Auto MPG + Forest Fires 真数据，出散点/柱状/热图/折线。
# 用法（在 result-figures/ 目录下）：
#   bash examples/palettes/run_examples.sh [输出目录]
# 默认把图写到 examples/palettes/（与数据文件同目录，和其他示例一致）；
# 建议用参数指定临时目录，避免覆盖仓库自带的示例图：
#   bash examples/palettes/run_examples.sh /tmp/palettes
# 图内英文使用 Times 系（--font-family serif，依赖系统 Liberation Serif 或 Times New Roman）。
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
OUT="${1:-$HERE}"
PY="${PYTHON:-python3}"
mkdir -p "$OUT"

# A 套：粉彩四主色（#EFA895 #A1C4DB #B099BD #4FAD93）+ 浅紫底 #D8CCDE，
# 热图自动使用 雾霾蓝→白→柔珊瑚杏 发散色带并固定 vmin=-1, vmax=1。
# B 套：冰川青蓝×暖杏陶土五色（#5D929F #73A1AC #C9E6E6 #ECBA96 #CD8F6A）。
for PAL in a b; do
  "$PY" "$ROOT/scripts/redraw.py" \
    --data "$HERE/scatter.csv" --chart scatter \
    --style after --palette "$PAL" --font-family serif \
    --name "scatter_${PAL}" --formats png,pdf --gray-check --out-dir "$OUT"
  "$PY" "$ROOT/scripts/redraw.py" \
    --data "$HERE/bar.json" --chart bar \
    --style after --palette "$PAL" --font-family serif \
    --name "bar_${PAL}" --formats png,pdf --gray-check --out-dir "$OUT"
  "$PY" "$ROOT/scripts/redraw.py" \
    --data "$HERE/heatmap.json" --chart heatmap \
    --style after --palette "$PAL" --font-family serif \
    --name "heatmap_${PAL}" --formats png,pdf --gray-check --out-dir "$OUT"
  "$PY" "$ROOT/scripts/redraw.py" \
    --data "$HERE/line.csv" --chart line \
    --style after --palette "$PAL" --font-family serif \
    --name "line_${PAL}" --formats png,pdf --gray-check --out-dir "$OUT"
done

echo "完成：$OUT"
