"""Match listening levels using constant gain without altering the source WAVs."""
import hashlib
import json
import math
import subprocess
from pathlib import Path

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def measure(path):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
           "loudnorm=I=-23:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]
    log = subprocess.run(cmd, capture_output=True, text=True, check=True).stderr
    data, _ = json.JSONDecoder().raw_decode(log[log.rindex("{"):])
    return float(data["input_i"]), float(data["input_tp"])

def main():
    for source in sorted(Path("audio").glob("*/manifest.json")):
        dest = Path("listening") / source.parent.name
        dest.mkdir(exist_ok=True, parents=True)
        manifest = json.loads(source.read_text())
        for item in manifest["files"]:
            raw = source.parent / (item["id"] + ".wav")
            assert digest(raw) == item["sha256"]
            loudness, peak = measure(raw)
            gain = min(-23 - loudness, -1.5 - peak)
            assert math.isfinite(gain)
            out = dest / raw.name
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw),
                            "-af", f"volume={gain:.3f}dB", "-c:a", "pcm_s16le", str(out)], check=True)
            actual, true_peak = measure(out)
            assert true_peak < -1.3 and abs(actual - loudness - gain) < 0.25
            item.update(raw_sha256=item["sha256"], sha256=digest(out), bytes=out.stat().st_size,
                        input_lufs=loudness, output_lufs=actual, peak_dbtp=true_peak, gain_db=round(gain,3))
        (dest/"manifest.json").write_text(json.dumps(manifest,indent=2))

if __name__ == "__main__":
    main()
