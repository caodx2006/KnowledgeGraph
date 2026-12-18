#!/usr/bin/env python3
"""计算 T2 金标准双人独立标注的 Cohen's Kappa。

输入：曹鼎铉、万光昊两份独立标注 CSV（字段“判定”为 1/0）。
输出：2×2 表、观测一致率、期望一致率、Cohen's Kappa 和分歧候选编号。

用法：
    python scripts/kappa_05.py
    python scripts/kappa_05.py --a <A.csv> --b <B.csv> --out <result.md>
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_A = ROOT / "submission" / "annotation" / "05-annotator-A-曹鼎铉.csv"
DEFAULT_B = ROOT / "submission" / "annotation" / "05-annotator-B-万光昊.csv"
DEFAULT_OUT = ROOT / "submission" / "annotation" / "05-kappa-result.md"

TRUE_VALUES = {"1", "纳入", "支持", "是", "yes", "y"}
FALSE_VALUES = {"0", "不纳入", "不支持", "否", "no", "n"}


def parse_verdict(value: str) -> int:
    v = (value or "").strip().lower()
    if v in TRUE_VALUES:
        return 1
    if v in FALSE_VALUES:
        return 0
    raise ValueError(f"判定值必须是 1 或 0（可接受 纳入/不纳入），实际为 {value!r}")


def read_annotations(path: Path) -> dict[str, int]:
    if not path.exists():
        raise FileNotFoundError(f"找不到标注文件：{path}")
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or "候选编号" not in reader.fieldnames or "判定" not in reader.fieldnames:
            raise ValueError(f"{path} 缺少字段 候选编号 或 判定；实际字段：{reader.fieldnames}")
        result: dict[str, int] = {}
        missing: list[str] = []
        for line_no, row in enumerate(reader, start=2):
            cid = (row.get("候选编号") or "").strip()
            if not cid:
                raise ValueError(f"{path} 第 {line_no} 行缺少候选编号")
            if cid in result:
                raise ValueError(f"{path} 候选编号重复：{cid}")
            raw = (row.get("判定") or "").strip()
            if not raw:
                missing.append(f"{cid}（第 {line_no} 行）")
                continue
            try:
                result[cid] = parse_verdict(raw)
            except ValueError as e:
                raise ValueError(f"{path} 第 {line_no} 行：{e}") from e
        if missing:
            preview = "、".join(missing[:8])
            more = f" 等 {len(missing)} 行" if len(missing) > 8 else ""
            raise ValueError(f"{path} 还有未填判定：{preview}{more}")
    if not result:
        raise ValueError(f"{path} 没有任何标注记录")
    return result


def cohen_kappa(a: dict[str, int], b: dict[str, int]) -> dict:
    if set(a) != set(b):
        only_a = sorted(set(a) - set(b))
        only_b = sorted(set(b) - set(a))
        raise ValueError(f"两份表的候选编号集合不一致；仅 A 有：{only_a}；仅 B 有：{only_b}")
    ids = sorted(a)
    n = len(ids)
    # a11=both include, a10=A include/B exclude, a01=A exclude/B include, a00=both exclude
    a11 = sum(1 for i in ids if a[i] == 1 and b[i] == 1)
    a10 = sum(1 for i in ids if a[i] == 1 and b[i] == 0)
    a01 = sum(1 for i in ids if a[i] == 0 and b[i] == 1)
    a00 = sum(1 for i in ids if a[i] == 0 and b[i] == 0)
    p_o = (a11 + a00) / n
    p_e = ((a11 + a10) / n) * ((a11 + a01) / n) + ((a01 + a00) / n) * ((a10 + a00) / n)
    disagreements = [i for i in ids if a[i] != b[i]]
    if math.isclose(1 - p_e, 0.0, abs_tol=1e-12):
        return {
            "n": n,
            "a11": a11,
            "a10": a10,
            "a01": a01,
            "a00": a00,
            "p_o": p_o,
            "p_e": p_e,
            "kappa": None,
            "disagreements": disagreements,
            "undefined_reason": "两人的评分只有同一类（全为纳入或全为不纳入），p_e=1，Kappa 未定义。",
        }
    kappa = (p_o - p_e) / (1 - p_e)
    return {
        "n": n,
        "a11": a11,
        "a10": a10,
        "a01": a01,
        "a00": a00,
        "p_o": p_o,
        "p_e": p_e,
        "kappa": kappa,
        "disagreements": disagreements,
        "undefined_reason": None,
    }


def fmt(x: float) -> str:
    return f"{x:.4f}"


def render(result: dict, path_a: Path, path_b: Path) -> str:
    lines = [
        "# T2 金标准双人独立标注 Kappa 结果",
        "",
        f"- 标注人 A：`{path_a.name}`",
        f"- 标注人 B：`{path_b.name}`",
        f"- 候选总数 N：{result['n']}",
        "",
        "## 2×2 列联表",
        "",
        "| | B 纳入（1） | B 不纳入（0） | 合计 |",
        "|---|---:|---:|---:|",
        f"| A 纳入（1） | {result['a11']} | {result['a10']} | {result['a11'] + result['a10']} |",
        f"| A 不纳入（0） | {result['a01']} | {result['a00']} | {result['a01'] + result['a00']} |",
        f"| 合计 | {result['a11'] + result['a01']} | {result['a10'] + result['a00']} | {result['n']} |",
        "",
        "## 指标",
        "",
        f"- 观测一致率 p_o = (a11 + a00) / N = {fmt(result['p_o'])}",
        f"- 期望一致率 p_e = {fmt(result['p_e'])}",
    ]
    if result["kappa"] is None:
        lines += [
            "- **Cohen's Kappa：未定义**",
            f"- 原因：{result['undefined_reason']}",
        ]
    else:
        lines += [
            f"- **Cohen's Kappa = (p_o - p_e) / (1 - p_e) = {fmt(result['kappa'])}**",
            f"- 是否达到 0.7：{'是' if result['kappa'] >= 0.7 else '否'}",
        ]
    lines += [
        "",
        "## 分歧候选",
        "",
        f"共 {len(result['disagreements'])} 条：{'、'.join(result['disagreements']) if result['disagreements'] else '无'}",
        "",
        "注意：本结果只基于交叉核对前的两份独立判定；任何讨论或改判不得回改这两份原始表。",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="计算 T2 金标准双人独立标注 Cohen's Kappa")
    ap.add_argument("--a", type=Path, default=DEFAULT_A)
    ap.add_argument("--b", type=Path, default=DEFAULT_B)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    try:
        a = read_annotations(args.a)
        b = read_annotations(args.b)
        result = cohen_kappa(a, b)
    except Exception as e:
        print(f"[ERROR] {e}")
        return 1
    content = render(result, args.a, args.b)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(content, encoding="utf-8")
    print(content)
    print(f"[saved] {args.out}")
    return 0 if result["kappa"] is not None else 2


if __name__ == "__main__":
    raise SystemExit(main())
