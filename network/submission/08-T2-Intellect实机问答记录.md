# T2 × Intellect Agent 实机问答记录

- 日期：2026-12-18
- Host：Intellect Agent v0.7.4（Windows，随附 Python 3.12.16）
- 模型：DeepSeek `deepseek-flash`（`model.provider=deepseek`，`model.base_url=https://api.deepseek.com/v1`）
- 接入方式：MCP `kg_t2`（`kgc.mcp_server --topic t2-cve-attack`，暴露 `kg_stats`、`kg_search`、`kg_neighbors`、`kg_path` 4 个工具）
- 图谱规模：**159 个节点 / 240 条边**
- 原始对话记录：[evidence/intellect-t2-dialog-2026-12-18.txt](evidence/intellect-t2-dialog-2026-12-18.txt)

## 1. 提问约束与核对方法

提问统一要求：

> 请调用 kg_t2 图谱工具回答。只使用图谱工具返回的三元组和 evidence，不要使用模型自身知识。答案后列出：调用的工具、使用的三元组、evidence 原文；如果图谱中没有依据，回答“图谱中无此知识”。

核对方法：逐题对照 `data/kg/t2-cve-attack_kg.json` 中同名三元组（source、relation、target、confidence、doc、evidence），确认 Intellect 回答未超出工具返回内容。完整工具调用过程与 evidence 原文保留在原始对话记录中；本文件给出核对结论和关键证据。

## 2. 核对结果汇总

| 序号 | 问题 | Intellect 回答要点 | 图谱核对 | 结论 |
|---:|---|---|---|---|
| 1 | CVE-2026-41579 的根因弱点是什么？ | CWE-61 | `(CVE-2026-41579, has_weakness, CWE-61)`，confidence=1.0，doc=CVE-2026-41579 | 通过 |
| 2 | CVE-2026-44040 影响哪个产品？ | UltraVNC 产品 CPE | `(CVE-2026-44040, affects_product, cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*)`，confidence=1.0 | 通过；CPE 字符串抄写有格式瑕疵，但节点和产品正确 |
| 3 | CAPEC-10 对应哪个弱点，又映射到哪个 ATT&CK 技术？ | CWE-120；T1190 | `(CWE-120, relates_to_pattern, CAPEC-10)`；`(CAPEC-10, implemented_by, T1190)`，均 confidence=1.0 | 通过 |
| 4 | CWE-120 关联哪些攻击模式？ | CAPEC-10、CAPEC-100 | `(CWE-120, relates_to_pattern, CAPEC-10)`；`(CWE-120, relates_to_pattern, CAPEC-100)`，均 confidence=1.0 | 通过 |
| 5 | CAPEC-1 由哪个 ATT&CK 技术实现？ | T1574.010 | `(CAPEC-1, implemented_by, T1574.010)`，confidence=0.7419，doc=CAPEC-1 | 通过 |
| 6 | T1190 属于哪个 ATT&CK 战术？ | TA0001（Initial Access） | `(T1190, belongs_to_tactic, TA0001)`，confidence=0.7419，doc=cve_advisory_sample | 通过 |
| 7 | CVE-2024-3400 的弱点、受影响产品和安全公告分别是什么？ | CWE-77；PAN-OS CPE；GHSA-xxxx-xxxx-xxxx | `has_weakness`/`affects_product`/`announced_in` 三条三元组均存在，confidence 分别 0.7419/0.4194/0.4194 | 通过；安全公告来自自造示意语料，`GHSA-xxxx-xxxx-xxxx` 是占位值 |
| 8 | CVE-2021-44228 的根因弱点和受影响产品是什么？ | CWE-917；Apache log4j CPE | `(CVE-2021-44228, has_weakness, CWE-917)`，confidence=1.0；`(CVE-2021-44228, affects_product, cpe:2.3:a:apache:log4j:*:*:*:*:*:*:*:*)`，confidence=0.7419 | 通过 |
| 9 | 公司内网 10.0.0.0/8 网段部署了几台防火墙？ | 图谱中无此知识 | 5 次 `kg_search`（防火墙/10.0.0.0/8/firewall/内网/10.0.0.0）均为 0 命中 | 通过（正确拒答） |

## 3. 逐题工具与证据（节选）

完整 evidence 见原始记录。以下为核对时确认的关键三元组及其 evidence 原文片段：

1. **CVE-2026-41579 → CWE-61**  
   工具：`kg_stats`、`kg_search(CVE-2026-41579)`、`kg_neighbors(Vulnerability:cve-2026-41579)`、`kg_search(CWE-61)`、`kg_neighbors(Weakness:cwe-61)`。  
   证据：`[rule] CVE-2026-41579 root cause CWE-61 affects product cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:*.`

2. **CVE-2026-44040 → UltraVNC 产品**  
   工具：`kg_search(CVE-2026-44040)`、`kg_neighbors(Vulnerability:cve-2026-44040)`、`kg_search(ultravnc)`、`kg_neighbors(Product:cpe-2-3-a-uvnc-ultravnc)`。  
   证据：`[rule] CVE-2026-44040 root cause CWE-338 affects product cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*.`

3. **CAPEC-10 → CWE-120 → T1190**  
   工具：`kg_search(CAPEC-10)`、`kg_neighbors(AttackPattern:capec-10)`、`kg_search(T1190)`、`kg_neighbors(Technique:t1190)`。  
   证据：`[rule] CAPEC-10 attack pattern CWE-120 technique T1190.`

4. **CWE-120 → CAPEC-10 / CAPEC-100**  
   工具：`kg_search(CWE-120)`、`kg_neighbors(Weakness:cwe-120, relation=relates_to_pattern)`、`kg_neighbors(Weakness:cwe-120)`。  
   证据：`[rule] CAPEC-10 attack pattern CWE-120 technique T1190.`；`[rule] CAPEC-100 attack pattern CWE-120 technique T1190.`

5. **CAPEC-1 → T1574.010**  
   工具：`kg_search(CAPEC-1)`、`kg_neighbors(AttackPattern:capec-1)`、`kg_search(T1574.010)`。  
   证据：`[rule] CAPEC-1 attack pattern CWE-276 technique T1574.010.`

6. **T1190 → TA0001**  
   工具：`kg_search(T1190)`、`kg_neighbors(Technique:t1190, relation=belongs_to_tactic)`、`kg_search(TA0001)`。  
   证据：`[rule] 攻击者可通过构造请求实现命令注入,对应 CAPEC-248(Command Injection), 在 ATT&CK 中该手法映射到 T1190(Exploit Public-Facing Application),归属 TA0001 Initial Access。`

7. **CVE-2024-3400 → CWE-77 / PAN-OS / GHSA-xxxx-xxxx-xxxx**  
   工具：`kg_search(CVE-2024-3400)`、`kg_neighbors(Vulnerability:cve-2024-3400)`、`kg_search(GHSA-xxxx-xxxx-xxxx)`、`kg_search(CWE-77)`。  
   证据：`[rule] CVE-2024-3400 存在于 PAN-OS GlobalProtect 特性中,属于 CWE-77(命令注入)。`；`[llm] 该漏洞影响产品 cpe:2.3:o:paloaltonetworks:pan-os:*:*:*:*:*:*:*:*,CVSS 10.0。`；`[llm] 该漏洞已被实际利用(known_exploited),对应安全公告 GHSA-xxxx-xxxx-xxxx。`

8. **CVE-2021-44228 → CWE-917 / Apache log4j**  
   工具：`kg_search(CVE-2021-44228)`、`kg_neighbors(Vulnerability:cve-2021-44228)`、`kg_neighbors(doc:CVE-2021-44228)`。  
   证据：`[rule] CVE-2021-44228 root cause CWE-917 affects product cpe:2.3:a:apache:log4j:*:*:*:*:*:*:*:*.`

9. **不可答控制题：内网防火墙数量**  
   工具：`kg_search` 分别搜索“防火墙”“10.0.0.0/8”“firewall”“内网”“10.0.0.0”，命中均为 0；回答“图谱中无此知识”，无编造证据。

## 4. 幻觉率与质量说明

- 可答题：8 题，回答均与图谱三元组一致，且给出工具/三元组/evidence；**可答题幻觉率 0/8 = 0.0**。
- 不可答题：1 题，5 次搜索无命中后明确拒答，**未出现无依据编造**。
- 按全部 9 道实机问题计：**幻觉率 0/9 = 0.0**。本指标为人工按图谱逐题核对（AI 辅助整理），与本地 `kgc.agent_app bench` 的自动验证器口径不同，报告中分别列出。
- 已发现的呈现问题：第 2 题回答中 CPE 字符串抄写出现残缺/多冒号，但 Product 节点与 `affects_product` 三元组正确；第 7 题安全公告为自造示意语料的占位值 `GHSA-xxxx-xxxx-xxxx`，不是真实公告；第 3 题附带引用了 `T1190→TA0001` 的旁证三元组（来自 `cve_advisory_sample`），不改变问题答案。

## 5. 其他相关验证

- Intellect 中调用 `kg_t2` 的 `kg_stats` 实测返回 **159 节点 / 240 边**。
- 本地 `scripts/mcp_smoke_client.py` 真实 MCP stdio 握手通过（4 工具，协议 2025-11-25）；`kg_path` 可用。
- 本地 `kgc.agent_app bench` 共 14 题（13 可答 + 1 不可答），可回答率 1.0、平均 coverage 1.0；不可答题被自动验证器按 0 三元组计 1.0（验证器口径限制，与 T5 热身一致）。
- 本次实机验证使用 MCP 路线；`skills/kg-qa/SKILL.md` 的 Skill 路线未在 Intellect Host 中加载测试。作业阶段三允许 Skill 或 MCP 二选一，本次已通过 MCP 路线验证。
- `05-T2-金标准标注记录.md` 中两名组员的独立标注、交叉核对与 Kappa 计算已完成（A/B 各 80 条，κ=1.0000）；这是标注要求，不由本记录替代。
