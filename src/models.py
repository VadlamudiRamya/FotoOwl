"""
Multi-model routing.

Each node gets the cheapest model that still reliably hits its required
output quality. Rationale is documented here (and mirrored in the README)
so the choice is auditable, not implicit.

  - Intent Parser   -> Haiku   : single small classification/extraction task,
                                  low ambiguity, structured output, run once.
  - Image Analyser  -> Sonnet  : needs real vision quality to pick good
                                  subjects/composition scores; Haiku vision
                                  is noticeably weaker on nuanced judgments.
  - Storyboard Writer -> Sonnet: the creative/narrative core of the pipeline;
                                  this is where quality differences are most
                                  visible to the end user, worth the spend.
  - Script Generator -> Sonnet : structured code generation benefits from a
                                  stronger model; bugs here cascade into the
                                  expensive compile/fix retry loop.
  - Compiler Fixer   -> Haiku  : the fix prompt is narrow and targeted
                                  (storyboard + script + single error +
                                  retrieved snippet) - a small model with a
                                  tight context window does this cheaply.
                                  Escalate to Sonnet only on the final retry.
  - LLM-as-judge (eval) -> Sonnet: needs the same or higher quality than the
                                  generator to be a meaningful judge.
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class ModelChoice:
    model: str
    max_tokens: int


HAIKU = "claude-haiku-4-5-20251001"
SONNET = "claude-sonnet-4-6"

MODEL_ROUTING: dict[str, ModelChoice] = {
    "intent_parser": ModelChoice(HAIKU, 1024),
    "image_analyser": ModelChoice(SONNET, 2048),
    "storyboard_writer": ModelChoice(SONNET, 3072),
    "script_generator": ModelChoice(SONNET, 4096),
    "compiler_fixer": ModelChoice(HAIKU, 2048),
    "compiler_fixer_final_attempt": ModelChoice(SONNET, 2048),
    "llm_judge": ModelChoice(SONNET, 1024),
}
