# t5-protocol-rfc 方法C（LLM 抽取）人工复核记录

- **复核对象**：`data/llm_output/t5_agent_llm.json`（41 实体 / 31 关系三元组，本次全部复核，超出方案要求的 ≥20 条）
- **复核日期**：2026-10-23；**委托**：Simon Gu；**执行**：ZCode agent（GLM-5.3），逐条与语料原文比对——先程序化预检（evidence 规范化后在 `data/corpus/t5-protocol-rfc/<doc>.txt` 全文做子串匹配），再逐条语义审读；建议教师抽查 5 条即可复核签署
- **判定标准**（对应方案第 66 行"逐条判断抽出的三元组是否被原文支持"）：
  - ✅ **支持**：evidence 是语料原文连续片段，且该片段确实支撑断言；
  - ⚠️ **支持（证据瑕疵）**：断言可在原文找到支撑，但所填 evidence 是改写/省略号拼接/句读改动，非连续原文（按 `_TEMPLATE.json` 口径应计 `missing_evidence`）；
  - ❌ **不支持**：原文不能支撑该断言（关系错用、值域违规、证据属幻觉拼接或字段不存在）。

## 1. 总览

| 判定 | 条数 | 占比 |
|---|---|---|
| ✅ 支持 | 23 | 74.2% |
| ⚠️ 支持（证据瑕疵） | 5 | 16.1% |
| ❌ 不支持 | 3 | 9.7% |

- **断言被原文支持率**（✅+⚠️）：28/31 = **90.3%** —— 与方法C 三元组精确率下界 0.516（抽样金标准口径）方向一致；
- **evidence 为原文连续片段率**：24/31 = 77.4%（7 条非连续：5 条改写/省略、1 条句读截断、1 条幻觉拼接）。

## 2. 逐条记录（31 条）

### rfc8200（11 条）

| # | 三元组 | 判定 | 依据（语料行号） |
|---|---|---|---|
| 1 | RFC 8200 --obsoletes--> RFC 2460 | ✅ | 摘要连续原文 "It obsoletes RFC 2460" |
| 2 | RFC 8200 --specifies--> IPv6 | ✅ | 摘要连续原文 |
| 3 | RFC 8200 --contains--> 章节 3 | ✅ | §3 标题连续原文；**瑕疵备注**：目标实体 label 仅为 "3"，应为 "3. IPv6 Header Format"（可读性） |
| 4 | IPv6 --has_field--> Hop Limit | ✅ | §3 字段说明连续原文 |
| 5 | IPv6 --has_field--> Flow Label | ✅ | §6 标题连续原文；字段亦见 §3 首部图 |
| 6 | IPv6 --has_field--> Payload Length | ✅ | §3 首部图连续原文 |
| 7 | IPv6 --has_field--> Next Header | ✅ | §3 首部图连续原文 |
| 8 | IPv6 --has_extension--> Extension Header | ✅ | §4 标题连续原文 |
| 9 | IPv6 --has_extension--> Hop-by-Hop Options Header | ✅ | §4.3 标题连续原文 |
| 10 | IPv6 --depends_on--> ICMPv6 | ❌ | evidence "ICMPv6 ... is used by IPv6 nodes to report errors…" **非本文原文**（近似 RFC 4443 措辞，属模型拼接幻觉）；本文仅在 928 行把 ICMPv6 列为上层首部示例、1779 行列入参考文献，均不构成 depends_on 支撑 |
| 11 | IPv6 --operates_at--> Internet Protocol | ❌ | evidence 本身是摘要连续原文，但支撑的是 "RFC 8200 specifies IPv6"（#2 已建），**operates_at 的值域应为 Layer**，指向 Protocol 属域值域违规 + 语义错位（IPv6 即 Internet Protocol v6，不"工作于"它） |

### rfc2119（6 条）

| # | 三元组 | 判定 | 依据 |
|---|---|---|---|
| 1 | RFC 2119 --requires--> absolute requirement of the specification | ✅ | §1 MUST 定义段连续原文 |
| 2 | RFC 2119 --requires--> absolute prohibition of the specification | ✅ | §1 MUST NOT 定义段连续原文 |
| 3 | RFC 2119 --requires--> truly optional | ✅ | §1 MAY 定义段连续原文 |
| 4 | absolute requirement of the specification --keyword_of--> MUST | ✅ | 同 #1 段连续原文 |
| 5 | absolute prohibition of the specification --keyword_of--> MUST NOT | ✅ | 同 #2 段连续原文 |
| 6 | truly optional --keyword_of--> MAY | ✅ | 同 #3 段连续原文 |

> 建模备注：把定义短语建成 Obligation 实体是可接受的建模选择，但 label 偏长，可考虑缩短为 "absolute requirement" 等。

### rfc9293（9 条）

| # | 三元组 | 判定 | 依据（语料行号） |
|---|---|---|---|
| 1 | RFC 9293 --obsoletes--> RFC 793 | ⚠️ | 断言成立（28 行 "This document obsoletes RFC 793, as well as…"、4208 行）；evidence 加了句号致非连续（截断改写） |
| 2 | RFC 9293 --cites--> RFC 2119 | ⚠️ | 断言成立（229 行 RFC 2119 关键字用法说明、4448 行规范性引用）；evidence 为通用样板句改写，本文无该连续原文 |
| 3 | RFC 9293 --cites--> RFC 8200 | ⚠️ | 断言成立（452 行伪首部引用、4495 行参考文献）；evidence "IPv6 is described in RFC 8200." 为改写 |
| 4 | TCP --operates_at--> Transport Layer | ⚠️ | 断言成立（150–151 行 "used as a transport protocol"）；evidence "TCP is a transport layer protocol." 为改写概括 |
| 5 | TCP --has_field--> Checksum | ✅ | §3.1 首部图连续原文 "Checksum: 16 bits" |
| 6 | TCP --has_field--> Sequence Number | ✅ | §3.1 首部图连续原文 |
| 7 | TCP --has_field--> Window | ✅ | §3.1 首部图连续原文 |
| 8 | TCP --has_field--> Initial Sequence Number | ❌ | §3.1 首部图只列 "Sequence Number: 32 bits"；ISN 是该字段的初值概念（§3.4.1 "Initial Sequence Number Selection"，92/998 行），**不是独立首部字段**；evidence "Initial Sequence Number (ISN): 32 bits" 亦非原文 |
| 9 | TCP --depends_on--> Internet Protocol | ⚠️ | 断言成立（281–283 行 "TCP segments are sent as internet datagrams. The Internet Protocol (IP) header…"）；evidence 含省略号拼接，非连续原文 |

### rfc768（3 条）

| # | 三元组 | 判定 | 依据 |
|---|---|---|---|
| 1 | UDP --defined_in--> RFC 768 | ✅ | 文档题头连续原文 |
| 2 | UDP --has_field--> Source Port | ✅ | Fields 段连续原文 "Source Port is an optional field" |
| 3 | UDP --has_field--> Checksum | ✅ | Fields 段连续原文 |

### rfc791（2 条）

| # | 三元组 | 判定 | 依据 |
|---|---|---|---|
| 1 | RFC 791 --specifies--> Internet Protocol | ✅ | 题名页连续原文 |
| 2 | Internet Protocol --has_field--> Checksum | ✅ | §3.1 首部说明连续原文 |

## 3. 复核发现与处置

### 3.1 提交要求缺口（本次已修）

- **模型名/版本未留档**：`t5_agent_llm.json` 生成（2026-10-14，Intellect Agent 会话）时未记录底层 LLM 的模型名与版本，现已在 `model` 字段如实标注。**给学生的示范**：提交时必须按 `_TEMPLATE.json` 填写实际所用模型（如 `qwen2.5:7b-instruct`），勿照抄本示例的"未记录"。
- **≥20 条人工复核记录**：原先缺失，即本文件（31/31 全量）。

### 3.2 流水线实现与声明口径不符（**已于 2026-10-23 修复**）

- **原问题**：`kgc/llm.py`（`parse_and_validate`）的 `missing_evidence` 只统计 evidence 为空的条目，未校验"是否语料原文连续片段"，弱于 `_TEMPLATE.json` 声明的口径——流水线报告 `missing_evidence = 0`，而人工复核实为 7 条非连续原文。
- **修法**：`parse_and_validate` 新增 `corpus_text` 参数（`run()` 传入语料全文），evidence 经 `S.norm_label` 归一（NFKC + 空白折叠）后做子串校验；为空**或**非原文子串（改写/省略号拼接/翻译/幻觉句）均计入 `missing_evidence`。条目保留在结果中——与契约措辞"计入 missing_evidence"一致（统计拦截，不物理丢弃，供人工抽检与降权）；不传 `corpus_text` 时退化为只查非空（兼容旧调用）。
- **处置结果**：重跑 `kgc.llm --from-file` 后，`data/extraction/t5-protocol-rfc_llm.json` 的 `missing_evidence` 由 0 → **7**，被拦 7 条与本记录 §2 逐条对应（rfc8200#10；rfc9293#1/2/3/4/8/9）；**entities/relations 字节不变**，故融合、建图、评测产物与全部已发布基线数字（含各 README 与《作业方案》指标表）无需改动。`docs/作业方案.md` 教学结论中"实测拒绝率 0"的表述已同步改为如实口径；`tools/check_doc_consistency.py` 的对应门禁改为仅在文档仍宣称"拒绝率 0"时报警。

### 3.3 抽取质量样本（供讲解"LLM 也会错"）

- 幻觉拼接 1 例（8200#10：把 RFC 4443 风格的句子安到 RFC 8200 头上）；
- 域值域违规 1 例（8200#11：`operates_at` 指向 Protocol 而非 Layer——融合层的类继承感知域值域校验应已将其降权 0.5×，与方法C 精确率下界 0.516 的口径自洽）；
- 概念当字段 1 例（9293#8：ISN 是 Sequence Number 的初值，非独立首部字段）；
- 实体标签可读性 1 例（rfc8200 章节 3 的 label 仅为 "3"）。
