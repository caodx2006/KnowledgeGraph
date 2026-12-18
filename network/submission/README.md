# T2 提交材料索引

| 文件 | 内容 | 说明 |
|---|---|---|
| `01-T2-三方法对比初探.md` | 第 1 周交付：T5 热身四方法对比 + T2 初探 | ≤3 页 |
| `02-T2-阶段报告.md` | 阶段一至三完整报告（本体/语料/方法/融合/评测/QA/MCP/局限） | ≤10 页 |
| `03-T2-数据来源与合规声明.md` | 语料来源、许可、合规自查与自动检查输出 | — |
| `04-T2-LLM复核记录.md` | 62 条 LLM 关系逐条证据复核表（30 篇语料/95 实体）+ 文末 20 条组员人工复核确认表 | AI 初核 + 曹鼎铉人工复核（2026-12-18，20/20 支持） |
| `05-T2-金标准标注记录.md` | 60 条金标准逐条核对表与一致性统计（57 关系+3 实体） | 两次程序化复核；双人独立标注/交叉核对已完成（κ=1.0000，A/B 各 80 条） |
| `06-T2-实验记录.md` | 中文边界/CPE 消融、max_gap、模型 LOO-CV、融合、MCP 等实验 | — |
| `07-T2-Intellect接入说明.md` | Intellect Agent 安装、MCP 注册与验证说明 | 2026-12-18 实机验证通过（DeepSeek + MCP `kg_t2`） |
| `08-T2-Intellect实机问答记录.md` | 9 题实机问答核对、工具/三元组/evidence 与幻觉率 | 8 可答 + 1 不可答，幻觉率 0/9；原始记录在 `evidence/` |
| `intellect-t2-config.yaml` | Intellect MCP 注册配置片段 | Windows 合并进 `%LOCALAPPDATA%\intellect\config.yaml` |

## 评审时需知的关键事实

- 组员姓名：曹鼎铉、万光昊、王彻、吴雨杭、吕小伟；仓库：https://github.com/caodx2006/KnowledgeGraph；角色分工已写入阶段报告（作业不要求签字栏）。
- 语料 30 篇（17 个新抓取 CVE + 6 个旧 CVE + 6 个 CAPEC + 1 个自造示意样本）；金标准 60 条（57 关系 + 3 实体）；评测口径 gold_size 实体 75 / 三元组 57。
- LLM 输出由本会话模型 `deepseek-flash` 按提示词对话生成后经 `--from-file` 导入（非 API 直调），`04` 含 AI 辅助初核与曹鼎铉 20 条人工复核（2026-12-18，20/20 支持），满足《作业方案》≥20 条人工复核记录要求；`05` 双人独立标注已完成（κ=1.0000，详见 `05` 与 `annotation/05-kappa-result.md`）。
- 金标准双人独立标注/交叉核对已完成（A/B 各 80 条，κ=1.0000，见 `05` 与 `annotation/05-kappa-result.md`）；不设签字栏。
- 模型采用 30 折留一文档交叉验证（LOO-CV），三元组 P=0.4574/R=0.7544/F1=0.5695；不再把旧样本内指标当作泛化能力。
- 最终评测：规则法三元组 F1=0.9231，LLM F1=0.9580，融合 F1=0.8028（详见 `data/reports/t2-cve-attack_eval.md` 与 `06`）。
- Intellect Agent v0.7.4（DeepSeek `deepseek-flash`）已通过 MCP 路线实机验证：`kg_stats` 返回 159 节点 / 240 边，9 题实机问答（8 可答 + 1 不可答）幻觉率 0/9；原始终端记录在 `submission/evidence/intellect-t2-dialog-2026-12-18.txt`。
- QA bench 共 14 题（13 题可答 + 1 题不可答），可回答率 1.0、平均 coverage 1.0；不可答题按验证器口径 hallucination=1.0（与 T5 热身一致）。
- Intellect 实机问答为 8 道可答 + 1 道不可答控制题，逐题核对见 `08`；与本地 14 题 bench 口径不同，分别报告。

## 复现顺序

```powershell
cd C:\KnowledgeGraph\group-repo\network
.\.venv\Scripts\python.exe -m kgc.ontology  --topic t2-cve-attack --check
.\.venv\Scripts\python.exe -m kgc.rule      --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.model     --topic t2-cve-attack --min-prob 0.5 --cv
.\.venv\Scripts\python.exe -m kgc.llm       --topic t2-cve-attack --from-file data\llm_output\t2-cve-attack_agent_llm.json
.\.venv\Scripts\python.exe -m kgc.fuse      --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.kg        --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.evaluate  --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.agent_app --topic t2-cve-attack bench
.\.venv\Scripts\python.exe tools\check_restricted_data.py
```
