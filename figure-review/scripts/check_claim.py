#!/usr/bin/env python3
"""拿原始数据核对图注里的词。只用标准库，只读 CSV，不改数据。

  trend   写「逐年、持续、一直」前：按 x 求平均，看有没有回落
  share   写「大多数、都」前：直接数满足条件的行占几成
  groups  写「越……越……」前：合并算一次相关，再分组各算一次
  unit    写 n= 前：数一数有多少行、多少个独立对象
"""
import argparse, csv, math, operator, sys
from collections import Counter, defaultdict

OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq}


def load(path, cols):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("表里没有数据行")
    lost = [c for c in cols if c not in rows[0]]
    if lost:
        sys.exit(f"找不到列：{lost}；现有列：{list(rows[0])}")
    good = [r for r in rows if all((r[c] or "").strip().upper() not in ("", "NA", "NAN", "?") for c in cols)]
    if len(good) < len(rows):
        print(f"缺值跳过 {len(rows) - len(good)} 行，图注里要交代")
    if not good:
        sys.exit("去掉缺值后没有数据")
    return good


def num(row, col):
    try:
        v = float(row[col])
    except ValueError:
        sys.exit(f"{col} 列有非数字内容：{row[col]!r}")
    if not math.isfinite(v):
        sys.exit(f"{col} 列有无穷值")
    return v


def corr(pairs):
    if len(pairs) < 3:
        return None
    mx, my = (sum(p[i] for p in pairs) / len(pairs) for i in (0, 1))
    sx, sy = (math.sqrt(sum((p[i] - m) ** 2 for p in pairs)) for i, m in ((0, mx), (1, my)))
    return sum((x - mx) * (y - my) for x, y in pairs) / (sx * sy) if sx and sy else None


def show(r):
    return "算不出（少于 3 行或数值不变）" if r is None else f"{r:+.3f}"


def trend(a):
    by = defaultdict(list)
    for r in load(a.csv, [a.x, a.y]):
        by[num(r, a.x)].append(num(r, a.y))
    xs = sorted(by)
    if len(xs) < 2:
        sys.exit("x 只有一个取值，看不了趋势")
    avg = [sum(by[x]) / len(by[x]) for x in xs]
    steps = list(zip(xs, xs[1:], avg, avg[1:]))
    down, up = [s for s in steps if s[3] < s[2]], [s for s in steps if s[3] > s[2]]
    print(f"{len(xs)} 个点，上升 {len(up)} 次，回落 {len(down)} 次，持平 {len(steps) - len(up) - len(down)} 次")
    for x0, x1, y0, y1 in down:
        print(f"  回落：{x0:g} → {x1:g}，{y0:.2f} → {y1:.2f}")
    print(f"平均值与 x 的相关系数：{show(corr(list(zip(xs, avg))))}")
    if up and down:
        print("别写「逐年」「持续」；首尾方向明确时可写「总体上」，并交代哪几处反向")


def share(a):
    v = [num(r, a.col) for r in load(a.csv, [a.col])]
    k = sum(OPS[a.op](x, a.value) for x in v)
    print(f"{len(v)} 行里有 {k} 行 {a.col} {a.op} {a.value:g}，占 {k / len(v):.1%}")
    s = sorted(v); m = len(s) // 2
    print(f"平均 {sum(v) / len(v):.2f}，中位数 {(s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2):.2f}")
    print("全部满足，可以写「都」" if k == len(v) else "过半，可写「多数」，最好直接写占几成" if 2 * k > len(v) else "没过半，不能写「大多数」")


def groups(a):
    by = defaultdict(list)
    for r in load(a.csv, [a.x, a.y, a.by]):
        by[r[a.by]].append((num(r, a.x), num(r, a.y)))
    pooled = corr([p for v in by.values() for p in v])
    print(f"合并：n={sum(map(len, by.values()))}，相关系数 {show(pooled)}")
    flips = []
    for k, v in by.items():
        r = corr(v); print(f"  {k}：n={len(v)}，相关系数 {show(r)}")
        if r is not None and pooled is not None and r * pooled < 0:
            flips.append(k)
    print(f"{len(flips)} 组方向和合并后相反：{flips}；要分组画、分组写" if flips else "没有方向相反的组；仍建议分组看一眼散点")


def unit(a):
    c = Counter(r[a.id] for r in load(a.csv, [a.id]))
    print(f"{sum(c.values())} 行，来自 {len(c)} 个不同的 {a.id}，每个 {min(c.values())} 到 {max(c.values())} 行")
    if max(c.values()) > 1:
        print("同一对象有多行，别把行数当成独立样本数；两个数都写进图注，检验方法也要考虑重复测量")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    for f, opts in ((trend, "x y"), (share, "col"), (groups, "x y by"), (unit, "id")):
        q = s.add_parser(f.__name__); q.add_argument("csv"); q.set_defaults(run=f)
        for o in opts.split():
            q.add_argument("--" + o, required=True, help="列名")
        if f is share:
            q.add_argument("--op", choices=OPS, required=True); q.add_argument("--value", type=float, required=True)
    a = p.parse_args(); a.run(a)


if __name__ == "__main__":
    main()
