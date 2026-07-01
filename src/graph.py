"""
LangGraph orchestration.

Graph topology:

    intent_parser -> image_analyser -> storyboard_writer -> script_generator
        -> compiler_fixer --(success)--> renderer -> END
                          \\--(retry, count < max)--> script_generator   [loop]
                           \\--(retry, count >= max)--> failure_exit -> END

The retry loop is the Compiler<->Generator conditional edge required by 3.1:
compiler_fixer never re-writes code itself - it type-checks, retrieves the
most relevant Remotion snippet for the top error, and routes the structured
fix_context back to script_generator, which performs the targeted fix.
"""
from __future__ import annotations

from langgraph.graph import StateGraph, END

from .state import PipelineState
from .agents.intent_parser import intent_parser_node
from .agents.image_analyser import image_analyser_node
from .agents.storyboard_writer import storyboard_writer_node
from .agents.script_generator import script_generator_node
from .agents.compiler_fixer import compiler_fixer_node
from .agents.renderer import renderer_node


def failure_exit_node(state: PipelineState) -> PipelineState:
    errors = state.get("compile_result").errors if state.get("compile_result") else []
    reason = (
        f"Exceeded max_retries ({state.get('max_retries')}). "
        f"Last errors: {[e.message for e in errors]}"
    )
    return {**state, "status": "failed", "failure_reason": reason}


def route_after_compile(state: PipelineState) -> str:
    result = state.get("compile_result")
    if result and result.success:
        return "renderer"
    if state.get("retry_count", 0) >= state.get("max_retries", 3):
        return "failure_exit"
    return "script_generator"


def build_graph():
    graph = StateGraph(PipelineState)

    graph.add_node("intent_parser", intent_parser_node)
    graph.add_node("image_analyser", image_analyser_node)
    graph.add_node("storyboard_writer", storyboard_writer_node)
    graph.add_node("script_generator", script_generator_node)
    graph.add_node("compiler_fixer", compiler_fixer_node)
    graph.add_node("renderer", renderer_node)
    graph.add_node("failure_exit", failure_exit_node)

    graph.set_entry_point("intent_parser")
    graph.add_edge("intent_parser", "image_analyser")
    graph.add_edge("image_analyser", "storyboard_writer")
    graph.add_edge("storyboard_writer", "script_generator")
    graph.add_edge("script_generator", "compiler_fixer")

    graph.add_conditional_edges(
        "compiler_fixer",
        route_after_compile,
        {
            "renderer": "renderer",
            "script_generator": "script_generator",
            "failure_exit": "failure_exit",
        },
    )

    graph.add_edge("renderer", END)
    graph.add_edge("failure_exit", END)

    return graph.compile()


def render_graph_diagram(out_path: str = "sample_output/graph.mmd") -> str:
    """Writes a Mermaid diagram of the compiled graph to disk and returns it."""
    app = build_graph()
    mermaid = app.get_graph().draw_mermaid()
    with open(out_path, "w") as f:
        f.write(mermaid)
    return mermaid
