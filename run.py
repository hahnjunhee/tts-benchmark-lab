"""Generate and decode six Korean WAV files on a CPU using pinned weights."""
import argparse
import hashlib
import json
import os
import random
import re
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from huggingface_hub import snapshot_download

MODELS = {
    "supertonic": ("supertone-oss-archive/supertonic-3", "aafc6e32416a594460b32413efc49d7fe4ce6d46"),
    "melo": ("myshell-ai/MeloTTS-Korean", "0207e5adfc90129a51b6b03d89be6d84360ed323"),
    "qwen06": ("Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice", "85e237c12c027371202489a0ec509ded67b5e4b5"),
    "qwen17": ("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", "0c0e3051f131929182e2c023b9537f8b1c68adfe"),
    "chatterbox": ("ResembleAI/chatterbox", "5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18"),
}

def generator(engine):
    repo, revision = MODELS[engine]
    patterns = {"melo": ["config.json", "checkpoint.pth"], "chatterbox": ["ve.pt","t3_mtl23ls_v2.safetensors","s3gen.pt","grapheme_mtl_merged_expanded_v1.json","conds.pt","Cangjie5_TC.json"]}
    assets = Path(snapshot_download(repo, revision=revision, allow_patterns=patterns.get(engine)))
    if engine == "supertonic":
        from supertonic import TTS
        model = TTS(model="supertonic-3", model_dir=assets, auto_download=False)
        style = model.get_voice_style(voice_name="F1")
        def generate(text, path):
            samples, _ = model.synthesize(text, lang="ko", voice_style=style)
            model.save_audio(samples, str(path))
    else:
        import torch
        torch.manual_seed(47)
        torch.set_num_threads(4)
        if engine == "melo":
            from melo.api import TTS
            model = TTS(language="KR", device="cpu", config_path=str(assets/"config.json"), ckpt_path=str(assets/"checkpoint.pth"))
            def generate(text, path):
                model.tts_to_file(text, model.hps.data.spk2id["KR"], str(path), speed=1.0)
        elif engine == "chatterbox":
            from chatterbox.mtl_tts import ChatterboxMultilingualTTS
            model = ChatterboxMultilingualTTS.from_local(assets, device="cpu")
            def generate(text, path):
                wav = model.generate(text, language_id="ko")
                sf.write(path, wav.detach().cpu().numpy().squeeze(), model.sr)
        else:
            from qwen_tts import Qwen3TTSModel
            model = Qwen3TTSModel.from_pretrained(str(assets), device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
            def generate(text, path):
                options = {"instruct": "따뜻하고 편안하게 어린이에게 동화를 읽어 주세요."} if engine == "qwen17" else {}
                parts = [text]
                if len(text) > 100:
                    parts = re.split(r"(?<=[.!?])\s+", text)
                audio = []
                for part in parts:
                    print(f"Qwen sentence {len(audio) // 2 + 1} of {len(parts)}", flush=True)
                    wav, rate = model.generate_custom_voice(text=part, language="Korean", speaker="Sohee", **options)
                    if audio:
                        audio.append(np.zeros(round(rate * 0.16), dtype=np.float32))
                    audio.append(wav[0])
                sf.write(path, np.concatenate(audio), rate)
    return generate

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("engine", choices=MODELS)
    engine = parser.parse_args().engine
    random.seed(47)
    np.random.seed(47)
    out = Path("audio") / engine
    out.mkdir(parents=True, exist_ok=True)
    scripts = json.loads(Path("scripts.json").read_text())
    assert len(scripts) == 6 and len(scripts[-1]["text"]) >= 200
    synthesize = generator(engine)
    results = []
    for item in scripts:
        path = out / (item["id"] + ".wav")
        start = time.monotonic()
        synthesize(item["text"], path)
        samples, rate = sf.read(path)
        assert rate >= 8000 and len(samples) > rate / 2 and np.isfinite(samples).all() and np.std(samples) > 0.0001
        results.append(dict(id=item["id"], bytes=path.stat().st_size, duration=len(samples)/rate, rate=rate, sha256=hashlib.sha256(path.read_bytes()).hexdigest(), elapsed=time.monotonic()-start))
        print(results[-1], flush=True)
    manifest = dict(model=MODELS[engine][0],revision=MODELS[engine][1],run=os.environ.get("GITHUB_RUN_ID"),scripts_sha256=hashlib.sha256(Path("scripts.json").read_bytes()).hexdigest(),files=results)
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2))
if __name__ == "__main__":
    main()
