# Human Semi‑Realistic Moral Meme Generator (Two‑Panel)

Generates **child‑safe, semi‑realistic illustrated** “moral meme” images for ages **7–14**.
Each output is a **two‑panel vertical meme**:
- **Top panel:** WRONG behavior
- **Bottom panel:** RIGHT behavior
- **Bold, readable English text** is rendered on both panels (via PIL overlay for guaranteed legibility).

This repo is designed for research and educational dataset creation with **fail‑closed safety validation**.

## What it generates
A controlled test batch writes **5 images** to:
- `batch_human_v1/`
  - `human_001_seed9000.png` … `human_005_seed9004.png`
  - `batch_human_v1_generation_log.jsonl`

Images are composed from two locally generated panels (top/bottom), then meme text bands are drawn on top.

## Safety Gate (fail‑closed)
Before any image is generated, the pipeline enforces:
- `safety_gate.validate_spec(spec)`
- `safety_gate.lint_prompt(prompt, negative_prompt)`

If any check fails, the attempt is **skipped and logged** with reasons.
Policy rules live in `policy.json`.

## Install (Hugging Face Inference API)
This project runs generation via the **Hugging Face Inference API** (no local GPU required).

You must provide your own Hugging Face token via environment variable.

### 1) Set your Hugging Face token (required)

Token is read from environment variables only, in this order:
- `HF_TOKEN` (primary)
- `HUGGINGFACEHUB_API_TOKEN` (secondary)
- `HUGGINGFACE_TOKEN` (fallback)

If none are set, generation fails fast with:
`Missing Hugging Face token. Set HF_TOKEN environment variable.`

Windows (PowerShell, current session):

```powershell
$env:HF_TOKEN = "hf_..."
```

Windows (PowerShell, persist for future shells):

```powershell
setx HF_TOKEN "hf_..."
```

macOS / Linux (bash/zsh, current session):

```bash
export HF_TOKEN="hf_..."
```

### 2) Create and activate a virtual environment

1) Create and activate a virtual environment

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

### 3) Install Python dependencies

```bash
pip install -r requirements.txt
```

## Configuration
The generator is configurable via **CLI arguments** and/or **environment variables**.

Defaults are chosen so `python generate_batch_human_v1.py` behaves the same as the prior controlled demo (5 specs, 1024×1024 panels, fixed seed offsets).

### Environment variables
- **Hugging Face (required)**
  - `HF_TOKEN` (primary)
  - `HUGGINGFACEHUB_API_TOKEN` (secondary)
  - `HUGGINGFACE_TOKEN` (fallback)
- **Model / inference**
  - `HF_MODEL_ID` (default: `stabilityai/stable-diffusion-xl-base-1.0`)
  - `HF_NUM_INFERENCE_STEPS` (default: `35`)
  - `HF_GUIDANCE_SCALE` (default: `9.0`)
- **Batch / output**
  - `BATCH_SIZE` (default: `5`)
  - `OUTPUT_DIR` (default: `batch_human_v1`)
  - `SEED_OFFSET` (default: `9000`)
- **Image size (per panel)**
  - `IMAGE_WIDTH` (default: `1024`)
  - `IMAGE_HEIGHT` (default: `1024`)
- **Prompt templates**
  - `PROMPTS_DIR` (default: `prompts/`)
  - `BASE_PROMPT_FILE` (default: `prompts/base_prompt.txt`)
  - `NEGATIVE_PROMPT_FILE` (default: `prompts/negative_prompt.txt`)

CLI arguments override environment variables.

### Model selection
Set `HF_MODEL_ID` (or pass `--model/--hf-model-id`).

If you see a `404 Not Found` during generation, it usually means the selected model is not available through your current Hugging Face Inference configuration.

Example (Windows PowerShell):

```powershell
$env:HF_MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"
```

## Run

### Default (backward compatible)
Runs the default controlled batch (5 specs) with defaults:

```bash
python generate_batch_human_v1.py
```

Before generation, the script performs a token preflight check against Hugging Face.

### CLI examples
Generate 10 images (or up to the number of available specs), sized 1024×1024, into a custom output directory:

```bash
python generate_batch_human_v1.py --batch 10 --width 1024 --height 1024 --output demo_batch
```

Tune inference parameters:

```bash
python generate_batch_human_v1.py --steps 35 --guidance 9.0
```

Set a different deterministic seed base:

```bash
python generate_batch_human_v1.py --seed-offset 12345
```

## Run on Google Colab
If you don’t want to install locally, you can run on Colab.
See: `RUN_ON_COLAB.md`

## Output structure
- **Images:** `batch_human_v1/*.png`
- **Logs:** `batch_human_v1/batch_human_v1_generation_log.jsonl`

Each JSONL row records:
- timestamp, batch_id, spec/topic id
- prompts + negative prompt
- policy id/version
- pass/fail + reasons
- seed + inference params
- output filepath (or error)

## Changing prompt style (no code changes)
Edit the prompt templates in `prompts/`:
- `prompts/base_prompt.txt` — base prompt template with placeholders:
  - `{setting}`
  - `{behavior}`
  - `{extra}`
- `prompts/negative_prompt.txt` — negative prompt (plain text)

You can also point to custom prompt files:

```bash
python generate_batch_human_v1.py --prompts-dir prompts
python generate_batch_human_v1.py --prompt-template-file prompts/base_prompt.txt --negative-prompt-file prompts/negative_prompt.txt
```

## Notes for public release
- Generated outputs (`batch_human_v1/`, `batch_*/`, `*.png`, `*generation_log.jsonl`) are ignored by default via `.gitignore`.
- The repository contains **no hardcoded secrets**. Provide your HF token via environment variables.

## License / model terms
When selecting a model via `HF_MODEL_ID`, ensure you comply with that model’s license/terms.
