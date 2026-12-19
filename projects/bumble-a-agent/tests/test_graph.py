import pytest

from bumble.graph import ExecutionGraph, GraphNode

async def test_graph_runs_dependencies_in_order():
    graph = ExecutionGraph(max_concurrency=2)
    async def first(_):
        return "seed"
    async def second(values):
        return values["first"] + "-verified"
    graph.add(GraphNode("first", first))
    graph.add(GraphNode("second", second, ("first",)))
    result = await graph.run()
    assert result["second"].output == "seed-verified"
    assert result["second"].status == "completed"

async def test_graph_rejects_cycles():
    graph = ExecutionGraph()
    async def noop(_):
        return "ok"
    graph.add(GraphNode("a", noop, ("b",)))
    graph.add(GraphNode("b", noop, ("a",)))
    with pytest.raises(ValueError, match="cycle"):
        graph.validate()

async def test_failed_node_blocks_dependents_but_not_independent_nodes():
    graph = ExecutionGraph()
    async def fail(_):
        raise RuntimeError("boom")
    async def succeed(_):
        return "ok"
    graph.add(GraphNode("bad", fail))
    graph.add(GraphNode("dependent", succeed, ("bad",)))
    graph.add(GraphNode("independent", succeed))
    result = await graph.run()
    assert result["bad"].status == "failed"
    assert result["dependent"].status == "blocked"
    assert result["independent"].status == "completed"
