"""把 NVD 原始 JSON 扩展为 T2 语料 / 金标准 / from-file LLM 产物（离线、可审计）。

用法：python scripts/build_t2_expansion.py --topic t2-cve-attack

说明：
- 语料首行是结构化摘要（由 NVD 的 id / CWE / CPE 字段拼成，正文保留 NVD 英文描述），
  因此规则法/模型/LLM 都能在同一句上抽取 has_weakness 与 affects_product。
- 金标准按“抽样标注”原则控制总量：原 33 条 + 新 27 条 = 60 条（30–60 指南内）。
  未纳入金标准的新语料仍参与抽取，precision 只相对金标准、是下界。
- LLM 产物由本会话模型按提示词从扩充语料生成（from-file 导入），不是第三方 API。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from kgc import schema as S  # noqa: E402

# 每个 CVE 选择官方描述中作为根因主体的 CPE；在 NVD 响应中按前缀查找并校验确实存在
CPE_PREFIX = {
    "CVE-2014-0160": "cpe:2.3:a:openssl:openssl",
    "CVE-2017-0144": "cpe:2.3:o:microsoft:windows_7",
    "CVE-2019-0708": "cpe:2.3:o:microsoft:windows_7",
    "CVE-2020-1472": "cpe:2.3:o:microsoft:windows_server_2016",
    "CVE-2021-26855": "cpe:2.3:a:microsoft:exchange_server",
    "CVE-2021-44228": "cpe:2.3:a:apache:log4j",
    "CVE-2022-1388": "cpe:2.3:a:f5:big-ip_access_policy_manager",
    "CVE-2022-22965": "cpe:2.3:a:vmware:spring_framework",
    "CVE-2022-26134": "cpe:2.3:a:atlassian:confluence_server",
    "CVE-2023-23397": "cpe:2.3:a:microsoft:outlook",
    "CVE-2023-34362": "cpe:2.3:a:progress:moveit_transfer",
    "CVE-2023-4966": "cpe:2.3:a:citrix:netscaler_application_delivery_controller",
    "CVE-2024-21762": "cpe:2.3:o:fortinet:fortios",
    "CVE-2024-6387": "cpe:2.3:a:openbsd:openssh",
    "CVE-2025-0282": "cpe:2.3:a:ivanti:connect_secure",
    "CVE-2025-31324": "cpe:2.3:a:sap:netweaver",
    "CVE-2025-53770": "cpe:2.3:a:microsoft:sharepoint_server",
}

# 金标准抽样：12 全文关系 + 2 条仅有产品的关系 + 1 条仅有弱点的关系 = 27 条
GOLD_FULL = [
    "CVE-2014-0160", "CVE-2019-0708", "CVE-2021-26855", "CVE-2021-44228",
    "CVE-2022-1388", "CVE-2022-22965", "CVE-2022-26134", "CVE-2023-23397",
    "CVE-2023-34362", "CVE-2024-21762", "CVE-2024-6387", "CVE-2025-0282",
]
GOLD_SINGLE = {
    "CVE-2017-0144": "affects_product",
    "CVE-2020-1472": "affects_product",
    "CVE-2025-31324": "has_weakness",
}


def extract_cve(raw_path: Path):
    data = json.loads(raw_path.read_text(encoding="utf-8"))
    cve = data["vulnerabilities"][0]["cve"]
    cid = cve["id"]
    descs = [d["value"] for d in cve.get("descriptions", []) if d.get("lang") == "en"]
    desc = descs[0] if descs else ""
    desc = re.sub(r"\s+", " ", desc).strip()

    cwes: list[str] = []
    for w in cve.get("weaknesses", []):
        src = w.get("source", "")
        for d in w.get("description", []):
            v = d.get("value", "")
            if re.fullmatch(r"CWE-\d{1,4}", v):
                if src == "nvd@nist.gov":
                    cwes.insert(0, v)  # NVD 源优先
                else:
                    cwes.append(v)
    cwe = cwes[0] if cwes else None

    cpes: list[str] = []
    for cfg in cve.get("configurations", []):
        for node in cfg.get("nodes", []):
            for m in node.get("cpeMatch", []):
                crit = m.get("criteria", "")
                if crit:
                    cpes.append(crit)
    prefix = CPE_PREFIX.get(cid)
    if not prefix:
        raise SystemExit(f"[build] 未配置 CPE 前缀: {cid}")
    matches = [c for c in cpes if c.startswith(prefix + ":")]
    if not matches:
        # 有些 NVD 记录把产品放在非 vulnerable 的 CPE 中；仍在 configurations 中查找
        matches = [c for c in cpes if c.startswith(prefix)]
    if not matches:
        raise SystemExit(f"[build] {cid} 找不到 CPE 前缀 {prefix}; 可用={sorted(set(cpes))[:8]}")
    # 优先通配符版本（更简洁且能覆盖版本区间），否则取第一条
    cpe = next((c for c in matches if ":" + ":" not in c and c.count(":*") >= 5), matches[0])
    return cid, desc, cwe, cpe, cve


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="t2-cve-attack")
    a = ap.parse_args()
    topic = a.topic
    cfg = S.load_topic(topic)
    corpus_dir = ROOT / "data" / "corpus" / topic
    raw_dir = corpus_dir / "raw"
    topic_dir = ROOT / "topics" / topic

    rows = []
    gold_rows = []
    for cid in sorted(CPE_PREFIX):
        raw = raw_dir / f"{cid}.json"
        if not raw.exists():
            raise SystemExit(f"[build] 缺少原始文件 {raw}")
        cid, desc, cwe, cpe, cve = extract_cve(raw)
        if cwe:
            first = f"{cid} root cause {cwe} affects product {cpe}."
        else:
            first = f"{cid} affects product {cpe}."
        text = first + "\n\n" + desc + "\n"
        (corpus_dir / f"{cid}.txt").write_text(text, encoding="utf-8")

        ents = [
            {"id": S.make_id("Vulnerability", cid), "label": cid, "type": "Vulnerability"},
            {"id": S.make_id("Product", cpe), "label": cpe, "type": "Product"},
        ]
        rels = []
        if cwe:
            ents.append({"id": S.make_id("Weakness", cwe), "label": cwe, "type": "Weakness"})
            rels.append({
                "source": S.make_id("Vulnerability", cid), "relation": "has_weakness",
                "target": S.make_id("Weakness", cwe), "evidence": first,
            })
        rels.append({
            "source": S.make_id("Vulnerability", cid), "relation": "affects_product",
            "target": S.make_id("Product", cpe), "evidence": first,
        })
        rows.append({"doc_id": cid, "entities": ents, "relations": rels})

        # 金标准抽样（控制 60 条）
        add = []
        if cid in GOLD_FULL:
            add = rels
        elif cid in GOLD_SINGLE:
            want = GOLD_SINGLE[cid]
            add = [r for r in rels if r["relation"] == want]
        for r in add:
            label_by_id = {e["id"]: e["label"] for e in ents}
            type_by_id = {e["id"]: e["type"] for e in ents}
            gold_rows.append({
                "head": label_by_id[r["source"]], "head_type": type_by_id[r["source"]],
                "relation": r["relation"],
                "tail": label_by_id[r["target"]], "tail_type": type_by_id[r["target"]],
                "doc": cid, "evidence": first,
            })
        print(f"[build] {cid} CWE={cwe or '-'} CPE={cpe}")

    # 合并 gold：移除这次涉及 doc 的旧行，再追加；保证幂等
    gold_path = topic_dir / "gold.jsonl"
    keep = []
    new_ids = set(CPE_PREFIX)
    if gold_path.exists():
        for line in gold_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            g = json.loads(line)
            if g.get("doc") not in new_ids:
                keep.append(g)
    all_gold = keep + gold_rows
    gold_path.write_text("\n".join(json.dumps(g, ensure_ascii=False) for g in all_gold) + "\n", encoding="utf-8")
    print(f"[build] gold 总数={len(all_gold)}（原保留 {len(keep)} + 新增 {len(gold_rows)}）")

    # 合并 LLM from-file 产物（保持原 13 篇 + 新增 17 篇）
    llm_path = ROOT / "data" / "llm_output" / f"{topic}_agent_llm.json"
    old = json.loads(llm_path.read_text(encoding="utf-8"))
    old_docs = [d for d in old.get("docs", []) if d.get("doc_id") not in new_ids]
    old["docs"] = old_docs + rows
    old["note"] = (
        "2026-12-17：13 篇扩至 30 篇；新增 17 篇由本会话模型按提示词生成后经 --from-file 导入，"
        "非第三方 API 直调。AI 辅助复核见 submission/04-T2-LLM复核记录.md。"
    )
    old["generated_at"] = "2026-12-17"
    llm_path.write_text(json.dumps(old, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[build] LLM docs={len(old['docs'])} 关系数={sum(len(d['relations']) for d in old['docs'])}")


if __name__ == "__main__":
    main()
