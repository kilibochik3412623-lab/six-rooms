"""Generate fixed narrator clips at build time, without paid services or player data."""
import json, pathlib, wave, urllib.request, shutil, tempfile
try:
    from piper_tts import PiperVoice
except ImportError:
    from piper import PiperVoice
base = pathlib.Path(__file__).resolve().parent
source = "https://huggingface.co/rhasspy/piper-voices/resolve/main/ru/ru_RU/dmitri/medium/"
out = base / "narrator"
out.mkdir(exist_ok=True)
manifest = {}
with tempfile.TemporaryDirectory() as tmp:
    model = pathlib.Path(tmp) / "ru_RU-dmitri-medium.onnx"
    for filename in [model.name, model.name + ".json"]:
        request = urllib.request.Request(source + filename, headers={"User-Agent": "six-rooms-narrator/0.5"})
        with urllib.request.urlopen(request, timeout=60) as response, open(pathlib.Path(tmp) / filename, "wb") as f:
            shutil.copyfileobj(response, f)
    voice = PiperVoice.load(str(model))
    texts = json.loads((base / "narration.json").read_text(encoding="utf-8"))["clips"]
    for key, text in texts.items():
        target = out / (key + ".wav")
        with wave.open(str(target), "wb") as file:
            voice.synthesize_wav(text, file)
        with wave.open(str(target), "rb") as file:
            duration = file.getnframes() / file.getframerate()
        if duration <= 0:
            raise RuntimeError("Empty narration clip: " + key)
        manifest[key] = round(duration * 1000)
        print("Narrator:", key, manifest[key], "ms", flush=True)
(out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
print("Neural narration ready", len(manifest), "clips", flush=True)
