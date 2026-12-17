# T2 提交材料索引

| 文件 | 内容 | 说明 |
|---|---|---|
| `01-T2-三方法对比初探.md` | 第 1 周交付：T5 热身四方法对比 + T2 初探 | ≤3 页 |
| `02-T2-阶段报告.md` | 阶段一至三完整报告（本体/语料/方法/融合/评测/QA/MCP/局限） | ≤10 页 |
| `03-T2-数据来源与合规声明.md` | 语料来源、许可、合规自查与自动检查输出 | — |
| `04-T2-LLM复核记录.md` | 30 条 LLM 关系逐条证据复核表 | AI 初核，组员签字栏待补 |
| `05-T2-金标准标注记录.md` | 33 条金标准逐条核对表与一致性统计 | 两次程序化复核，双人人工签字栏待补 |
| `06-T2-实验记录.md` | 中文边界/CPE 消融、max_gap、模型留出、融合、MCP 等实验 | — |

## 评审时需知的关键事实

- 组员姓名、仓库链接、分工签字栏目前是占位符，提交前需填写。
- LLM 输出由本会话模型 `deepseek-flash` 按提示词对话生成后经 `--from-file` 导入（非 API 直调），`04` 为 AI 辅助复核初稿，不是两名组员的人工复核。
- 金标准为 33 条（30 关系 + 3 实体），两次程序化复核一致，但缺两名组员的独立人工标注/签字。
- Intellect Agent 本机未安装，仅完成 Skill 与 MCP 服务侧；MCP stdio smoke 已通过（需要允许本地管道权限）。
- 语料规模 13 篇，模型全量指标含 12 篇训练文档（留出文档 0/6），不能作泛化性能解读。

## 复现顺序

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
.\.venv\Scripts\python.exe tools\check_restricted_data.py
```
