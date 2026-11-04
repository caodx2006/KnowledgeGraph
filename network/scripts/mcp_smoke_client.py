#!/usr/bin/env python3
"""MCP 冒烟测试客户端：真实通过 stdio 连接 kgc.mcp_server，调用工具并打印结果。

    python scripts/mcp_smoke_client.py --topic t5-protocol-rfc

作用：验证"阶段三·Agent 访问 KG"的链路真的通了（而不是"应该能通"）。
校验三件事：
  1. 服务器能 initialize，并声明 tools 能力；
  2. tools/list 返回的 4 个工具 schema 完整（Agent 靠它决定何时调用）；
  3. tools/call 真能查到三元组、且返回值带原文证据（Agent 靠它做溯源）。
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


async def run(topic: str) -> int:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=str(ROOT / ".venv" / "bin" / "python"),
        args=["-m", "kgc.mcp_server", "--topic", topic],
        cwd=str(ROOT),
        env={"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": str(Path.home())},
    )
    failures = 0
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            info = getattr(init, "server_info", None) or getattr(init, "serverInfo", None)
            proto = getattr(init, "protocol_version", None) or getattr(init, "protocolVersion", "?")
            print(f"① initialize  ok · server={info.name if info else '?'} protocol={proto}")
            tools = await session.list_tools()
            names = [t.name for t in tools.tools]
            print(f"② tools/list  ok · {len(names)} 个工具：{names}")
            expect = {"kg_stats", "kg_search", "kg_neighbors", "kg_path"}
            missing = expect - set(names)
            if missing:
                print(f"   ✗ 缺少工具：{missing}")
                failures += 1
            for t in tools.tools:
                schema = getattr(t, "input_schema", None) or getattr(t, "inputSchema", None) or {}
                if not t.description or schema.get("properties") is None:
                    print(f"   ✗ {t.name} schema 不完整")
                    failures += 1

            r = await session.call_tool("kg_stats", {})
            stats = json.loads(r.content[0].text)
            print(f"③ kg_stats    ok · 节点 {stats['node_count']} · 边 {stats['edge_count']}")
            print(f"   节点类型：{stats['node_types']}")

            r = await session.call_tool("kg_neighbors", {"node": "TCP", "depth": 1,
                                                        "relation": "has_field"})
            nb = json.loads(r.content[0].text)
            print(f"④ kg_neighbors ok · TCP 的 has_field 三元组 {nb['count']} 条")
            for row in nb["triples"][:3]:
                ev = (row.get("evidence") or "")[:60]
                print(f"    {row['from']} --{row['relation']}--> {row['to']}  | 证据: {ev}")
            if not any(row.get("evidence") for row in nb["triples"]):
                print("   ✗ 三元组未携带证据，Agent 无法溯源")
                failures += 1

            r = await session.call_tool("kg_path", {"a": "RFC 9293", "b": "Transport Layer"})
            p = json.loads(r.content[0].text)
            print(f"⑤ kg_path     ok · 路径 {p.get('nodes')} 关系 {p.get('relations')}")

            r = await session.call_tool("kg_path", {"a": "RFC 9293", "b": "GraphDB"})
            p = json.loads(r.content[0].text)
            print(f"⑥ 不存在路径时返回 found={p.get('found')} → Agent 应答「图谱中无此知识」")

    print("\n结果：" + ("全部通过 ✅" if not failures else f"{failures} 项失败 ❌"))
    return failures


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="t5-protocol-rfc")
    a = ap.parse_args()
    sys.exit(asyncio.run(run(a.topic)))
