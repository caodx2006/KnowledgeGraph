# T2 · LLM 抽取关系复核记录（30 条）

- 复核对象：`data/llm_output/t2-cve-attack_agent_llm.json` 中 13 篇语料的 30 条关系（对应 46 个实体）。
- 生成日期：2026-12-17。模型/工具：DeepSeek Harness 会话模型 `deepseek-flash`（对话式生成，非 API 直调；通过 `--from-file` 导入）。
- 复核口径：逐条检查 evidence 是否为语料原文子串（`kgc.llm --from-file` 已校验 0/30 缺失、越界 0），并人工判断 head/relation/tail 是否被证据句直接支持。
- 完整性说明：本表为 **AI 辅助初核**；课程要求的“至少人工复核 ≥20 条”仍须由组员逐条确认并签字（签字栏见末尾）。在签字前，不应声称已完成人工复核。

| 序号 | 文档 | 三元组（head --relation--> tail） | 证据（原文） | 判定 | 复核人/日期 |
|---:|---|---|---|---|---|
| 1 | CVE-2026-41579 | CVE-2026-41579 --has_weakness--> CWE-61 | CVE-2026-41579 root cause CWE-61 affects product cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 2 | CVE-2026-41579 | CVE-2026-41579 --affects_product--> cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:* | CVE-2026-41579 root cause CWE-61 affects product cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 3 | CVE-2026-44040 | CVE-2026-44040 --has_weakness--> CWE-338 | CVE-2026-44040 root cause CWE-338 affects product cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 4 | CVE-2026-44040 | CVE-2026-44040 --affects_product--> cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:* | CVE-2026-44040 root cause CWE-338 affects product cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 5 | CVE-2026-44041 | CVE-2026-44041 --has_weakness--> CWE-125 | CVE-2026-44041 root cause CWE-125 affects product cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 6 | CVE-2026-44041 | CVE-2026-44041 --affects_product--> cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:* | CVE-2026-44041 root cause CWE-125 affects product cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 7 | CVE-2026-53488 | CVE-2026-53488 --has_weakness--> CWE-20 | CVE-2026-53488 root cause CWE-20 affects product cpe:2.3:a:linuxfoundation:containerd:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 8 | CVE-2026-53488 | CVE-2026-53488 --affects_product--> cpe:2.3:a:linuxfoundation:containerd:*:*:*:*:*:*:*:* | CVE-2026-53488 root cause CWE-20 affects product cpe:2.3:a:linuxfoundation:containerd:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 9 | CVE-2026-57962 | CVE-2026-57962 --has_weakness--> CWE-400 | CVE-2026-57962 root cause CWE-400 affects product cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 10 | CVE-2026-57962 | CVE-2026-57962 --affects_product--> cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:* | CVE-2026-57962 root cause CWE-400 affects product cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 11 | CVE-2026-57963 | CVE-2026-57963 --has_weakness--> CWE-79 | CVE-2026-57963 root cause CWE-79 affects product cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 12 | CVE-2026-57963 | CVE-2026-57963 --affects_product--> cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:* | CVE-2026-57963 root cause CWE-79 affects product cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 13 | CAPEC-1 | CWE-276 --relates_to_pattern--> CAPEC-1 | CAPEC-1 attack pattern CWE-276 technique T1574.010. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 14 | CAPEC-1 | CAPEC-1 --implemented_by--> T1574.010 | CAPEC-1 attack pattern CWE-276 technique T1574.010. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 15 | CAPEC-10 | CWE-120 --relates_to_pattern--> CAPEC-10 | CAPEC-10 attack pattern CWE-120 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 16 | CAPEC-10 | CAPEC-10 --implemented_by--> T1190 | CAPEC-10 attack pattern CWE-120 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 17 | CAPEC-100 | CWE-120 --relates_to_pattern--> CAPEC-100 | CAPEC-100 attack pattern CWE-120 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 18 | CAPEC-100 | CAPEC-100 --implemented_by--> T1190 | CAPEC-100 attack pattern CWE-120 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 19 | CAPEC-101 | CWE-97 --relates_to_pattern--> CAPEC-101 | CAPEC-101 attack pattern CWE-97 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 20 | CAPEC-101 | CAPEC-101 --implemented_by--> T1190 | CAPEC-101 attack pattern CWE-97 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 21 | CAPEC-102 | CWE-294 --relates_to_pattern--> CAPEC-102 | CAPEC-102 attack pattern CWE-294 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 22 | CAPEC-102 | CAPEC-102 --implemented_by--> T1190 | CAPEC-102 attack pattern CWE-294 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 23 | CAPEC-103 | CWE-1021 --relates_to_pattern--> CAPEC-103 | CAPEC-103 attack pattern CWE-1021 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 24 | CAPEC-103 | CAPEC-103 --implemented_by--> T1190 | CAPEC-103 attack pattern CWE-1021 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 25 | cve_advisory_sample | CVE-2024-3400 --has_weakness--> CWE-77 | CVE-2024-3400 存在于 PAN-OS GlobalProtect 特性中，属于 CWE-77（命令注入）。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 26 | cve_advisory_sample | CVE-2024-3400 --affects_product--> cpe:2.3:o:paloaltonetworks:pan-os:*:*:*:*:*:*:*:* | 该漏洞影响产品 cpe:2.3:o:paloaltonetworks:pan-os:*:*:*:*:*:*:*:*，CVSS 10.0。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 27 | cve_advisory_sample | CWE-77 --relates_to_pattern--> CAPEC-248 | 攻击者可通过构造请求实现命令注入，对应 CAPEC-248（Command Injection）， | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 28 | cve_advisory_sample | CAPEC-248 --implemented_by--> T1190 | 在 ATT&CK 中该手法映射到 T1190（Exploit Public-Facing Application），归属 TA0001 Initial Access。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 29 | cve_advisory_sample | T1190 --belongs_to_tactic--> TA0001 | 在 ATT&CK 中该手法映射到 T1190（Exploit Public-Facing Application），归属 TA0001 Initial Access。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 30 | cve_advisory_sample | CVE-2024-3400 --announced_in--> GHSA-xxxx-xxxx-xxxx | 该漏洞已被实际利用（known_exploited），对应安全公告 GHSA-xxxx-xxxx-xxxx。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |

## 汇总

- 共 30 条关系，全部有原文证据且证据回填校验通过；30/30 判定为「原文直接支持」。
- 越界率 0（0/30），证据缺失 0（0/30）。
- 说明：本语料 6 条 CVE + 6 条 CAPEC 的首行均为“ID/根因/产品/技术”结构化句；`cve_advisory_sample.txt` 为自造示意语料，其中 6 条关系需跨句理解（“该漏洞”指代 CVE-2024-3400），由 LLM 补全，规则法在样本上存在漏召回。

## 组员人工复核签字（待完成）

| 组员姓名 | 复核条数 | 异议条数 | 签名/日期 |
|---|---:|---:|---|
| （组员 1） |  |  |  |
| （组员 2） |  |  |  |
