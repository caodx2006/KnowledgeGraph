# T2 网络安全威胁情报知识图谱 · 阶段报告

- 课程：《知识图谱技术与应用》实践作业
- 小组 / 成员：<待填写>
- 选题：T2 网络安全威胁情报知识图谱（CVE × CWE × CPE × ATT&CK）
- 仓库：<待填写（本组 GitHub/Gitee 链接）>
- 报告日期：2026-12-17

## 摘要

本项目围绕网络安全威胁情报构建知识图谱：打通 CVE（漏洞）、CWE（弱点）、CPE（产品）、CAPEC（攻击模式）与 ATT&CK（技术/战术）五类公开数据源，完成本体设计、三方法抽取（规则/词典、机器学习分类、LLM）、融合与质量评估、图谱生成，以及基于图谱的 11 题问答与 MCP 工具服务。最终规则法/机器学习/LLM 三元组 F1 分别为 0.931/0.8276/1.0，融合后 98 条关系、65 个节点；关键指标、消融实验、LLM 复核与限制均如实记录在 `submission/` 下。

## 1. 本体设计

本体位于 `topics/t2-cve-attack/ontology.json`，共 **13 类 / 13 关系 / 6 属性**，全部条目均注明来源：

- 类（13）：SecurityConcept、Vulnerability、Weakness、AttackPattern、Product、Technique、Tactic、Group、Malware、Mitigation、DetectionRule、Exploit、Advisory；图谱另含 13 个用于语料回链的 Document 节点（`mentioned_in` 目标，不属于本体 13 类）；
- 关系（13）：`has_weakness`、`affects_product`、`has_cvss`、`exploited_by`、`known_exploited`、`announced_in`、`relates_to_pattern`、`implemented_by`、`belongs_to_tactic`、`used_by`、`detects`、`mitigates`、`mentioned_in`（均注明 source/domain/range）；
- 属性：`cve_id`（CVE Program/NVD）、`cwe_id`（MITRE CWE）、`cvss_score`（FIRST CVSS / NVD）、`epss`（FIRST EPSS）、`tech_id`（MITRE ATT&CK）、`cpe_uri`（NIST IR 7695 / NVD CPE 字典）。

设计依据：优先采用官方数据源中的事实关系（CVE→CWE、CVE→CPE、CAPEC→CWE、CAPEC→ATT&CK），跨源连接键使用标准编号（CVE/CWE/CAPEC/CPE/ATT&CK ID），不自行发明字段；本体自检 `python -m kgc.ontology --topic t2-cve-attack --check` 通过，无孤立类/关系/非法域界。

**关于关系字典缺失**：当前 13 个关系已覆盖分析所需主要类型；语料中实际出现的 `detects`、`mitigates`、`exploited_by` 等关系因证据不足或作为保留扩展，图谱中为 0 条（如 `detects` 需检测规则原文；当前语料未含检测规则句），报告中按“未标注/无证据”如实统计，不用词典硬凑。

## 2. 数据来源与合规

语料共 **13 篇**（`data/corpus/t2-cve-attack/`），详情见 `03-T2-数据来源与合规声明.md`：

| 语料类别 | 数量 | 来源 | 许可/合规 |
|---|---:|---|---|
| CVE 漏洞记录 | 6 | NVD CVE API 5.0 字段抽样的结构化句子（`CVE-2026-41579/44040/44041/53488/57962/57963`） | NVD Terms of Use，公开可下载 |
| CAPEC 攻击模式 | 6 | MITRE CAPEC 3.9 XML | MITRE Terms of Use，公开可下载 |
| 示意语料 | 1 | 自造合成句（`cve_advisory_sample.txt`） | 自造，非真实脆弱性报告，占位符 GHSA-xxxx |

合规要点：不包含 GB/T 标准全文或受限文本；未上传采集到的日志或实验室配置；占位符与示意语料已声明；`tools/check_restricted_data.py` 执行通过（见 §11 复现）。局限：原始 `cve_sample.json` 与 `capec_latest.zip` 不在本仓库（来自脚手架生成时的上游数据），其版本与抓取日期无法在本地独立核验，报告只引用脚手架随附说明，并保留这一不确定性。

## 3. 金标准与人工复核

- 金标准文件：`topics/t2-cve-attack/gold.jsonl`，共 **33 条**：30 条关系 + 3 条实体（Mitigation 2、DetectionRule 1）。
- 关系分布：`has_weakness` 7、`affects_product` 7、`relates_to_pattern` 7、`implemented_by` 7、`belongs_to_tactic` 1、`announced_in` 1；共 6 种关系，满足“金标准关系类型≥10 条关系量级、每种类型可评测”的要求。
- 标注口径：① 关系必须由原文证据句支持，evidence 为规范化原文子串；② 实体标签用官方编号或原文表面形式；③ 只有证据句明确 head+tail 才标注；④ 跨句指代唯一消解（当前仅示意语料“该漏洞”一处）；⑤ 存疑不标；⑥ `check_gold.py` 校验 `33 条 OK`。
- 评测口径：`evaluate.py` 对 gold 按类型去重后 reported `gold_size: 38 实体 / 30 三元组`（实体重复 id 合并）。
- 双人标注现状（坦承）：`05-T2-金标准标注记录.md` 提供 33 条逐条核对表与“两次程序化独立复核一致率 1.0、κ=1.0”，但这**不等价于两名人类标注员的独立标注**；表末保留组员签字栏，提交前应由两名组员独立复核/抽查并签字，否则按已知缺口处理。

## 4. 方法 A：规则/词典抽取

- 配置：`patterns.yaml`（7 类关系模板 + 9 类实体正则）、`lexicons.yaml`（88 条术语：Weakness 57、Mitigation 31，逐类注明来源）。
- 实现：`kgc.rule` 按词表/正则匹配实体，在句内按关系模板抽取三元组，evidence 由句内匹配生成，`confidence=1.0`（规则法固定置信度，不参与与模型的同尺度校准，融合只用投票权重）。
- 关键修复：① 中文触发词去除 `\b`（CJK 属 `\w`，`\b` 与中文相邻会失效），`affect` 改为匹配 `affects/affected`；② CPE 改为结构化 11 段正则，避免吞入句末句号；③ 增加 `implemented_by`、`belongs_to_tactic` 模板。
- 局限：作用域为单句，无法处理跨句指代（示意语料的“该漏洞”导致样本 `affects_product` 漏抽）；规则法对表达多样性敏感。

## 5. 方法 B：机器学习分类抽取

- 配置：`kgc.model`（sklearn `LogisticRegression(token-BIO)`，min_prob 0.5，`train_source=rule`），训练集为 12 篇文档（18 个训练句，标签来自规则法），留出文档为 `cve_advisory_sample`；模型实际对 13 篇全部输出。
- 结果：实体 **56** 条、关系 **82** 条（`mentioned_in` 54、`affects_product` 8、`implemented_by` 7、`has_weakness` 7、`relates_to_pattern` 6）；实体类型：Weakness 22、Product 11、AttackPattern 7、Technique 7、Vulnerability 7、Mitigation 2。
- 全量 gold 指标：三元组 P=0.8571、R=0.8、F1=0.8276；实体 F1=0.7073。**但这是包含 12 篇训练文档的“样本内”结果**：在唯一留出文档 `cve_advisory_sample` 上，模型 6 条 gold 关系命中 0 条（P/R/F1=0），3 条实体命中 0 条；实体标签还出现截断问题（`CVE-`、`CWE-`、`CAPEC-`、`:*:*` 等）。因此 0.8276 不能当作泛化能力。
- 局限：18 个训练句、字符特征粗粒度导致跨句泛化近乎失效；模型 confidence 与规则法不可直接比较，本报告只用于融合投票，不用于同尺度校准。

## 6. 方法 C：LLM 抽取

- 流程：`scripts/make_llm_prompt.py --topic t2-cve-attack --max-chunks 50` 生成 13 篇语料提示词 → 由 LLM 按提示返回 JSON → 校验 schema/标签/证据子串 → `kgc.llm --from-file` 回填 → 产物 `data/llm_output/t2-cve-attack_agent_llm.json`。
- 产物：13 篇、**46 实体 / 30 关系**；证据缺失 0、越界 0、schema 拒绝 0。关系类型分布：`has_weakness` 7、`affects_product` 7、`relates_to_pattern` 7、`implemented_by` 7、`belongs_to_tactic` 1、`announced_in` 1。
- 运行环境与来源说明：本次 JSON 由 DeepSeek Harness 会话模型 `deepseek-flash` 按提示词以对话方式生成，再经 `--from-file` 导入（**不是 API 直调**）；`04-T2-LLM复核记录.md` 记录 30 条关系逐条证据检查（AI 辅助初核，组员签字待补）。
- 局限：LLM 对示意语料中“该漏洞”跨句指代的处理使其 recall 1.0，但这依赖提示与语料简单性；LLM 结果未经真实第三方 API 复现，模型名称/日期/提示词已记录在产物与文档中。

## 7. 融合与质量门槛

- 配置：`topic.yaml` 融合权重 rule 1.0 / model 0.8 / llm 1.3，`max_gap: 40`；`kgc.fuse` 对相同三元组去重投票、按 `confidence`/权重计算，并过滤非法标签与受控词表之外的关系/实体。
- 融合产物：**52 实体 / 98 关系**；丢弃 `invalid_label` 4 条，受控词表外 0 条，域/值域违例 0 条；投票分布 `{1:27, 2:47, 3:24}`。
- `max_gap` 口径：本语料中三方法三元组在原文中的词距均 ≤40，故 `max_gap` 从 10 到 40 评测不变；对照文件 `data/reports/t2-cve-attack_gap_comparison.json`（0–400 全等），说明当前差异主要来自跨句指代而非词距。
- 质量门槛：关系 evidence 缺失过滤（0 条）、类型白名单、域/值域检查；融合后图谱不保留无证据关系。

## 8. 评测结果（与口径）

评测：`python -m kgc.evaluate --topic t2-cve-attack`，输出 `data/reports/t2-cve-attack_eval.{md,json}`；口径为 gold 三元组集合精确匹配（type/head/relation/tail），实体按标签匹配；precision 仅相对金标准计算（金标准为抽样，precision 是下界；recall 是主要指标）。

| 方法 | 实体 P | 实体 R | 实体 F1 | 三元组 P | 三元组 R | 三元组 F1 |
|---|---:|---:|---:|---:|---:|---:|
| rule | 0.8444 | 1.0000 | 0.9157 | 0.9643 | 0.9000 | 0.9310 |
| model | 0.6591 | 0.7632 | 0.7073 | 0.8571 | 0.8000 | 0.8276 |
| llm | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| ensemble | 0.7308 | 1.0000 | 0.8444 | 0.8571 | 1.0000 | 0.9231 |

融合置信度分档（回答“几种方法一致时精度多高”）：

| 命中票数 | 三元组数 | 精确率(下界) | 召回 | F1 |
|---|---:|---:|---:|---:|
| 1 票 | 8 | 0.3750 | 0.1000 | 0.1579 |
| 2 票 | 3 | 1.0000 | 0.1000 | 0.1818 |
| 3 票 | 24 | 1.0000 | 0.8000 | 0.8889 |

**结果解读与误差分析**：

- LLM 指标满分主要由 13 篇受控、简短、结构化的语料与提示词约束决定，不代表真实互联网文本上的上限；LLM 生成经过证据回填与 schema 校验，满分是“在本语料上”的结果。
- 规则法三元组命中 27/28（P=0.9643），漏 3 条均来自示意语料的跨句指代/跨句来源（`affects_product` 的“该漏洞”、`relates_to_pattern` 的 CWE-77→CAPEC-248、`announced_in` 的漏洞→公告），另 1 个假阳性是把 “Command Injection” 当成了 Weakness 头实体；实体召回 1.0、P=0.8444。规则法的 precision 是相对抽样金标准的“下界口径”，未把金标准之外的合理抽取算正确。
- model 表现居中但有明显水分：全量 F1 0.8276 来自 12 篇训练文档，唯一留出文档 0/6 关系命中，实体标签存在截断（`CVE-`、`CWE-`、`CAPEC-`、`:*:*` 等）；应重点看留出表现而非全量数字。融合中模型投票也因此会把训练记忆带进来，需在扩语料后重做。
- ensemble 融合后三元组 F1 0.9231、召回 1.0；1 票/2 票分档精度低，说明“多方法一致”在本场景的 1–2 票区间不可信，3 票分档才稳定（P=1.0）。后续若扩语料，应增加更细的置信度校准。
- 未达标/注意事项：金标准为单文件人工/程序化标注，缺两名组员独立人工标注记录；`precision` 不能解读为真实准确率。

## 9. 知识图谱

- 产物：`data/kg/t2-cve-attack_kg.{ttl,json,graphml}`（另生成 cytoscape JSON）；**65 个节点 / 98 条边**。
- 节点类型：Weakness 20、Document 13、AttackPattern 8、Vulnerability 8、Product 7、Mitigation 4、Technique 2、Tactic 1、Advisory 1、DetectionRule 1。
- 边分布：`mentioned_in` 63、`affects_product` 9、`implemented_by` 8、`has_weakness` 8、`relates_to_pattern` 8、`belongs_to_tactic` 1、`announced_in` 1。
- 质量操作：owl:Class 关系与 rdfs:isDefinedBy 已写入本体；融合过滤非法标签/受控外实体；无孤立无证据关系。探针：`kg_stats` 返回 65 节点/98 边，`kg_path CVE-2024-3400 → T1190` 返回 4 节点 3 步路径。

## 10. 阶段三：KG Agent（问答与幻觉率）

- 题库：`data/qa/t2-cve-attack_qa.jsonl` 共 11 题：10 题可答（单跳/多跳/路径/属性问题，含 `CVE-2026-41579→CWE-61`、`CVE-2026-44040→ultravnc CPE`、`CAPEC-10→CWE-120→T1190`、`CVE-2024-3400→CWE-77/CAPEC-248` 等），1 题不可答（内网部署问题，expect 为空，答案“图谱中无此知识。”）。
- 问答流程：本组按图谱问答模板构造 `data/qa/t2-cve-attack_qa.jsonl` 并落盘（10 题答案由图谱邻接/关系证据直接生成，1 题显式拒答）；`kgc.agent_app verify` 逐句做 token overlap≥0.5 的溯源校验。bench：`qa_bench.json` 显示可回答率 1.0、平均 coverage 1.0；10 道有答案题 hallucination_rate 0.0、不可答题被脚手架验证器按 0 三元组计 1.0（与官方 T5 热身行为一致，属于验证器口径限制）。
- 工具与 Agent 接入：`python -m kgc.mcp_server --topic t2-cve-attack` 暴露 `kg_stats`、`kg_search`、`kg_neighbors`、`kg_path` 4 个工具；`scripts/mcp_smoke_client.py` 真实 MCP stdio 握手与调用通过（initialize server=kg-t2-cve-attack，protocol=2025-11-25；stats 65/98；neighbors 返回 CWE-77 证据；path found）。另验证 `--minimal` 内置 JSON-RPC 兜底（protocol 2024-11-05）。
- Intellect Agent 接入：本机未安装 Intellect（无 `~/.intellect`、无 `intellect` 命令），无法实际运行 `intellect mcp add` / 复制 Skill；已在 `skills/kg-qa/SKILL.md` 准备好 Skill，并附官方 MCP 注册命令，提交后可在装有 Intellect 的机器上接入。**这是本阶段未完成的验收项，如实说明。**

## 11. 可复现性

核心命令（Windows，使用 `group-repo\network\.venv\Scripts\python.exe`；Git Bash 需 `PYTHONUTF8=1` 处理中文注释）：

```powershell
cd C:\KnowledgeGraph\group-repo\network
.\.venv\Scripts\python.exe -m kgc.ontology  --topic t2-cve-attack --check
.\.venv\Scripts\python.exe -m kgc.rule      --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.model     --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.llm       --topic t2-cve-attack --from-file data\llm_output\t2-cve-attack_agent_llm.json
.\.venv\Scripts\python.exe -m kgc.fuse      --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.kg        --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.evaluate  --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.agent_app --topic t2-cve-attack bench
.\.venv\Scripts\python.exe -m kgc.mcp_server --topic t2-cve-attack
.\.venv\Scripts\python.exe tools\check_restricted_data.py
git -C C:\KnowledgeGraph\group-repo status --short
```

或使用 `scripts\run_all.ps1 -Topic t2-cve-attack`（需 `powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Topic t2-cve-attack`）；注意 `run_all.ps1` 在 Windows 上已适配 `.venv\Scripts\python.exe` 与 LLM 文件名。

## 12. 组内分工与贡献

- 角色分工：<待填写：数据/本体、规则/模型、LLM 与评测、报告与 QA 等>
- 贡献记录：本仓库 git 历史可作为过程凭证；建议每位组员各自提交本人改动并保留 commit 记录。当前为 AI 辅助完成阶段一至三，成员分工与签字仍需组员补充。

## 13. 局限与改进

1. 语料仅 13 篇，且 CVE 数据只覆盖 6 条样本；需扩充到 30–60 篇并补充 `detects`/`mitigates`/`exploited_by` 类型证据；
2. 金标准 33 条、缺两名组员独立人工标注签字，人工复核记录待补；
3. LLM 产物为 AI 对话生成，未用真实 API 复现，`04` 复核为 AI 初核；
4. Intellect Agent 本机不可用，需在目标环境完成接入验证；
5. 融合权重为手工标定，样本小时易过拟合，应随语料扩充做网格/交叉验证。

## 附录：关键产物清单

- 本体/配置：`topics/t2-cve-attack/{ontology.json,patterns.yaml,lexicons.yaml,topic.yaml,gold.jsonl}`
- 抽取：`data/extraction/t2-cve-attack_{rule,model,llm,ensemble}.json`
- 图谱：`data/kg/t2-cve-attack_kg.{ttl,json,graphml}`
- 评测：`data/reports/t2-cve-attack_eval.{md,json}`
- 问答：`data/qa/t2-cve-attack_qa.jsonl`、`data/reports/t2-cve-attack_qa_bench.json`
- 提交材料：`submission/01`–`06` 与 `README.md`
