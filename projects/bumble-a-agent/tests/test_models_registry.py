import pytest
from pydantic import ValidationError

from bumble.agents import PlannerAgent
from bumble.models import RuntimeMetadata
from bumble.registry import AgentRegistry

def test_metadata_rejects_invalid_values():
    with pytest.raises(ValidationError):
        RuntimeMetadata.model_validate({"reasoning_mode": "godmode"})

def test_metadata_requires_at_least_one_agent():
    with pytest.raises(ValidationError):
        RuntimeMetadata(active_experts=[])

def test_registry_rejects_duplicate_agent():
    registry = AgentRegistry()
    registry.register(PlannerAgent())
    with pytest.raises(ValueError):
        registry.register(PlannerAgent())
