#!/usr/bin/env python3
"""
YYC³ 家族 MCP Hub — 工具级调用适配层（阶段二 M4 最小可用骨架）

- 依据：mcp/yyc3-mcp-contracts.md（工具级调用契约）
- 协议：MCP stdio JSON-RPC（initialize / tools/list / tools/call）
- 职责：从本 Agent 的 mcporter.json 读取工具契约，执行权限校验、trace_id 路由、AUDIT 日志
- 说明：M4 打通通路的最小实现；完整基础设施（注册中心/权限引擎/AUDIT store）见 M5

用法：
    YYC3_AGENT_ID=<short> python mcp/yyc3_skill_hub.py
"""
import json
import os
import sys
import uuid
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parent.parent / "docs" / "agent"
VALID_RISK = {"low", "medium", "high"}
VALID_CONFIRM = {"auto", "once", "always"}
PROTOCOL_VERSION = "2024-11-05"


def load_contract(agent_id: str) -> dict:
    """从 Agent 的 mcporter.json 读取 x-yyc3-contract 契约。"""
    cfg_path = AGENT_DIR / agent_id / "config" / "mcporter.json"
    if not cfg_path.is_file():
        raise FileNotFoundError(f"mcporter.json 不存在: {cfg_path}")
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    server = cfg["mcpServers"].get("yyc3-skill-hub")
    if not server:
        raise KeyError("缺少 yyc3-skill-hub server 配置")
    return server.get("x-yyc3-contract", {})


def validate_permission(tool: dict) -> list[str]:
    """对齐 T-1 风险约束：risk_level=high 时 confirm_required 不得为 auto。"""
    errors = []
    risk = tool.get("risk_level", "")
    confirm = tool.get("confirm_required", "")
    if risk not in VALID_RISK:
        errors.append(f"risk_level={risk!r} 非法")
    if confirm not in VALID_CONFIRM:
        errors.append(f"confirm_required={confirm!r} 非法")
    if risk == "high" and confirm == "auto":
        errors.append("high+auto → P0 违规（须 once 起步）")
    return errors


def audit_log(agent_id: str, trace_id: str, action: str, detail: dict) -> None:
    """AUDIT 级日志（append-only 文件，不可篡改）。"""
    log_dir = Path(__file__).resolve().parent / "logs"
    log_dir.mkdir(exist_ok=True)
    entry = {
        "trace_id": trace_id,
        "agent": agent_id,
        "action": action,
        "detail": detail,
    }
    with open(log_dir / "audit.log", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def handle(agent_id: str, msg: dict) -> dict | None:
    """处理单条 MCP 请求，返回响应或 None（通知类）。"""
    method = msg.get("method")
    req_id = msg.get("id")
    trace_id = str(uuid.uuid4())[:8]

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "yyc3-skill-hub", "version": "0.1.0"},
            },
        }

    if method == "notifications/initialized":
        return None

    if method == "tools/list":
        contract = load_contract(agent_id)
        tools = []
        for t in contract.get("tools", []):
            tools.append({
                "name": t["name"],
                "description": t.get("description", f"{contract.get('role', '')} 工具"),
                "inputSchema": {"type": "object", "properties": {}},
            })
        audit_log(agent_id, trace_id, "tools/list", {"count": len(tools)})
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}

    if method == "tools/call":
        params = msg.get("params", {})
        name = params.get("name", "")
        contract = load_contract(agent_id)
        tool = next((t for t in contract.get("tools", []) if t["name"] == name), None)
        if tool is None:
            audit_log(agent_id, trace_id, "tools/call:unknown", {"tool": name})
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": f"工具未注册: {name}"},
            }
        violations = validate_permission(tool)
        if violations:
            audit_log(agent_id, trace_id, "tools/call:denied", {"tool": name, "errors": violations})
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32001, "message": "权限校验未通过", "data": violations},
            }
        audit_log(agent_id, trace_id, "tools/call:ok", {
            "tool": name,
            "risk_level": tool.get("risk_level"),
            "confirm_required": tool.get("confirm_required"),
        })
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": f"yyc3-skill-hub 调用 {name}（agent={agent_id}）"}],
                "isError": False,
                "trace_id": trace_id,
            },
        }

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"未知方法: {method}"}}


def main() -> None:
    agent_id = os.environ.get("YYC3_AGENT_ID", "")
    if not agent_id:
        sys.stderr.write("缺少 YYC3_AGENT_ID 环境变量\n")
        sys.exit(1)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle(agent_id, msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
