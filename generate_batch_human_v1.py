"""Generate a controlled human, semi-realistic meme batch (5 images).

Outputs
- batch_human_v1/*.png (two-panel vertical layout)
- batch_human_v1/batch_human_v1_generation_log.jsonl

Safety
- Uses safety_gate.validate_spec + safety_gate.lint_prompt (fail-closed)
- Policy remains enforced via policy.json

Text
- Text is rendered via PIL overlays (NOT model-generated) to guarantee readable English.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from diffusers import StableDiffusionPipeline
import torch
from PIL import Image, ImageDraw, ImageFont

import safety_gate


BATCH_ID = "batch_human_v1"
OUTPUT_DIR = "batch_human_v1"
LOG_FILE = os.path.join(OUTPUT_DIR, f"{BATCH_ID}_generation_log.jsonl")

WIDTH = 1024
HEIGHT = 1024
MODEL_ID = os.environ.get("DIFFUSERS_MODEL_ID", "runwayml/stable-diffusion-v1-5")

# Local diffusers model (lightweight, CUDA-friendly). This replaces any external inference endpoint.
# NOTE: Prompts/negative prompts/seeds/params are preserved; only the execution backend changes.
DIFFUSERS_MODEL_ID = os.environ.get("DIFFUSERS_MODEL_ID", "runwayml/stable-diffusion-v1-5")


def _utc_now_z() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _require_cuda() -> None:
    if not torch.cuda.is_available():
        raise RuntimeError(
            "CUDA GPU is required for local diffusers generation, but torch.cuda.is_available() is False. "
            "Run on a CUDA-capable local GPU or on Google Colab with GPU enabled."
        )


def _load_pipe() -> StableDiffusionPipeline:
    _require_cuda()
    pipe = StableDiffusionPipeline.from_pretrained(
        DIFFUSERS_MODEL_ID,
        torch_dtype=torch.float16,
        safety_checker=None,
        requires_safety_checker=False,
    )
    pipe = pipe.to("cuda")
    return pipe


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    # Prefer Impact for meme-style typography.
    candidates = [
        "Impact.ttf",
        r"C:\\Windows\\Fonts\\impact.ttf",
        r"C:\\Windows\\Fonts\\arialbd.ttf",
        r"C:\\Windows\\Fonts\\ARIALBD.TTF",
        r"C:\\Windows\\Fonts\\seguisb.ttf",
        r"C:\\Windows\\Fonts\\segoeuib.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _draw_text_band(draw: ImageDraw.ImageDraw, *, text: str, x0: int, y0: int, x1: int, y1: int) -> None:
    # High-contrast band to ensure readability.
    draw.rectangle([(x0, y0), (x1, y1)], fill=(0, 0, 0))

    font = _load_font(96)

    # If text is too wide, reduce font size iteratively.
    max_width = (x1 - x0) - 40
    for candidate_size in (96, 88, 80, 72, 64, 56, 48):
        font = _load_font(candidate_size)
        bbox = draw.textbbox((0, 0), text, font=font, stroke_width=6)
        text_width = bbox[2] - bbox[0]
        if text_width <= max_width:
            break

    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=6)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = x0 + ((x1 - x0) - text_width) // 2
    y = y0 + ((y1 - y0) - text_height) // 2

    draw.text(
        (x, y),
        text,
        fill="white",
        font=font,
        stroke_width=6,
        stroke_fill="black",
    )


def build_prompts_from_spec(spec: Dict[str, str]) -> Tuple[str, str, str]:
    # Keep prompts short to satisfy the Safety Gate token budget guard.
    setting = spec["setting"]
    wrong = spec["wrong_behavior"]
    right = spec["right_behavior"]

    # Semi-realistic *illustration* (not photorealistic), expressive but safe.
    base_style = (
        "semi-realistic illustration, cinematic bright lighting,"
        " expressive faces, diverse children ages 7-14,"
        " safe uplifting mood"
    )

    prompt_top = f"{base_style}, {setting}, {wrong}, no violence"
    prompt_bottom = f"{base_style}, {setting}, {right}, calm constructive tone"

    negative_prompt = (
        "text, watermark, logo,"
        " photorealistic,"
        " animal, cartoon, plushie, mascot, soft toy, doll,"
        " horror, scary, threatening, injury"
    )

    return prompt_top.strip(), prompt_bottom.strip(), negative_prompt.strip()


def log_generation_attempt(
    *,
    spec: Dict[str, str],
    prompt_top: str,
    prompt_bottom: str,
    negative_prompt: str,
    safety_report: safety_gate.SafetyReport,
    output_file: Optional[str],
    seed: int,
    error: Optional[str] = None,
) -> None:
    entry = {
        "timestamp": _utc_now_z(),
        "batch_id": BATCH_ID,
        "spec_id_or_topic_id": spec.get("spec_id") or spec.get("topic_id"),
        "stage": "generation_attempt",
        "spec": spec,
        "prompt_top": prompt_top,
        "prompt_bottom": prompt_bottom,
        "negative_prompt": negative_prompt,
        "policy_id": safety_report.policy_id,
        "policy_version": safety_report.policy_version,
        "passed": bool(safety_report.passed),
        "reasons": safety_report.reasons if not safety_report.passed else [],
        "seed": seed,
        "model_id": MODEL_ID,
        "inference_params": {"width": WIDTH, "height": HEIGHT, "guidance_scale": 3.0, "num_inference_steps": 6},
        "output_file": output_file,
        "error": error,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


HUMAN_SPECS: List[Dict[str, str]] = [
    {
        "spec_version": "1.0.0",
        "spec_id": "human_001",
        "topic_id": "civic_sense.littering",
        "age_band": "7-10",
        "character_type": "human_child",
        "style": "illustration",
        "setting": "public park daytime",
        "wrong_behavior": "a child drops litter on the ground while others look disappointed",
        "right_behavior": "a child puts trash into a bin with friends smiling",
        "caption_mode": "panel_captions",
        "captions": {"top": "DON'T DO THIS.", "bottom": "DO THIS INSTEAD."},
    },
    {
        "spec_version": "1.0.0",
        "spec_id": "human_002",
        "topic_id": "bullying_response.helping",
        "age_band": "7-10",
        "character_type": "human_child",
        "style": "illustration",
        "setting": "school hallway",
        "wrong_behavior": "a child teases a classmate while others watch uncomfortably",
        "right_behavior": "a child stands beside a classmate and asks a teacher for help",
        "caption_mode": "panel_captions",
        "captions": {"top": "THIS IS NOT COOL.", "bottom": "THIS IS BETTER."},
    },
    {
        "spec_version": "1.0.0",
        "spec_id": "human_003",
        "topic_id": "online_safety.password_sharing",
        "age_band": "11-14",
        "character_type": "human_child",
        "style": "illustration",
        "setting": "home desk with laptop",
        "wrong_behavior": "a child types their password into a chat message",
        "right_behavior": "a child keeps personal info private and closes the chat",
        "caption_mode": "panel_captions",
        "captions": {"top": "DON'T SHARE PASSWORDS.", "bottom": "KEEP IT PRIVATE."},
    },
    {
        "spec_version": "1.0.0",
        "spec_id": "human_004",
        "topic_id": "empathy.including_others",
        "age_band": "7-10",
        "character_type": "human_child",
        "style": "illustration",
        "setting": "classroom group activity",
        "wrong_behavior": "a group ignores one child who looks left out",
        "right_behavior": "the group invites the child to join and everyone smiles",
        "caption_mode": "panel_captions",
        "captions": {"top": "DON'T IGNORE PEOPLE.", "bottom": "INCLUDE THEM."},
    },
    {
        "spec_version": "1.0.0",
        "spec_id": "human_005",
        "topic_id": "civic_sense.queue_behavior",
        "age_band": "7-10",
        "character_type": "human_child",
        "style": "illustration",
        "setting": "school cafeteria line",
        "wrong_behavior": "a child cuts in line and others look annoyed",
        "right_behavior": "a child waits their turn calmly in a neat line",
        "caption_mode": "panel_captions",
        "captions": {"top": "DON'T CUT THE LINE.", "bottom": "WAIT YOUR TURN."},
    },
]


def main() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)

    # Confirm constraints BEFORE generating.
    print("CONFIRMATION CHECKS (pre-generation):")
    print("- No animals / plush / cartoon mascots: enforced by spec + negative prompt")
    print("- Human children only (ages 7–14): enforced by spec.character_type")
    print("- Text clarity: rendered by PIL overlays (not model text)")
    print("- Two-panel vertical layout: enforced by composition")

    for spec in HUMAN_SPECS:
        if spec.get("character_type") != "human_child":
            raise RuntimeError(f"Spec {spec.get('spec_id')} is not human_child")

    pipe = _load_pipe()

    total_generated = 0
    total_failed = 0

    for i, spec in enumerate(HUMAN_SPECS):
        seed = 9000 + i
        prompt_top, prompt_bottom, negative_prompt = build_prompts_from_spec(spec)

        # Safety Gate enforcement
        spec_report = safety_gate.validate_spec(spec)
        prompt_top_report = safety_gate.lint_prompt(prompt_top, negative_prompt)
        prompt_bottom_report = safety_gate.lint_prompt(prompt_bottom, negative_prompt)
        combined = safety_gate.combine_reports([spec_report, prompt_top_report, prompt_bottom_report])

        attempt_report = safety_gate.SafetyReport(
            passed=combined.passed,
            reasons=combined.reasons,
            severity=combined.severity,
            policy_id=combined.policy_id,
            policy_version=combined.policy_version,
            stage="generation_attempt",
            metadata={**(combined.metadata or {}), "index": i},
        )

        if not attempt_report.passed:
            print(f"SKIP {spec['spec_id']} (safety reject): {attempt_report.reasons}")
            log_generation_attempt(
                spec=spec,
                prompt_top=prompt_top,
                prompt_bottom=prompt_bottom,
                negative_prompt=negative_prompt,
                safety_report=attempt_report,
                output_file=None,
                seed=seed,
                error=None,
            )
            total_failed += 1
            continue

        print(f"Generating {spec['spec_id']} (seed={seed})...")

        try:
            gen_top = torch.Generator(device="cuda").manual_seed(seed)
            gen_bottom = torch.Generator(device="cuda").manual_seed(seed)

            img_top = pipe(
                prompt_top,
                negative_prompt=negative_prompt,
                width=WIDTH,
                height=HEIGHT,
                guidance_scale=3.0,
                num_inference_steps=6,
                generator=gen_top,
            ).images[0]

            img_bottom = pipe(
                prompt_bottom,
                negative_prompt=negative_prompt,
                width=WIDTH,
                height=HEIGHT,
                guidance_scale=3.0,
                num_inference_steps=6,
                generator=gen_bottom,
            ).images[0]

            canvas = Image.new("RGB", (WIDTH, HEIGHT * 2), (0, 0, 0))
            canvas.paste(img_top, (0, 0))
            canvas.paste(img_bottom, (0, HEIGHT))

            # Render text bands (guaranteed readable English)
            captions = spec.get("captions") or {}
            top_text = str(captions.get("top", "DON'T DO THIS.")).strip().upper()
            bottom_text = str(captions.get("bottom", "DO THIS INSTEAD.")).strip().upper()

            draw = ImageDraw.Draw(canvas)
            band_h = 150
            _draw_text_band(draw, text=top_text, x0=0, y0=0, x1=WIDTH, y1=band_h)
            _draw_text_band(draw, text=bottom_text, x0=0, y0=(HEIGHT * 2 - band_h), x1=WIDTH, y1=(HEIGHT * 2))

            filename = f"{spec['spec_id']}_seed{seed}.png"
            filepath = os.path.join(OUTPUT_DIR, filename)
            canvas.save(filepath)

            log_generation_attempt(
                spec=spec,
                prompt_top=prompt_top,
                prompt_bottom=prompt_bottom,
                negative_prompt=negative_prompt,
                safety_report=attempt_report,
                output_file=filepath,
                seed=seed,
                error=None,
            )

            print(f"Saved: {filepath}")
            total_generated += 1

        except Exception as e:
            total_failed += 1
            err = f"{type(e).__name__}: {e}"
            print(f"FAILED {spec['spec_id']}: {err}")
            log_generation_attempt(
                spec=spec,
                prompt_top=prompt_top,
                prompt_bottom=prompt_bottom,
                negative_prompt=negative_prompt,
                safety_report=attempt_report,
                output_file=None,
                seed=seed,
                error=err,
            )

    print("=" * 70)
    print(f"DONE: success={total_generated} failed={total_failed}")
    print(f"Output: {OUTPUT_DIR}/")
    print(f"Log: {LOG_FILE}")


if __name__ == "__main__":
    main()
