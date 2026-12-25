"""Local ComfyUI image generation adapter using only Python's standard library."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any



def _validate_local_server(base_url: str) -> None:
    host = urllib.parse.urlparse(base_url).hostname
    if host not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("ComfyUI must run locally; remote image services are not allowed by the 0 TL project rule")


def build_workflow(
    prompt: str,
    negative_prompt: str,
    checkpoint: str,
    width: int,
    height: int,
    seed: int,
    steps: int = 24,
    cfg: float = 6.5,
) -> dict[str, Any]:
    if width % 8 or height % 8:
        raise ValueError("image width and height must be divisible by 8")
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": checkpoint}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": negative_prompt, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
        "5": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": "dpmpp_2m",
            "scheduler": "karras", "denoise": 1.0, "model": ["1", 0],
            "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0],
        }},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"filename_prefix": "silent_frequency", "images": ["6", 0]}},
    }


def _request_json(url: str, payload: dict[str, Any] | None = None, timeout: int = 30) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"} if data is not None else {},
        method="POST" if data is not None else "GET",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def generate_scene_image(
    prompt: str,
    negative_prompt: str,
    checkpoint: str,
    output_path: str | Path,
    base_url: str = "http://127.0.0.1:8188",
    width: int = 1280,
    height: int = 720,
    seed: int = 17,
    steps: int = 24,
    cfg: float = 6.5,
    timeout: int = 900,
) -> Path:
    _validate_local_server(base_url)
    workflow = build_workflow(prompt, negative_prompt, checkpoint, width, height, seed, steps, cfg)
    queued = _request_json(base_url.rstrip("/") + "/prompt", {"prompt": workflow}, timeout=30)
    prompt_id = queued.get("prompt_id")
    if not prompt_id:
        raise RuntimeError(f"ComfyUI did not return a prompt_id: {queued}")

    deadline = time.monotonic() + timeout
    history: dict[str, Any] | None = None
    while time.monotonic() < deadline:
        result = _request_json(base_url.rstrip("/") + "/history/" + str(prompt_id), timeout=30)
        history = result.get(str(prompt_id))
        if history and history.get("outputs"):
            break
        if history and history.get("status", {}).get("status_str") == "error":
            raise RuntimeError(f"ComfyUI generation failed: {history['status']}")
        time.sleep(2)
    if not history or not history.get("outputs"):
        raise TimeoutError(f"ComfyUI image generation timed out for prompt {prompt_id}")

    image_info = None
    for node in history["outputs"].values():
        images = node.get("images", [])
        if images:
            image_info = images[0]
            break
    if image_info is None:
        raise RuntimeError(f"ComfyUI completed without an image output: {history['outputs']}")

    query = urllib.parse.urlencode({
        "filename": image_info["filename"],
        "subfolder": image_info.get("subfolder", ""),
        "type": image_info.get("type", "output"),
    })
    image_url = base_url.rstrip("/") + "/view?" + query
    with urllib.request.urlopen(image_url, timeout=60) as response:
        image_bytes = response.read()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(image_bytes)
    return output


def generate_from_asset_plan(
    plan_path: str | Path,
    output_dir: str | Path,
    checkpoint: str,
    video_format: str = "landscape",
    base_url: str = "http://127.0.0.1:8188",
    width: int | None = None,
    height: int | None = None,
    steps: int = 24,
    cfg: float = 6.5,
    timeout: int = 900,
) -> list[Path]:
    plan_file = Path(plan_path).resolve()
    data: dict[str, Any] = json.loads(plan_file.read_text(encoding="utf-8"))
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("asset plan must contain a non-empty scenes array")
    if video_format not in {"landscape", "vertical"}:
        raise ValueError("format must be landscape or vertical")
    if width is None or height is None:
        width, height = (1280, 720) if video_format == "landscape" else (720, 1280)
    rules = data.get("global_visual_rules", {})
    style = str(rules.get("style", "")).strip()
    continuity = str(rules.get("continuity", "")).strip()
    negative = str(rules.get("negative_prompt", "")).strip()
    output_root = Path(output_dir)
    outputs: list[Path] = []
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise ValueError(f"scene {index} must be an object")
        visual = str(scene.get("visual_prompt", "")).strip()
        if not visual:
            raise ValueError(f"scene {index} is missing visual_prompt")
        prompt = ", ".join(part for part in (visual, style, continuity) if part)
        scene_id = int(scene.get("scene_id", index))
        destination = output_root / f"scene_{scene_id:02d}.png"
        outputs.append(generate_scene_image(
            prompt, negative, checkpoint, destination, base_url,
            width, height, seed=1700 + scene_id, steps=steps, cfg=cfg, timeout=timeout,
        ))
    return outputs
