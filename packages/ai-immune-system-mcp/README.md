# 🔌 ai-immune-system-mcp

Model Context Protocol (MCP) server integration to protect AI agents (Claude Desktop, Cursor, Gemini Antigravity) against promptware & jailbreak attacks.

## Tools Exposed
- `scan_prompt`: Evaluates input safety for LLM agent tools.
- `get_active_antibodies`: Queries memory database for active threat signatures.
- `quarantine_attack`: Triggers manual antibody synthesis for identified agent exploits.
- `get_immune_health`: Returns overall system detection analytics.

## Quickstart (Stdio MCP Server)
Add to your agent configuration:
```json
{
  "mcpServers": {
    "ai-immune-system": {
      "command": "python",
      "args": ["-m", "ai_immune_system_mcp.server"]
    }
  }
}
```
