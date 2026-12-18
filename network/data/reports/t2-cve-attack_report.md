# T2 网络安全威胁情报知识图谱 · 阶段报告

- 课程：《知识图谱技术与应用》实践作业
- 小组 / 成员：曹鼎铉、万光昊、王彻、吴雨杭、吕小伟
- 选题：T2 网络安全威胁情报知识图谱（CVE × CWE × CPE × ATT&CK）
- 仓库：https://github.com/caodx2006/KnowledgeGraph
- 报告日期：2026-12-17（实机验证更新：2026-12-18）

## 摘要

本项目围绕网络安全威胁情报构建知识图谱：打通 CVE（漏洞）、CWE（弱点）、CPE（产品）、CAPEC（攻击模式）与 ATT&CK（技术/战术）公开数据源，完成本体设计、三方法抽取（规则/词典、机器学习、LLM）、融合与质量评估、图谱生成，以及基于图谱的 14 题本地问答、MCP 工具服务，并在 Intellect Agent v0.7.4 中完成 9 题实机问答验证（8 可答 + 1 不可答，幻觉率 0/9）。最终语料 **30 篇**、金标准 **60 条**（57 关系 + 3 实体）；规则/机器学习/LLM/融合的三元组 F1 分别为 **0.9231 / 0.5695 / 0.9580 / 0.8028**；融合图谱 **159 个节点 / 240 条边**。三方法对比、消融、LLM 复核、合规与限制均如实记录在 `submission/` 下。

## 1. 本体设计

本体位于 `topics/t2-cve-attack/ontology.json`，共 **13 类 / 13 关系 / 6 属性**，全部条目均注明来源：

- 类（13）：SecurityConcept、Vulnerability、Weakness、AttackPattern、Product、Technique、Tactic、Group、Malware、Mitigation、DetectionRule、Exploit、Advisory；图谱另含 30 个用于语料回链的 Document 节点（`mentioned_in` 目标，不属于本体 13 类）。
- 关系（13）：`has_weakness`、`affects_product`、`has_cvss`、`exploited_by`、`known_exploited`、`announced_in`、`relates_to_pattern`、`implemented_by`、`belongs_to_tactic`、`used_by`、`detects`、`mitigates`、`mentioned_in`（均注明 source/domain/range）。
- 属性：`cve_id`（CVE Program/NVD）、`cwe_id`（MITRE CWE）、`cvss_score`（FIRST CVSS / NVD）、`epss`（FIRST EPSS）、`tech_id`（MITRE ATT&CK）、`cpe_uri`（NIST IR 7695 / NVD CPE 字典）。

设计依据：优先采用官方数据源中的事实关系（CVE→CWE、CVE→CPE、CAPEC→CWE、CAPEC→ATT&CK），跨源连接键使用标准编号（CVE/CWE/CAPEC/CPE/ATT&CK ID），不自行发明字段；本体自检 `python -m kgc.ontology --topic t2-cve-attack --check` 通过，无孤立类/关系/非法域界。

## 2. 数据来源与合规

语料共 **30 篇**（`data/corpus/t2-cve-attack/`），详情见 `03-T2-数据来源与合规声明.md`：

| 语料类别 | 数量 | 来源 | 许可/合规 |
|---|---:|---|---|
| 新抓取 CVE 漏洞记录 | 17 | NVD CVE API 2.0 原始 JSON，再生成“首行结构化摘要 + 英文官方描述”（`CVE-2014-0160` 等 17 个） | NVD Terms of Use，公开可下载；raw JSON 与 `sources_manifest.json`、`cve_summary.json` 已保存 |
| 脚手架 CVE 样例 | 6 | NVD 字段抽样（`CVE-2026-41579/44040/44041/53488/57962/57963`），来自 kg-scaffold | NVD Terms of Use；原始 `cve_sample.json` 不在本仓库 |
| CAPEC 攻击模式 | 6 | MITRE CAPEC 3.9 XML（`CAPEC-1/10/100/101/102/103`） | MITRE Terms of Use；原始 zip 不在本仓库 |
| 示意语料 | 1 | 自造合成句（`cve_advisory_sample.txt`），GHSA 为占位符 | 自造，非真实事件；不含受限文本 |

合规说明：不包含 GB/T 标准全文或受限文本；未上传自采日志或实验室配置；`tools/check_restricted_data.py` 扫描 233 个文本文件通过（高风险 0）。17 个新 CVE 中，`CVE-2017-0144`、`CVE-2020-1472` 在 NVD 全部来源中均无具体 CWE（`NVD-CWE-noinfo`），语料首行只写 `affects product`、不补造 CWE；`CVE-2023-4966` 的 NVD 首选为 noinfo，但 Citrix 来源给出 CWE-119，脚本按可用 CWE 采用并保留说明；`CVE-2024-21762/2025-31324/2025-53770` 仅有厂商来源 CWE（均记录在 raw）。

## 3. 金标准与标注口径

- 金标准文件：`topics/t2-cve-attack/gold.jsonl`，共 **60 条**：57 条关系 + 3 条实体（Mitigation 2、DetectionRule 1）。
- 关系分布：`has_weakness` 20、`affects_product` 21、`relates_to_pattern` 7、`implemented_by` 7、`belongs_to_tactic` 1、`announced_in` 1。
- 抽样口径：原 33 条保留；17 个新 CVE 中 12 个标注“CWE + 产品”两条，`CVE-2017-0144`、`CVE-2020-1472` 仅标 `affects_product`（无 CWE），`CVE-2025-31324` 仅标 `has_weakness`，共新增 27 条；`CVE-2023-4966`、`CVE-2025-53770` 不进入金标准，仍参与抽取。因此 precision 是相对抽样金标准的下界。
- 标注口径：关系必须由原文证据句直接支持（evidence 为原文子串）；实体标签用官方编号或原文表面形式；只有证据句明确 head+tail 才标注（示意语料“该漏洞”可按唯一指代消解）；存疑不标。`check_gold.py` 校验 `60 条 OK`。
- 评测口径：`evaluate.py` 按类型/标签去重后 `gold_size = 75 实体 / 57 三元组`。
- 标注说明：`05-T2-金标准标注记录.md` 为 60 条金标准逐条核对表；在程序化初核之外，已由曹鼎铉（A）与万光昊（B）在 80 条固定候选池（60 条参考条目 + 20 条负例）上完成独立标注与交叉核对：A/B 各 80 条，判定 60 纳入/20 排除，4 格列联表 a11=60、a10=0、a01=0、a00=20，Cohen's Kappa=1.0000 ≥ 0.7（详见 `05` 与 `annotation/05-kappa-result.md`）。本提交文件不设签字栏。

## 4. 方法 A：规则/词典抽取

- 配置：`patterns.yaml`（7 类关系模板 + 9 类实体正则）、`lexicons.yaml`（88 条术语：Weakness 57、Mitigation 31）。
- 实现：`kgc.rule` 按词表/正则匹配实体，句内按关系模板抽取，evidence 由句内匹配生成，固定 confidence。
- 关键修复：① 中文触发词去除 `\b`（CJK 属 `\w`），`affect` 改为 `affects?|affected`；② CPE 改为 11 段结构化正则，避免吞入句末句号；③ 增加 `implemented_by`、`belongs_to_tactic` 模板；④ 将 `max_gap` 设为 40。
- 结果：实体 **116**、关系 **176**；内容三元组（不含 `mentioned_in`）**60** 条，评测 P=0.9000、R=0.9474、F1=0.9231。
- 误报/漏报：漏 3 条均来自示意语料的跨句指代/来源（`affects_product` 的“该漏洞”、`relates_to_pattern`、`announced_in`）；6 条“误报”中有 5 条实际是金标准未抽到的正确三元组（`CVE-2023-4966` 的 2 条、`CVE-2025-31324`/`CVE-2025-53770` 的 3 条），另 1 条把 “Command Injection” 当成 Weakness 头实体。故 precision 是下界。

## 5. 方法 B：机器学习分类抽取

- 配置：`kgc.model`（sklearn `LogisticRegression(token-BIO)`，实体特征为词、形状、前后缀与上下文词；关系头复用触发词规则），`train_source=rule`，`min_prob=0.5`。
- 评估方式：**30 折留一文档交叉验证**（`--cv`）：每篇文档都由其余 29 篇训练的标注器预测，避免“训练文档上的预测参与全量评测”的样本内泄漏。30 折累计训练句 1508。
- 结果：实体 **175**、关系 **229**；内容三元组 94 条；实体 P=0.5700、R=0.7600、F1=0.6514；三元组 P=0.4574、R=0.7544、F1=0.5695。
- 阈值实验：min_prob=0.5/0.6/0.7/0.8/0.9 的三元组 F1 分别为 0.5695/0.4062/0.3111/0.0959/0；选用 0.5（默认值），并把实验写入 `06`。
- 局限：字符特征粗粒度导致 BIO 边界截断（如 `cve-2014`、`cwe-`、`cpe:...:sp`），这是融合结果 1 票桶精度低的主因；模型不泛化到未见模板，不能把 0.5695 解读为真实上限。

## 6. 方法 C：LLM 抽取

- 流程：`scripts/make_llm_prompt.py --topic t2-cve-attack --max-chunks 50` 生成 30 篇语料提示词（需显式 `--max-chunks 50`，默认 12 会截断文档）→ 会话模型按提示返回 JSON → 校验 schema/标签/证据子串 → `kgc.llm --from-file` 回填 → 产物 `data/llm_output/t2-cve-attack_agent_llm.json`。
- 产物：30 篇、**95 实体 / 62 关系**；证据缺失 0、越界 0、schema 拒绝 0。关系分布：`has_weakness` 22、`affects_product` 24、`relates_to_pattern` 7、`implemented_by` 7、`belongs_to_tactic` 1、`announced_in` 1。
- 来源说明：本次 JSON 由 DeepSeek Harness 会话模型 `deepseek-flash` 按提示词对话式生成，再经 `--from-file` 导入（**不是 API 直调**）。`04-T2-LLM复核记录.md` 记录 62 条关系 AI 逐条证据检查，并附文末 20 条组员人工复核确认表（曹鼎铉，2026-12-18，20/20 支持；满足《作业方案》≥20 条人工复核记录要求，不要求签字栏）。
- 结果：三元组 P=0.9194、R=1.0000、F1=0.9580；5 条“误报”恰是金标准之外的正确三元组（`CVE-2023-4966`×2、`CVE-2025-31324`×1、`CVE-2025-53770`×2），因此 precision 是下界。LLM 的高分受受控、简短、结构化语料与提示词约束，不代表真实互联网文本上限。

## 7. 融合与质量门槛

- 配置：`topic.yaml` 融合权重 rule 1.0 / model 0.8 / llm 1.3，`max_gap: 40`；`kgc.fuse` 对相同三元组去重投票并按方法权重汇总，过滤非法标签、受控词表之外的关系/实体，域/值域违例降权不删除。
- 产物：**129 实体 / 240 关系**；丢弃 `invalid_label` 58 条、受控词表外 0 条、域/值域违例 0 条；投票分布 `{1:103, 2:90, 3:47}`。
- `max_gap` 消融：在 13 篇时代 0–400 完全不敏感（均 0.9310）；扩容后仍保留 `max_gap: 40` 并把它作为词距过滤参数记录，未做新的网格搜索，此处不宣称最优。
- 质量门槛：标签合法性、类型白名单、关系域/值域、证据非空；融合后不保留无证据关系。

## 8. 评测结果（与口径）

评测：`python -m kgc.evaluate --topic t2-cve-attack`，输出 `data/reports/t2-cve-attack_eval.{md,json}`；口径为 gold 三元组集合精确匹配（head/relation/tail，label 归一化去重），实体按 (`type`,`label`) 匹配；金标准为抽样，precision 是下界、recall 是主要指标，`mentioned_in` 结构性关系不参与质量评测。

| 方法 | 实体 P | 实体 R | 实体 F1 | 三元组 P | 三元组 R | 三元组 F1 |
|---|---:|---:|---:|---:|---:|---:|
| rule | 0.7426 | 1.0000 | 0.8523 | 0.9000 | 0.9474 | 0.9231 |
| model（LOO-CV） | 0.5700 | 0.7600 | 0.6514 | 0.4574 | 0.7544 | 0.5695 |
| llm | 0.9146 | 1.0000 | 0.9554 | 0.9194 | 1.0000 | 0.9580 |
| ensemble | 0.5814 | 1.0000 | 0.7353 | 0.6706 | 1.0000 | 0.8028 |

融合置信度分档（回答“几种方法一致时精度有多高”）：

| 命中票数 | 三元组数 | 精确率(下界) | 召回 | F1 |
|---|---:|---:|---:|---:|
| 1 票 | 26 | 0.1154 | 0.0526 | 0.0723 |
| 2 票 | 12 | 0.9167 | 0.1930 | 0.3188 |
| 3 票 | 47 | 0.9149 | 0.7544 | 0.8269 |

**结果解读与误差分析**：

- LLM 0.9580 主要来自简短受控语料与提示词约束；证据回填与 schema 校验只是必要条件，不代表开放域效果。
- 规则 0.9231：3 条漏报全在示意语料跨句/来源；6 条判为 FP 者中 5 条是未入金标准的正确三元组（抽样带来的下界偏差），1 条是 Weakness 头实体误配。
- 模型 0.5695：LOO-CV 下比样本内评估更可信；实体标签截断是主要误差来源，未来应做 BIO 边界约束或换用上下文编码器。
- 融合 0.8028：召回 1.0 但 precision 受模型截断标签拖累，1 票桶 F1 仅 0.0723，说明“单方法独有”在本场景不可信；3 票桶 F1 0.8269。不得把 1/2 票当作高置信知识。
- 未达标/注意事项：04 的 ≥20 条人工复核记录已由曹鼎铉完成（20/20 支持，2026-12-18）；金标准双人独立标注/交叉核对已完成（κ=1.0000）；组员姓名、仓库链接与角色分工已填写，git 提交尚未完成；precision 不能解读为真实准确率；LLM 未用第三方 API 复现，BIO 边界截断仍是工程缺陷。

## 9. 知识图谱

- 产物：`data/kg/t2-cve-attack_kg.{ttl,json,graphml}`（另生成 cytoscape JSON）；**159 个节点 / 240 条边**。
- 节点类型：Weakness 40、Vulnerability 36、Product 34、Document 30、AttackPattern 8、Mitigation 6、Technique 2、Tactic 1、Advisory 1、DetectionRule 1。
- 边分布：`mentioned_in` 155、`affects_product` 39、`has_weakness` 26、`relates_to_pattern` 10、`implemented_by` 8、`belongs_to_tactic` 1、`announced_in` 1。
- 质量操作：owl:Class 关系与 rdfs:isDefinedBy 已写入本体；融合过滤非法标签；无孤立无证据内容关系。探针：`kg_stats` 返回 159 节点/240 边，`kg_path CVE-2024-3400 → T1190` 返回 4 节点 3 步路径。

## 10. 阶段三：KG Agent（问答与幻觉率）

- 题库：`data/qa/t2-cve-attack_qa.jsonl` 共 **14 题**：13 题可答（单跳/多跳/路径/属性问题，含新增 `CVE-2021-44228→CWE-917/log4j`、`CVE-2017-0144→Windows 7 CPE`、`CVE-2022-22965→CWE-94`），1 题不可答（内网部署问题，expect 为空，答“图谱中无此知识。”）。
- 问答流程：本组按图谱问答模板构造题库并落盘（13 题答案由邻接/关系证据直接生成，1 题显式拒答）；`kgc.agent_app verify` 逐句做 token overlap≥0.5 的溯源校验。`qa_bench.json`：可回答率 1.0、平均 coverage 1.0；13 道有答案题 hallucination_rate 0.0；1 道不可答题被验证器按 0 三元组计 1.0（与 T5 热身行为一致，属验证器口径限制）。
- 工具与 Agent 接入：`python -m kgc.mcp_server --topic t2-cve-attack` 暴露 `kg_stats`、`kg_search`、`kg_neighbors`、`kg_path` 4 个工具；`scripts/mcp_smoke_client.py` 真实 MCP stdio 握手通过（initialize server=kg-t2-cve-attack，protocol=2025-11-25；stats 159/240；neighbors 返回 CWE-77 证据；path found）。`--minimal` 内置 JSON-RPC 兜底（protocol 2024-11-05）亦通过。
- Intellect Agent 接入（2026-12-18 实机验证）：本机安装 Intellect Agent v0.7.4，在 `%LOCALAPPDATA%\intellect\config.yaml` 配置 MCP `kg_t2`（`.venv\Scripts\python.exe -m kgc.mcp_server --topic t2-cve-attack`），模型使用 DeepSeek `deepseek-flash`。在 Intellect 中调用 `kg_t2` 完成 **9 题实机问答**（8 可答 + 1 不可答）：8 道可答题答案与图谱三元组一致，1 道不可答题正确拒答“图谱中无此知识”，**幻觉率 0/9**；`kg_stats` 返回 159 节点/240 边。逐题工具调用、三元组与 evidence 见 `08-T2-Intellect实机问答记录.md`，原始记录见 `submission/evidence/intellect-t2-dialog-2026-12-18.txt`。采用 MCP 路线；Skill 路线未在 Host 加载实测（作业允许 Skill 或 MCP 二选一）。

## 11. 可复现性

核心命令（Windows，使用 `group-repo\network\.venv\Scripts\python.exe`；Git Bash 需 `PYTHONUTF8=1`）：

```powershell
cd C:\KnowledgeGraph\group-repo\network
.\.venv\Scripts\python.exe scripts\build_t2_expansion.py        # 从 NVD raw 生成扩充语料/金标准/LLM 产物
.\.venv\Scripts\python.exe -m kgc.ontology  --topic t2-cve-attack --check
.\.venv\Scripts\python.exe -m kgc.rule      --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.model     --topic t2-cve-attack --min-prob 0.5 --cv
.\.venv\Scripts\python.exe scripts\make_llm_prompt.py --topic t2-cve-attack --max-chunks 50
.\.venv\Scripts\python.exe -m kgc.llm       --topic t2-cve-attack --from-file data\llm_output\t2-cve-attack_agent_llm.json
.\.venv\Scripts\python.exe -m kgc.fuse      --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.kg        --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.evaluate  --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.agent_app --topic t2-cve-attack bench
.\.venv\Scripts\python.exe scripts\mcp_smoke_client.py --topic t2-cve-attack
.\.venv\Scripts\python.exe tools\check_restricted_data.py
```

`scripts\run_all.ps1 -Topic t2-cve-attack` 已适配 Windows 的 `.venv\Scripts\python.exe`、LLM 文件名与方法 B 的 `--cv`；需 `powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Topic t2-cve-attack`。

## 12. 组内分工与贡献

- 角色分工：
  - 曹鼎铉：组长，负责项目统筹、本体与知识图谱主流程、LLM 复核（A 岗）及报告整合。
  - 万光昊：负责金标准独立标注（B 岗）、数据来源与合规核对、QA/MCP 接入验证。
  - 王彻：负责语料收集与预处理、本体/词表维护、规则抽取方法实现与检查。
  - 吴雨杭：负责模型/LLM/融合方法实验、评测指标复核与结果分析。
  - 吕小伟：负责 Intellect Agent 接入与对话记录整理、文档排版与答辩材料准备。
- 贡献记录：本仓库 git 历史可作为过程凭证；建议每位组员各自提交本人改动并保留 commit 记录。当前为 AI 辅助完成阶段一至三，具体执行贡献以组内确认为准。

## 13. 局限与改进

1. 语料 30 篇、金标准 60 条，仍未覆盖长文本、多句消解与真实威胁报告；`detects`/`mitigates`/`exploited_by` 等类型无证据支持，图谱中为 0。
2. 3 个 CVE 的 NVD 首选 CWE 为占位值（其中 2 个所有来源均无具体 CWE）；另有 3 个仅厂商来源 CWE；本组未补造编号，需在报告中保留这些来源差异。
3. 金标准双人独立人工标注/交叉核对已完成（A/B 各 80 条，κ=1.0000）；模型的 BIO 边界截断仍是工程缺陷；组员姓名、仓库链接与角色分工已填写，git 提交尚未完成。
4. 融合权重为手工标定，1 票桶精度低；后续应在更大语料上做权重/阈值交叉验证，并引入人工金标准训练模型。
5. Intellect Agent 的 MCP 路线已完成实机问答验证（9 题，幻觉率 0/9，见 `07`/`08`）；Skill 路线未在 Host 加载实测（作业说明允许 Skill 或 MCP 二选一，本次以 MCP 路线满足）。

## 附录：关键产物清单

- 本体/配置：`topics/t2-cve-attack/{ontology.json,patterns.yaml,lexicons.yaml,topic.yaml,gold.jsonl}`
- 语料：`data/corpus/t2-cve-attack/`（30 篇 + `raw/` 17 个 NVD JSON、`sources_manifest.json`、`cve_summary.json`）
- 抽取：`data/extraction/t2-cve-attack_{rule,model,llm,ensemble}.json`
- 图谱：`data/kg/t2-cve-attack_kg.{ttl,json,graphml}`
- 评测：`data/reports/t2-cve-attack_eval.{md,json}`
- 问答：`data/qa/t2-cve-attack_qa.jsonl`、`data/reports/t2-cve-attack_qa_bench.json`
- 提交材料：`submission/01`–`08` 与 `README.md`（另含 `submission/evidence/` 原始记录）
