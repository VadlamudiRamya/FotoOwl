from unittest.mock import patch
from src.graph import build_graph
from src.state import VideoIntent, ImageAnalysis, ImageAnalysisItem, Storyboard, StoryboardScene, CompileResult, CompileError


def _intent(prompt):
    return VideoIntent(
        pacing="slow", visual_style="cinematic", caption_tone="emotional",
        transition_preference="crossfade", target_duration_seconds=10,
        rationale="test",
    )


def _analysis(images):
    return ImageAnalysis(items=[
        ImageAnalysisItem(filename="a.jpg", description="x", dominant_subjects=[], mood="x",
                           quality_score=0.9, suggested_use="opener"),
    ])


def _storyboard(intent, analysis):
    return Storyboard(
        title="T", scenes=[
            StoryboardScene(scene_id="s1", image_filename="a.jpg", start_seconds=0, duration_seconds=4,
                             caption="hi", transition_in="crossfade", camera_motion="static")
        ],
        total_duration_seconds=4, narrative_summary="x",
    )


@patch("src.agents.compiler_fixer._typecheck", return_value=CompileResult(success=True))
@patch("src.agents.compiler_fixer.get_store")
@patch("src.agents.renderer.subprocess.run")
@patch("src.agents.script_generator.get_store")
@patch("src.agents.script_generator.structured_call")
@patch("src.agents.storyboard_writer.get_store")
@patch("src.agents.storyboard_writer.structured_call")
@patch("src.agents.image_analyser.structured_call")
@patch("src.agents.image_analyser.os.listdir", return_value=["a.jpg"])
@patch("src.agents.image_analyser._load_image", return_value={"media_type": "image/jpeg", "data": "Zm9v"})
@patch("src.agents.intent_parser.structured_call")
def test_full_pipeline_reaches_render_on_first_try(
    mock_intent, mock_load_img, mock_listdir, mock_img_analysis,
    mock_sb_call, mock_sb_store, mock_script_call, mock_script_store,
    mock_render_subproc, mock_compiler_store, mock_typecheck,
):
    mock_intent.side_effect = lambda **kw: _intent(kw["user_content"])
    mock_img_analysis.side_effect = lambda **kw: _analysis(None)
    mock_sb_store.return_value.query_style.return_value = ["style guidance"]
    mock_sb_call.side_effect = lambda **kw: _storyboard(None, None)
    mock_script_store.return_value.query_snippets.return_value = ["snippet"]

    from pydantic import BaseModel
    class FakeScriptOut(BaseModel):
        code: str = "export const Reel = () => null;"
        notes: str = "ok"
    mock_script_call.return_value = FakeScriptOut()

    class FakeProc:
        returncode = 0
        stderr = ""
    mock_render_subproc.return_value = FakeProc()

    import os
    os.makedirs("remotion/out", exist_ok=True)
    open("remotion/out/reel.mp4", "a").close()

    app = build_graph()
    final = app.invoke({
        "image_dir": "images", "user_prompt": "Cinematic wedding reel",
        "retry_count": 0, "max_retries": 3, "status": "running", "fix_context": None,
    })

    assert final["status"] == "rendered"
    assert final["compile_result"].success is True


@patch("src.agents.compiler_fixer._typecheck", return_value=CompileResult(
    success=False, errors=[CompileError(message="persistent error", error_type="tsc")]))
@patch("src.agents.compiler_fixer.get_store")
@patch("src.agents.script_generator.get_store")
@patch("src.agents.script_generator.structured_call")
@patch("src.agents.storyboard_writer.get_store")
@patch("src.agents.storyboard_writer.structured_call")
@patch("src.agents.image_analyser.structured_call")
@patch("src.agents.image_analyser.os.listdir", return_value=["a.jpg"])
@patch("src.agents.image_analyser._load_image", return_value={"media_type": "image/jpeg", "data": "Zm9v"})
@patch("src.agents.intent_parser.structured_call")
def test_pipeline_exits_gracefully_after_max_retries(
    mock_intent, mock_load_img, mock_listdir, mock_img_analysis,
    mock_sb_call, mock_sb_store, mock_script_call, mock_script_store,
    mock_compiler_store, mock_typecheck,
):
    mock_intent.side_effect = lambda **kw: _intent(kw["user_content"])
    mock_img_analysis.side_effect = lambda **kw: _analysis(None)
    mock_sb_store.return_value.query_style.return_value = ["style guidance"]
    mock_sb_call.side_effect = lambda **kw: _storyboard(None, None)
    mock_script_store.return_value.query_snippets.return_value = ["snippet"]
    mock_compiler_store.return_value.query_snippets.return_value = ["fix snippet"]

    from pydantic import BaseModel
    class FakeScriptOut(BaseModel):
        code: str = "broken code"
        notes: str = "ok"
    mock_script_call.return_value = FakeScriptOut()

    app = build_graph()
    final = app.invoke({
        "image_dir": "images", "user_prompt": "Upbeat birthday reel",
        "retry_count": 0, "max_retries": 2, "status": "running", "fix_context": None,
    })

    # Must exit gracefully with a structured failure, never raise.
    assert final["status"] == "failed"
    assert "persistent error" in final["failure_reason"]
    assert final["retry_count"] >= 2
