"""Verificación con modelos locales, abiertos y gratuitos (CLIP, AST y CLAP). Corre en CPU y no llama a ningún servicio."""
from __future__ import annotations

import subprocess
from pathlib import Path

CLIP, AST, CLAP = "openai/clip-vit-base-patch32", "MIT/ast-finetuned-audioset-10-10-0.4593", "laion/clap-htsat-unfused"


class Eyes:
    def __init__(self):
        import torch
        from transformers import CLIPModel, CLIPProcessor
        self.torch, self.model, self.proc = torch, CLIPModel.from_pretrained(CLIP).eval(), CLIPProcessor.from_pretrained(CLIP)

    def score(self, paths: list[Path], positive: list[str], negative: list[str]) -> list[dict]:
        """Probabilidad de que el fotograma sea lo que pide la escena, frente a los confundibles declarados."""
        from PIL import Image
        labels, out = positive + negative, []
        for i in range(0, len(paths), 16):
            images = [Image.open(p).convert("RGB") for p in paths[i:i + 16]]
            batch = self.proc(text=[f"a photo of {t}" for t in labels], images=images, return_tensors="pt", padding=True)
            with self.torch.no_grad():
                probs = self.model(**batch).logits_per_image.softmax(-1).tolist()
            for p in probs:
                best = max(range(len(labels)), key=lambda k: p[k])
                out.append({"positive": round(sum(p[:len(positive)]), 3), "label": labels[best]})
        return out


class Ears:
    def __init__(self):
        import torch
        from transformers import ASTFeatureExtractor, ASTForAudioClassification, ClapModel, ClapProcessor
        self.torch = torch
        self.ast, self.ast_proc = ASTForAudioClassification.from_pretrained(AST).eval(), ASTFeatureExtractor.from_pretrained(AST)
        self.clap, self.clap_proc = ClapModel.from_pretrained(CLAP).eval(), ClapProcessor.from_pretrained(CLAP)

    @staticmethod
    def samples(path: Path, start: float, length: float, rate: int):
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-protocol_whitelist", "file,pipe", "-ss", f"{start:.3f}", "-i", str(path), "-t", f"{length:.3f}", "-map", "0:a:0",
                              "-ac", "1", "-ar", str(rate), "-f", "f32le", "pipe:1"], capture_output=True, timeout=180).stdout
        return np.frombuffer(raw, dtype="float32").copy()

    def score(self, path: Path, start: float, length: float, positive, negative, expected) -> dict | None:
        x16, x48 = self.samples(path, start, length, 16000), self.samples(path, start, length, 48000)
        if len(x16) < 8000:
            return None
        with self.torch.no_grad():
            probs = self.ast(**self.ast_proc(x16, sampling_rate=16000, return_tensors="pt")).logits.sigmoid()[0]
            batch = self.clap_proc(text=[f"the sound of {t}" for t in positive + negative], audios=[x48], sampling_rate=48000, return_tensors="pt", padding=True)
            clap = self.clap(**batch).logits_per_audio.softmax(-1)[0].tolist()
        names = self.ast.config.id2label
        top = [(names[int(i)], round(float(probs[i]), 3)) for i in probs.topk(6).indices]
        by_name = {names[i]: float(probs[i]) for i in range(len(probs))}
        return {"start": round(start, 2), "tags": top, "expected": round(max((by_name.get(t, 0.0) for t in expected), default=0.0), 3),
                "clap": round(sum(clap[:len(positive)]), 3), "speech": round(by_name.get("Speech", 0), 3), "music": round(by_name.get("Music", 0), 3)}
