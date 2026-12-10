"""Download the published corpus and verify each complete WAV with FFmpeg."""
import hashlib
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

BASE = "https://hahnjunhee.github.io/tts-benchmark-lab/"
ENGINES = ("supertonic", "melo", "qwen06", "qwen17", "chatterbox")

def download(path):
    with urlopen(BASE + path, timeout=40) as response:
        return response.read()

def verify_engine(folder, engine, scripts_hash):
    prefix = f"{folder}/{engine}/"
    manifest = json.loads(download(prefix+"manifest.json"))
    assert manifest["scripts_sha256"] == scripts_hash
    assert [item["id"] for item in manifest["files"]] == ["01","02","03","04","05","06"]
    def verify(item):
        data = download(prefix+item["id"]+".wav")
        assert len(data) == item["bytes"]
        assert hashlib.sha256(data).hexdigest() == item["sha256"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"sample.wav"
            path.write_bytes(data)
            subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"],check=True)
            metadata = subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(path)])
            stream = json.loads(metadata)["streams"][0]
            assert int(stream["sample_rate"]) == item["rate"]
            assert abs(float(stream["duration"])-item["duration"]) < 0.001
        return len(data)
    with ThreadPoolExecutor(max_workers=3) as pool:
        sizes = list(pool.map(verify,manifest["files"]))
    print(f"{folder}/{engine}: {len(sizes)} WAV, {sum(sizes):,} bytes",flush=True)

if __name__ == "__main__":
    scripts_hash = hashlib.sha256(download("scripts.json")).hexdigest()
    for folder in ("audio","listening"):
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda engine:verify_engine(folder,engine,scripts_hash),ENGINES))
