from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence


@dataclass(frozen=True)
class GeneratorConfig:
    hf_model_id: str
    batch_size: int
    width: int
    height: int
    num_inference_steps: int
    guidance_scale: float
    output_dir: str
    seed_offset: int
    base_prompt_file: str
    negative_prompt_file: str


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not str(raw).strip():
        return default
    return int(str(raw).strip())


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or not str(raw).strip():
        return default
    return float(str(raw).strip())


def _env_str(name: str, default: str) -> str:
    raw = os.environ.get(name)
    if raw is None:
        return default
    value = str(raw).strip()
    return value or default


def _default_prompts_dir() -> Path:
    return Path(__file__).resolve().parent / "prompts"


def default_config() -> GeneratorConfig:
    prompts_dir = Path(_env_str("PROMPTS_DIR", str(_default_prompts_dir()))).resolve()

    # Keep defaults aligned with the current script behavior.
    return GeneratorConfig(
        hf_model_id=_env_str("HF_MODEL_ID", "stabilityai/stable-diffusion-xl-base-1.0"),
        batch_size=_env_int("BATCH_SIZE", 5),
        width=_env_int("IMAGE_WIDTH", 1024),
        height=_env_int("IMAGE_HEIGHT", 1024),
        num_inference_steps=_env_int("HF_NUM_INFERENCE_STEPS", 35),
        guidance_scale=_env_float("HF_GUIDANCE_SCALE", 9.0),
        output_dir=_env_str("OUTPUT_DIR", "batch_human_v1"),
        seed_offset=_env_int("SEED_OFFSET", 9000),
        base_prompt_file=_env_str(
            "BASE_PROMPT_FILE", str(prompts_dir / "base_prompt.txt")
        ),
        negative_prompt_file=_env_str(
            "NEGATIVE_PROMPT_FILE", str(prompts_dir / "negative_prompt.txt")
        ),
    )


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate a controlled child-safe two-panel meme batch (WRONG/RIGHT) "
            "using Hugging Face Inference."
        )
    )

    parser.add_argument(
        "--hf-model-id",
        "--model",
        dest="hf_model_id",
        help="Hugging Face model id (overrides HF_MODEL_ID)",
    )
    parser.add_argument(
        "--batch",
        dest="batch_size",
        type=int,
        help="Number of specs to generate (overrides BATCH_SIZE)",
    )
    parser.add_argument(
        "--width",
        dest="width",
        type=int,
        help="Image width per panel (overrides IMAGE_WIDTH)",
    )
    parser.add_argument(
        "--height",
        dest="height",
        type=int,
        help="Image height per panel (overrides IMAGE_HEIGHT)",
    )
    parser.add_argument(
        "--steps",
        dest="num_inference_steps",
        type=int,
        help="Inference steps (overrides HF_NUM_INFERENCE_STEPS)",
    )
    parser.add_argument(
        "--guidance",
        dest="guidance_scale",
        type=float,
        help="Guidance scale (overrides HF_GUIDANCE_SCALE)",
    )
    parser.add_argument(
        "--output",
        dest="output_dir",
        help="Output directory (overrides OUTPUT_DIR)",
    )
    parser.add_argument(
        "--seed-offset",
        dest="seed_offset",
        type=int,
        help="Seed base offset (overrides SEED_OFFSET)",
    )

    parser.add_argument(
        "--prompts-dir",
        dest="prompts_dir",
        help=(
            "Directory containing base_prompt.txt and negative_prompt.txt "
            "(overrides PROMPTS_DIR)"
        ),
    )
    parser.add_argument(
        "--prompt-template-file",
        "--base-prompt-file",
        dest="base_prompt_file",
        help=(
            "Path to base prompt template file (overrides BASE_PROMPT_FILE). "
            "Should contain {setting}, {behavior}, {extra} placeholders."
        ),
    )
    parser.add_argument(
        "--negative-prompt-file",
        dest="negative_prompt_file",
        help=(
            "Path to negative prompt file (overrides NEGATIVE_PROMPT_FILE). "
            "Treated as plain text."
        ),
    )

    return parser.parse_args(argv)


def merge_config(base: GeneratorConfig, args: argparse.Namespace) -> GeneratorConfig:
    prompts_dir: Optional[Path] = None
    if getattr(args, "prompts_dir", None):
        prompts_dir = Path(str(args.prompts_dir)).resolve()

    base_prompt_file = args.base_prompt_file
    negative_prompt_file = args.negative_prompt_file

    if prompts_dir is not None:
        if base_prompt_file is None:
            base_prompt_file = str(prompts_dir / "base_prompt.txt")
        if negative_prompt_file is None:
            negative_prompt_file = str(prompts_dir / "negative_prompt.txt")

    # Legacy alias: MAX_SPECS previously limited batch for demos.
    # If set and no explicit CLI/env batch_size override is provided, honor it.
    # This preserves prior developer workflows without affecting default behavior.
    max_specs_raw = os.environ.get("MAX_SPECS")
    legacy_max_specs = None
    if max_specs_raw is not None and str(max_specs_raw).strip():
        try:
            legacy_max_specs = int(str(max_specs_raw).strip())
        except Exception:
            legacy_max_specs = None

    batch_size = base.batch_size
    if legacy_max_specs and legacy_max_specs > 0:
        batch_size = legacy_max_specs

    return GeneratorConfig(
        hf_model_id=args.hf_model_id or base.hf_model_id,
        batch_size=(args.batch_size if args.batch_size is not None else batch_size),
        width=args.width or base.width,
        height=args.height or base.height,
        num_inference_steps=(
            args.num_inference_steps
            if args.num_inference_steps is not None
            else base.num_inference_steps
        ),
        guidance_scale=(
            args.guidance_scale
            if args.guidance_scale is not None
            else base.guidance_scale
        ),
        output_dir=args.output_dir or base.output_dir,
        seed_offset=(args.seed_offset if args.seed_offset is not None else base.seed_offset),
        base_prompt_file=base_prompt_file or base.base_prompt_file,
        negative_prompt_file=negative_prompt_file or base.negative_prompt_file,
    )
