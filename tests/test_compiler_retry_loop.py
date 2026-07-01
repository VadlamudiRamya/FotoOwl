from unittest.mock import patch
from src.state import CompileResult, CompileError
from src.graph import route_after_compile, failure_exit_node


def test_route_after_compile_success_goes_to_renderer():
    state = {"compile_result": CompileResult(success=True), "retry_count": 0, "max_retries": 3}
    assert route_after_compile(state) == "renderer"


def test_route_after_compile_retries_when_under_cap():
    state = {
        "compile_result": CompileResult(success=False, errors=[CompileError(message="x", error_type="tsc")]),
        "retry_count": 1,
        "max_retries": 3,
    }
    assert route_after_compile(state) == "script_generator"


def test_route_after_compile_hits_hard_cap():
    state = {
        "compile_result": CompileResult(success=False, errors=[CompileError(message="x", error_type="tsc")]),
        "retry_count": 3,
        "max_retries": 3,
    }
    assert route_after_compile(state) == "failure_exit"


def test_failure_exit_produces_structured_failure_not_crash():
    state = {
        "compile_result": CompileResult(success=False, errors=[CompileError(message="boom", error_type="tsc")]),
        "retry_count": 3,
        "max_retries": 3,
    }
    out = failure_exit_node(state)
    assert out["status"] == "failed"
    assert "boom" in out["failure_reason"]


@patch("src.agents.compiler_fixer.get_store")
@patch("src.agents.compiler_fixer._typecheck")
def test_compiler_fixer_packages_error_and_snippet_for_retry(mock_typecheck, mock_store):
    from src.agents.compiler_fixer import compiler_fixer_node

    mock_typecheck.return_value = CompileResult(
        success=False, errors=[CompileError(message="Cannot find name 'useCurrentFrame'", error_type="tsc")]
    )
    mock_store.return_value.query_snippets.return_value = ["useCurrentFrame import example"]

    state = {"remotion_script": "bad code", "retry_count": 0, "max_retries": 3}
    out = compiler_fixer_node(state)

    assert out["retry_count"] == 1
    assert "useCurrentFrame" in out["fix_context"]
    assert "import example" in out["fix_context"]
    assert out["status"] == "running"
