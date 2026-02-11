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

## Install (local, CUDA GPU required)
This project runs generation **locally on a CUDA GPU** using `diffusers`.

1) Create and activate a virtual environment

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

2) Install Python dependencies

```bash
pip install -r requirements.txt
```

3) Install a CUDA-enabled PyTorch build

PyTorch wheels depend on your CUDA version and platform.
Install from the official PyTorch instructions for your system.

4) (Optional) Choose the local model

The generator reads `DIFFUSERS_MODEL_ID`.
Default:
- `runwayml/stable-diffusion-v1-5`

Example:

```bash
# Windows PowerShell
$env:DIFFUSERS_MODEL_ID = "runwayml/stable-diffusion-v1-5"
```

5) Run the controlled 5‑image batch

```bash
python generate_batch_human_v1.py
```

If CUDA is not available, the script fails fast with a clear error.

## Run on Google Colab (GPU)
If you don’t have a local GPU, use Colab GPU.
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

## Notes for public release
- Generated outputs (`batch_human_v1/`, `batch_*/`, `*.png`, `*generation_log.jsonl`) are ignored by default via `.gitignore`.
- The repository contains **no token/API-key based generation path**.

## License / model terms
When selecting a model via `DIFFUSERS_MODEL_ID`, ensure you comply with that model’s license/terms.
