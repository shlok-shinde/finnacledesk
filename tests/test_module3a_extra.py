"""Extra tests for Module 3a that the locked test file does not cover."""
import pytest

from mcp_runtime import call_tool, run_with_mcp
from finnacle_mcp_server.server import GetMyExpenseClaimsInput


def test_unknown_employee_gets_empty_list():
    """An employee not in the CSV (E999) should get an empty list, not an error."""
    claims = run_with_mcp(lambda session: call_tool(session, "get_my_expense_claims", {}, "E999"))
    assert claims == [], f"Expected empty list for unknown employee, got {claims}"


def test_logging_does_not_break_mcp():
    """The tool logs to stderr; this test proves MCP protocol still works (no stdout pollution)."""
    # If logging went to stdout instead of stderr, the MCP protocol would break
    # and this call would fail with a JSON-RPC error
    claims = run_with_mcp(lambda session: call_tool(session, "get_my_expense_claims", {}, "E017"))
    
    # E017 has one claim (EXP-0033)
    assert isinstance(claims, list), "Expected a list of claims"
    assert len(claims) == 1, f"Expected 1 claim for E017, got {len(claims)}"
    assert claims[0]["claim_id"] == "EXP-0033"


def test_empty_input_model_has_no_fields():
    """The Pydantic input model must have no fields, so the tool's input schema is empty."""
    # Create an instance (should work with no arguments)
    instance = GetMyExpenseClaimsInput()
    
    # Check the model has no fields
    assert GetMyExpenseClaimsInput.model_fields == {}, (
        f"GetMyExpenseClaimsInput should have no fields, but has: {list(GetMyExpenseClaimsInput.model_fields.keys())}"
    )
