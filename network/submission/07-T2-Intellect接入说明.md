# T2 × Intellect Agent 接入说明与验证记录

- 首次准备：2026-12-17
- 实机验证：2026-12-18
- 状态：**实机验证通过**（Intellect Agent v0.7.4，DeepSeek `deepseek-flash`，MCP `kg_t2`）

## 1. 已交付的 Agent 能力

本项目提供两条可溯源问答路径：

1. **MCP 路线** `kgc.mcp_server`：以 stdio MCP server 暴露 4 个可发现工具
   - `kg_stats`：图谱节点/边数与关系分布；
   - `kg_search`：按关键词/类型检索实体；
   - `kg_neighbors`：查邻域三元组，返回带原文 evidence；
   - `kg_path`：两实体最短路径（多跳），默认排除 Document 枢纽。
   - 兼容 `mcp` 官方包（FastMCP）和内置最小 JSON-RPC 2.0 兜底（`--minimal`）。
2. **本地问答/自检路线** `kgc.agent_app`：`answer` 只基于检索到的三元组作答，`verify`
   按句核对答案是否被三元组支撑，`bench` 输出可答率/覆盖率/幻觉率。该路线已在本机实测
   （见 `data/reports/t2-cve-attack_qa_bench.json`）。
3. `skills/kg-qa/SKILL.md` 提供 Skill 路线的工具使用、证据要求和自检流程；本次为 MCP 路线实机验证。

## 2. 本机安装与模型配置（实测）

- Windows 安装位置：`%LOCALAPPDATA%\intellect`；Intellect Agent v0.7.4（2026.11.27），随附 Python 3.12.16。
- 配置文件：`%LOCALAPPDATA%\intellect\config.yaml`；API Key 放在 `%LOCALAPPDATA%\intellect\.env`。
- 实测使用的模型配置：

  ```yaml
  model:
    default: deepseek-flash
    provider: deepseek
    base_url: https://api.deepseek.com/v1
  ```

- `deepseek-v4.1-flash` 虽然出现在 Intellect 的模型静态列表中，但当前 DeepSeek API 实测返回 HTTP 400，错误提示支持的模型名为 `deepseek-flash`、`deepseek-v4-pro`；最终改用 `deepseek-flash` 并对话成功。

## 3. T2 MCP 注册（实测）

将以下配置合并进 Windows 的 `%LOCALAPPDATA%\intellect\config.yaml`：

```yaml
mcp_servers:
  kg_t2:
    command: "C:/KnowledgeGraph/group-repo/network/.venv/Scripts/python.exe"
    args: ["-m", "kgc.mcp_server", "--topic", "t2-cve-attack"]
    cwd: "C:/KnowledgeGraph/group-repo/network"
    env:
      PYTHONUTF8: "1"
      PYTHONPATH: "C:/KnowledgeGraph/group-repo/network"
    timeout: 60
```

说明：`python.exe` 必须是本仓库 `.venv` 的路径，`cwd` 指向 `network` 目录；配置保存后重启 `intellect chat` 生效。本机通过直接编辑 `config.yaml` 接入（未依赖 `intellect mcp add` 子命令）。

## 4. 实机问答验证结果

Intellect 中调用 `kg_t2` 工具，`kg_stats` 实测返回 **159 个节点 / 240 条边**。

随后完成 **9 题实机问答**（8 道可答题 + 1 道不可答控制题），每题要求 Agent 只使用图谱三元组和 evidence 回答并列出工具、三元组、evidence 原文。逐题结果：

- 8 道可答题全部与图谱三元组一致，均经 `mcp_kg_t2_kg_search` / `mcp_kg_t2_kg_neighbors` 等工具检索并给出 evidence；
- 1 道不可答题（公司内网防火墙数量）在 5 次搜索均 0 命中后正确回答“图谱中无此知识”；
- 按全部 9 题计：**幻觉率 0/9 = 0.0**（人工按图谱逐题核对；原始记录保留）。

逐题核对表、工具调用和 evidence 见 [08-T2-Intellect实机问答记录.md](08-T2-Intellect实机问答记录.md)，完整原始终端记录见 [evidence/intellect-t2-dialog-2026-12-18.txt](evidence/intellect-t2-dialog-2026-12-18.txt)。

需注意的呈现小问题已在 `08` 中如实记录：第 2 题 CPE 字符串抄写有格式瑕疵但产品与三元组正确；第 7 题公告 `GHSA-xxxx-xxxx-xxxx` 是自造示意语料的占位值。

## 5. 其他已验证项

- `scripts/mcp_smoke_client.py` 真实 MCP stdio 握手通过：server `kg-t2-cve-attack`，协议 `2025-11-25`，4 工具；`kg_neighbors CVE-2024-3400 has_weakness` 返回 1 条 `CWE-77`（带 evidence）；`kg_path CVE-2024-3400 → T1190` 返回 `CVE-2024-3400 → CWE-77 → CAPEC-248 → T1190`（3 条关系）；不存在路径返回 `found=false`。
- `kgc.mcp_server --minimal` 内置 JSON-RPC 2.0（`initialize` / `tools/list` / `tools/call`）通过。
- 本地 `kgc.agent_app bench` 共 14 题（13 可答 + 1 不可答），可回答率 1.0、平均 coverage 1.0；不可答题被自动验证器按 0 三元组计 1.0（验证器口径限制，与 T5 热身一致）。

## 6. 边界与说明

- Skill 路线未在 Intellect Host 中实际加载测试；本次通过 MCP 路线完成实机接入。作业阶段三允许 Skill 或 MCP 二选一，MCP 路线已满足接入验证要求。
- 实机测试使用 8 道可答题 + 1 道不可答控制题；本地 `bench` 题库为 14 题，两者口径不同，报告中分别列出。
- `05-T2-金标准标注记录.md` 中两名组员独立标注、交叉核对与 Kappa 计算已完成（A/B 各 80 条，κ=1.0000），具体见 `05` 与 `annotation/05-kappa-result.md`；本文件不替代该记录。
- 学生作业说明没有要求“访问外网测试”；本次实机验证通过本机配置与 DeepSeek API 对话完成。

## 7. 最小复现命令

```powershell
cd C:\KnowledgeGraph\group-repo\network
$env:PYTHONUTF8="1"
.\.venv\Scripts\python.exe -m kgc.mcp_server --topic t2-cve-attack --minimal
.\.venv\Scripts\python.exe scripts\mcp_smoke_client.py --topic t2-cve-attack
.\.venv\Scripts\python.exe -m kgc.agent_app --topic t2-cve-attack answer "CVE-2021-44228 的根因弱点是什么？"
.\.venv\Scripts\python.exe -m kgc.agent_app --topic t2-cve-attack verify "…"
.\.venv\Scripts\python.exe -m kgc.agent_app --topic t2-cve-attack bench
```

在 Intellect 中验证：

```powershell
intellect chat
```

```text
调用 kg_t2 的 kg_stats 工具，告诉我 T2 图谱的节点数和边数。
```
