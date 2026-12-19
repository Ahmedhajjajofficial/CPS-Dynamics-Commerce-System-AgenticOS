"""Command-line interface."""
import argparse
import asyncio
import json
from .models import RuntimeMetadata
from .runtime import Orchestrator

def main() -> None:
    parser = argparse.ArgumentParser(prog="bumble", description="Bumble B1.0 runtime")
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run", help="execute a task")
    run_parser.add_argument("task")
    run_parser.add_argument("--experts", default="planner,analyst,validator")
    sub.add_parser("agents", help="list built-in agents")
    args = parser.parse_args()
    runtime = Orchestrator()
    if args.command == "agents":
        print(json.dumps(runtime.registry.describe(), indent=2))
        return
    metadata = RuntimeMetadata(active_experts=[x.strip() for x in args.experts.split(",")])
    result = asyncio.run(runtime.run(args.task, metadata))
    print(result.model_dump_json(indent=2))
    if result.status == "failed":
        raise SystemExit(1)
