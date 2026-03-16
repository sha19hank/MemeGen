"""Generate a controlled human, semi-realistic meme batch.

This script is intentionally the CLI entrypoint. Core logic is split into modules:
- config: env + CLI configuration
- hf_client: Hugging Face token handling + inference client + text-to-image call
- prompt_builder: loads prompt templates from prompts/ and formats per-spec prompts
- meme_renderer: composes the two-panel meme and renders text bands via PIL

Non-negotiables (preserved)
- Two-panel vertical meme layout
- Text overlay logic (PIL bands, font fallback behavior)
- Safety Gate validation and prompt linting
- JSONL logging schema
- File naming scheme: {spec_id}_seed{seed}.png
- Hugging Face API call structure via InferenceClient(provider="hf-inference").
"""

from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

import safety_gate
from config import default_config, merge_config, parse_args
from hf_client import create_inference_client, generate_image, get_hf_token, verify_hf_token
from meme_renderer import normalize_caption_text, render_two_panel_meme
from prompt_builder import build_prompts_from_spec, load_prompt_templates


BATCH_ID = "batch_human_v1"


def log_generation_attempt(
    *,
    spec: Dict[str, str],
    prompt_top: str,
    prompt_bottom: str,
    negative_prompt: str,
    safety_report: safety_gate.SafetyReport,
    output_file: Optional[str],
    seed: int,
    model_id: str,
    width: int,
    height: int,
    guidance_scale: float,
    num_inference_steps: int,
    log_file: str,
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
        "model_id": model_id,
        "inference_params": {
            "width": width,
            "height": height,
            "guidance_scale": guidance_scale,
            "num_inference_steps": num_inference_steps,
        },
        "output_file": output_file,
        "error": error,
    }
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def _utc_now_z() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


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
    base = default_config()
    args = parse_args()
    cfg = merge_config(base, args)

    output_dir = cfg.output_dir
    log_file = os.path.join(output_dir, f"{BATCH_ID}_generation_log.jsonl")

    os.makedirs(output_dir, exist_ok=True)
    if os.path.exists(log_file):
        os.remove(log_file)

    templates = load_prompt_templates(
        base_prompt_file=cfg.base_prompt_file,
        negative_prompt_file=cfg.negative_prompt_file,
    )

    token = get_hf_token()
    verify_hf_token(token)
    client = create_inference_client(token)

    # Confirm constraints BEFORE generating.
    print("CONFIRMATION CHECKS (pre-generation):")
    print("- No animals / plush / cartoon mascots: enforced by spec + negative prompt")
    print("- Human children only (ages 7–14): enforced by spec.character_type")
    print("- Text clarity: rendered by PIL overlays (not model text)")
    print("- Two-panel vertical layout: enforced by composition")

    if cfg.batch_size <= 0:
        raise RuntimeError("--batch must be a positive integer")

    if cfg.batch_size > len(HUMAN_SPECS):
        print(
            f"Requested batch={cfg.batch_size} but only {len(HUMAN_SPECS)} specs exist; "
            f"clamping to {len(HUMAN_SPECS)}"
        )
    specs = HUMAN_SPECS[: min(cfg.batch_size, len(HUMAN_SPECS))]

    for spec in specs:
        if spec.get("character_type") != "human_child":
            raise RuntimeError(f"Spec {spec.get('spec_id')} is not human_child")

    total_generated = 0
    total_failed = 0

    total = len(specs)
    for i, spec in enumerate(specs):
        seed = cfg.seed_offset + i
        prompt_top, prompt_bottom, negative_prompt = build_prompts_from_spec(spec, templates)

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

        print(f"[{i + 1}/{total}] Generating {spec['spec_id']} (seed={seed})...")
        t0 = time.perf_counter()

        try:
            img_top = generate_image(
                client=client,
                model_id=cfg.hf_model_id,
                prompt=prompt_top,
                negative_prompt=negative_prompt,
                seed=seed,
                width=cfg.width,
                height=cfg.height,
                guidance_scale=cfg.guidance_scale,
                num_inference_steps=cfg.num_inference_steps,
            )

            # Use the same seed for both panels to preserve prior behavior.
            img_bottom = generate_image(
                client=client,
                model_id=cfg.hf_model_id,
                prompt=prompt_bottom,
                negative_prompt=negative_prompt,
                seed=seed,
                width=cfg.width,
                height=cfg.height,
                guidance_scale=cfg.guidance_scale,
                num_inference_steps=cfg.num_inference_steps,
            )

            captions = spec.get("captions") or {}
            top_text = normalize_caption_text(captions.get("top"), fallback="DON'T DO THIS.")
            bottom_text = normalize_caption_text(
                captions.get("bottom"), fallback="DO THIS INSTEAD."
            )

            canvas = render_two_panel_meme(
                img_top=img_top,
                img_bottom=img_bottom,
                width=cfg.width,
                height=cfg.height,
                top_text=top_text,
                bottom_text=bottom_text,
            )

            filename = f"{spec['spec_id']}_seed{seed}.png"
            filepath = os.path.join(output_dir, filename)
            canvas.save(filepath)

            log_generation_attempt(
                spec=spec,
                prompt_top=prompt_top,
                prompt_bottom=prompt_bottom,
                negative_prompt=negative_prompt,
                safety_report=attempt_report,
                output_file=filepath,
                seed=seed,
                model_id=cfg.hf_model_id,
                width=cfg.width,
                height=cfg.height,
                guidance_scale=cfg.guidance_scale,
                num_inference_steps=cfg.num_inference_steps,
                log_file=log_file,
                error=None,
            )

            dt = time.perf_counter() - t0
            print(f"Saved: {filepath}  (time={dt:.1f}s)")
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
                model_id=cfg.hf_model_id,
                width=cfg.width,
                height=cfg.height,
                guidance_scale=cfg.guidance_scale,
                num_inference_steps=cfg.num_inference_steps,
                log_file=log_file,
                error=err,
            )

    print("=" * 70)
    print(f"DONE: success={total_generated} failed={total_failed}")
    print(f"Output: {output_dir}/")
    print(f"Log: {log_file}")


if __name__ == "__main__":
    main()
