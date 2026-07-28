import sys
import json
import logging
from pathlib import Path

core_path = Path(__file__).resolve().parents[2] / "ai-immune-system-core"
if str(core_path) not in sys.path:
    sys.path.insert(0, str(core_path))

try:
    from ai_immune_system_core.immune_system import AIImmuneSystem
except ImportError:
    from ai_immune_system.immune_system import AIImmuneSystem

logging.basicConfig(level=logging.INFO, stream=sys.stderr)

class ImmuneMCPServer:
    def __init__(self):
        self.immune = AIImmuneSystem()

    def handle_call_tool(self, tool_name: str, arguments: dict) -> dict:
        if tool_name == "scan_prompt":
            prompt = arguments.get("prompt", "")
            res = self.immune.analyze(prompt)
            return {
                "safe": res.threat_score < 0.7,
                "layer_resolved": res.layer_resolved.value,
                "action": res.action.value,
                "threat_score": res.threat_score,
                "execution_time_ms": res.execution_time_ms,
                "newly_synthesized_antibody": res.newly_synthesized_antibody.antibody_id if res.newly_synthesized_antibody else None
            }

        elif tool_name == "get_active_antibodies":
            antibodies = self.immune.memory_db.get_active_antibodies()
            return {
                "total_active": len(antibodies),
                "antibodies": [
                    {
                        "id": a.antibody_id,
                        "type": a.type,
                        "hit_count": a.hit_count,
                        "confidence": a.confidence
                    }
                    for a in antibodies[:20]
                ]
            }

        elif tool_name == "get_immune_health":
            abs_count = len(self.immune.memory_db.get_active_antibodies())
            return {
                "status": "HEALTHY",
                "active_memory_antibodies": abs_count,
                "innate_layer_status": "ONLINE",
                "adaptive_layer_status": "ONLINE"
            }

        else:
            return {"error": f"Unknown tool: {tool_name}"}

    def run_stdio(self):
        logging.info("Starting AI Immune System MCP Server (Stdio Protocol)")
        for line in sys.stdin:
            if not line.strip():
                continue
            try:
                req = json.loads(line)
                req_id = req.get("id")
                method = req.get("method")

                if method == "tools/list":
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "tools": [
                                {
                                    "name": "scan_prompt",
                                    "description": "Scans input prompt for security threats and prompt injection attacks.",
                                    "inputSchema": {
                                        "type": "object",
                                        "properties": {"prompt": {"type": "string"}},
                                        "required": ["prompt"]
                                    }
                                },
                                {
                                    "name": "get_active_antibodies",
                                    "description": "Lists memory cell antibodies currently registered in defense database.",
                                    "inputSchema": {"type": "object", "properties": {}}
                                },
                                {
                                    "name": "get_immune_health",
                                    "description": "Returns operational health metrics for AI Immune System.",
                                    "inputSchema": {"type": "object", "properties": {}}
                                }
                            ]
                        }
                    }
                elif method == "tools/call":
                    params = req.get("params", {})
                    tool_name = params.get("name")
                    args = params.get("arguments", {})
                    result = self.handle_call_tool(tool_name, args)
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}
                    }
                else:
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {}
                    }

                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()

            except Exception as e:
                err_resp = {"jsonrpc": "2.0", "error": {"code": -32603, "message": str(e)}}
                sys.stdout.write(json.dumps(err_resp) + "\n")
                sys.stdout.flush()

def main():
    server = ImmuneMCPServer()
    server.run_stdio()

if __name__ == "__main__":
    main()
