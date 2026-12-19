"""Optional gRPC transport. Generate stubs with scripts/generate_proto.sh."""
from __future__ import annotations

import json
from typing import Any


def serve(orchestrator: Any, host: str = "[::]", port: int = 50051) -> None:
    try:
        import grpc
        from bumble.v1 import agent_pb2, agent_pb2_grpc
    except ImportError as exc:
        raise RuntimeError("Install grpcio and generate protobuf stubs; see docs/distributed.md") from exc

    class Service(agent_pb2_grpc.BumbleAgentServicer):
        async def Health(self, request, context):
            return agent_pb2.HealthResponse(status="ok", version="0.2.0")

        async def SubmitRun(self, request, context):
            record = await orchestrator.run(request.task)
            return agent_pb2.SubmitRunResponse(run_id=record.trace_id, status=record.status)

        async def GetRun(self, request, context):
            record = orchestrator.memory.get(request.run_id)
            if record is None:
                await context.abort(grpc.StatusCode.NOT_FOUND, "run not found")
            return agent_pb2.GetRunResponse(
                run_id=record.trace_id,
                status=record.status,
                result_json=json.dumps(record.model_dump(mode="json")),
            )

    import asyncio

    async def start() -> None:
        server = grpc.aio.server()
        agent_pb2_grpc.add_BumbleAgentServicer_to_server(Service(), server)
        server.add_insecure_port(f"{host}:{port}")
        await server.start()
        await server.wait_for_termination()

    asyncio.run(start())


def main() -> None:
    import os
    from bumble.runtime import Orchestrator

    serve(
        Orchestrator(),
        host=os.getenv("BUMBLE_GRPC_HOST", "[::]"),
        port=int(os.getenv("BUMBLE_GRPC_PORT", "50051")),
    )


if __name__ == "__main__":
    main()
