from bumble.models import RuntimeMetadata
from bumble.runtime import Orchestrator

async def test_run_executes_selected_agents_and_persists(tmp_path):
    runtime = Orchestrator(str(tmp_path / "test.db"))
    result = await runtime.run("Design an inventory workflow",
                               RuntimeMetadata(active_experts=["planner", "analyst"]))
    assert result.status == "completed"
    assert {item.agent_id for item in result.results} == {"planner", "analyst"}
    assert runtime.memory.get(result.trace_id) == result

async def test_unknown_agent_is_rejected(tmp_path):
    runtime = Orchestrator(str(tmp_path / "test.db"))
    try:
        await runtime.run("task", RuntimeMetadata(active_experts=["not-real"]))
    except KeyError as exc:
        assert "Unknown agent" in str(exc)
    else:
        raise AssertionError("unknown agent should fail")

async def test_blank_task_is_rejected(tmp_path):
    runtime = Orchestrator(str(tmp_path / "test.db"))
    try:
        await runtime.run("   ")
    except ValueError:
        pass
    else:
        raise AssertionError("blank task should fail")
