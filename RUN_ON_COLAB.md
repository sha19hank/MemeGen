# Run `batch_human_v1` on Google Colab (GPU)

This project no longer uses any external inference endpoints or HF tokens for generation.
Generation runs locally on a CUDA GPU via `diffusers`.

## 1) Start a GPU runtime
- Colab: **Runtime → Change runtime type → Hardware accelerator → GPU**

## 2) Get the code into Colab
Option A (recommended): upload the project folder as a zip and unzip.

Option B: clone from your git remote (if you have one).

## 3) Install dependencies
In a Colab cell:

```bash
pip -q install --upgrade pip
pip -q install diffusers transformers accelerate safetensors
# Install a CUDA-enabled torch build (Colab usually already has this)
python -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available())"
```

## 4) Choose a local diffusers model
The generator reads `DIFFUSERS_MODEL_ID`.

- You can set it to a **local path** (recommended for fully tokenless use), e.g. a folder or `.safetensors` file you uploaded.
- Or set it to a public diffusers model id.

Example:

```bash
export DIFFUSERS_MODEL_ID="runwayml/stable-diffusion-v1-5"
```

Note: some remotely hosted models are license-gated and may require accepting terms. This repo contains **no token/API-key based generation path**; if you pick a gated model, use a different public model or provide a local model path.

## 5) Run the batch
From the project root:

```bash
python generate_batch_human_v1.py
```

Outputs:
- `batch_human_v1/*.png`
- `batch_human_v1/batch_human_v1_generation_log.jsonl`

## Expected behavior without GPU
If CUDA is not available, the script fails fast with a clear error (by design):
- `torch.cuda.is_available() is False`
