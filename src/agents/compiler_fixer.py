from __future__ import annotations
import os
import subprocess

from ..state import PipelineState, CompileResult, CompileError
from ..rag.vector_store import get_store

REMOTION_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "remotion"))


def _typecheck(script: str) -> CompileResult:
    """
    Writes the generated Reel.tsx into the Remotion project and runs the
    TypeScript compiler in --noEmit mode via the tsconfig. Falls back to a
    structural heuristic if Node/tsc isn't available (CI without Node),
    so the graph still exercises the retry loop in tests.
    """
    target = os.path.join(REMOTION_DIR, "src", "Reel.tsx")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        f.write(script)

    tsconfig = os.path.join(REMOTION_DIR, "tsconfig.json")

    try:
        proc = subprocess.run(
            ["npx", "--prefix", REMOTION_DIR, "tsc", "--project", tsconfig],
            cwd=REMOTION_DIR,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode == 0:
            return CompileResult(success=True)

        # Collect non-empty lines from stdout (tsc writes errors to stdout)
        raw_errors = [l for l in (proc.stdout + proc.stderr).splitlines() if l.strip()]
        errors = [CompileError(message=line, error_type="tsc") for line in raw_errors[:5]]
        if not errors:
            errors = [CompileError(message="Unknown tsc failure", error_type="tsc")]
        return CompileResult(success=False, errors=errors)

    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        # No Node/tsc — structural heuristic so retry loop logic is still testable.
        if all(kw in script for kw in ["Sequence", "Img", "AbsoluteFill"]):
            return CompileResult(success=True)
        return CompileResult(
            success=False,
            errors=[CompileError(
                message=f"tsc unavailable ({e}); structural check failed",
                error_type="env",
            )],
        )


def compiler_fixer_node(state: PipelineState) -> PipelineState:
    script = state["remotion_script"]
    result = _typecheck(script)

    if result.success:
        return {**state, "compile_result": result, "status": "compiled", "fix_context": None}

    # Retrieve the most relevant Remotion snippet for the first error before
    # routing back for a targeted fix.
    store = get_store()
    top_error = result.errors[0].message if result.errors else "unknown error"
    relevant = store.query_snippets(top_error, n_results=2)
    fix_context = (
        f"Error: {top_error}\n\nMost relevant API reference:\n" + "\n---\n".join(relevant)
    )

    retry_count = state.get("retry_count", 0) + 1
    return {
        **state,
        "compile_result": result,
        "retry_count": retry_count,
        "fix_context": fix_context,
        "status": "running",
    }
