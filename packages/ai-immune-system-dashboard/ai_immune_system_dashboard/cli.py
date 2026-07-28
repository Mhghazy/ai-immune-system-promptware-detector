import argparse
import uvicorn

def main():
    parser = argparse.ArgumentParser(description="AI Immune System Dashboard SOC Console")
    parser.add_argument("--host", default="127.0.0.1", help="Host address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Port to listen on (default: 8000)")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for dev mode")
    args = parser.parse_args()

    print(f"🧬 Starting AI Immune System Dashboard on http://{args.host}:{args.port}")
    uvicorn.run("ai_immune_system_dashboard.app:app", host=args.host, port=args.port, reload=args.reload)

if __name__ == "__main__":
    main()
