from __future__ import annotations

import os

import requests
from huggingface_hub import InferenceClient
from PIL import Image


def get_hf_token() -> str:
    """Load Hugging Face token from environment variables only.

    Supported names (in priority order):
    - HF_TOKEN
    - HUGGINGFACEHUB_API_TOKEN
    - HUGGINGFACE_TOKEN

    NOTE: This token MUST NOT be stored or logged.
    """

    token = (
        os.environ.get("HF_TOKEN")
        or os.environ.get("HUGGINGFACEHUB_API_TOKEN")
        or os.environ.get("HUGGINGFACE_TOKEN")
    )
    if not token:
        raise RuntimeError("Missing Hugging Face token. Set HF_TOKEN environment variable.")
    return token.strip()


def verify_hf_token(token: str, *, timeout_s: int = 15) -> None:
    """Fail fast if the token is invalid.

    Uses the Hugging Face whoami endpoint.
    """

    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers, timeout=timeout_s)
    if resp.status_code == 401:
        raise RuntimeError("Invalid Hugging Face token (401).")
    if resp.status_code >= 400:
        raise RuntimeError(f"Hugging Face token preflight failed ({resp.status_code}).")


def create_inference_client(token: str) -> InferenceClient:
    """Create a HF InferenceClient using the required call structure."""

    # Use HF's supported inference client. Force HF-native provider (no third-party routing).
    return InferenceClient(provider="hf-inference", api_key=token)


def generate_image(
    *,
    client: InferenceClient,
    model_id: str,
    prompt: str,
    negative_prompt: str,
    seed: int,
    width: int,
    height: int,
    guidance_scale: float,
    num_inference_steps: int,
) -> Image.Image:
    """Generate a single image via Hugging Face Inference.

    This preserves the core HF call structure used previously.
    """

    img = client.text_to_image(
        prompt=prompt,
        model=model_id,
        negative_prompt=negative_prompt,
        width=width,
        height=height,
        guidance_scale=guidance_scale,
        num_inference_steps=num_inference_steps,
        seed=seed,
    )
    if img.mode != "RGB":
        img = img.convert("RGB")
    return img
