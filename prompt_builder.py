from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple


@dataclass(frozen=True)
class PromptTemplates:
    base_template: str
    negative_prompt: str


def load_prompt_templates(*, base_prompt_file: str, negative_prompt_file: str) -> PromptTemplates:
    base_path = Path(base_prompt_file)
    neg_path = Path(negative_prompt_file)

    base_text = base_path.read_text(encoding="utf-8")
    neg_text = neg_path.read_text(encoding="utf-8")

    # Normalize whitespace conservatively; keep content otherwise untouched.
    base_template = "\n".join(line.rstrip() for line in base_text.splitlines()).strip()
    negative_prompt = "\n".join(line.rstrip() for line in neg_text.splitlines()).strip()

    if not base_template:
        raise RuntimeError(f"Base prompt template is empty: {base_path}")
    if not negative_prompt:
        raise RuntimeError(f"Negative prompt file is empty: {neg_path}")

    return PromptTemplates(base_template=base_template, negative_prompt=negative_prompt)


def build_prompts_from_spec(
    spec: Dict[str, str],
    templates: PromptTemplates,
) -> Tuple[str, str, str]:
    """Build per-panel prompts and a shared negative prompt.

    Preserves the prior structure:
    - both prompts include the same style anchors
    - top includes a safety anchor ("no violence")
    - bottom includes a tone anchor ("calm constructive tone")

    Template placeholders supported in base_prompt.txt:
    - {setting}
    - {behavior}
    - {extra}
    """

    setting = spec["setting"]
    wrong = spec["wrong_behavior"]
    right = spec["right_behavior"]

    try:
        prompt_top = templates.base_template.format(
            setting=setting,
            behavior=wrong,
            extra="no violence",
        )
        prompt_bottom = templates.base_template.format(
            setting=setting,
            behavior=right,
            extra="calm constructive tone",
        )
    except Exception as e:
        raise RuntimeError(
            "Base prompt template formatting failed. Ensure it contains only the supported "
            "placeholders: {setting}, {behavior}, {extra}."
        ) from e

    # Keep prompts short to satisfy Safety Gate prompt token budget guard.
    prompt_top = " ".join(prompt_top.split())
    prompt_bottom = " ".join(prompt_bottom.split())
    negative_prompt = " ".join(templates.negative_prompt.split())

    return prompt_top.strip(), prompt_bottom.strip(), negative_prompt.strip()
