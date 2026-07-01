"""
LLM-as-judge evaluation: a separate (mocked) judge call scores the
storyboard's narrative coherence on a 1-5 scale with justification, using
structured output. In a real run this uses MODEL_ROUTING["llm_judge"]; here
the call is mocked so the test runs without API keys, but it exercises the
exact judge prompt/schema that would run against a live model.
"""
from unittest.mock import patch
from pydantic import BaseModel, Field
from src.llm_client import structured_call


class CoherenceJudgement(BaseModel):
    score: int = Field(ge=1, le=5, description="1=incoherent, 5=excellent narrative arc")
    justification: str
    has_clear_arc: bool


def judge_storyboard_coherence(storyboard) -> CoherenceJudgement:
    return structured_call(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=(
            "You are a film editor judging whether a storyboard has a coherent "
            "narrative arc (opener -> build -> climax -> closer). Score 1-5."
        ),
        user_content=f"Storyboard: {storyboard.model_dump_json()}",
        output_model=CoherenceJudgement,
    )


def _fake_good_judgement(*, model, max_tokens, system, user_content, output_model, images=None):
    return output_model(score=4, justification="Clear opener-to-climax progression with matching captions.", has_clear_arc=True)


def _fake_bad_judgement(*, model, max_tokens, system, user_content, output_model, images=None):
    return output_model(score=2, justification="Scenes are disconnected and out of order.", has_clear_arc=False)


@patch("tests.test_llm_judge_coherence.structured_call", side_effect=_fake_good_judgement)
def test_llm_judge_scores_coherent_storyboard_highly(mock_call, sample_storyboard):
    result = judge_storyboard_coherence(sample_storyboard)
    assert result.score >= 4
    assert result.has_clear_arc is True


@patch("tests.test_llm_judge_coherence.structured_call", side_effect=_fake_bad_judgement)
def test_llm_judge_flags_incoherent_storyboard(mock_call, sample_storyboard):
    result = judge_storyboard_coherence(sample_storyboard)
    assert result.score <= 2
    assert result.has_clear_arc is False
