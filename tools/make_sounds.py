"""Rustproof sesleri: gerçek kayıtlardan kesilir, yumuşatılır ve eşitlenir. Sentez yok.
Kaynaklar CC0: Kenney Impact Sounds ve Interface Sounds (kenney.nl), "100 CC0 metal and wood SFX" (opengameart.org).
Çalıştır: python tools/make_sounds.py   (ffmpeg gerekir)
Üç takım: gym (demir ve kauçuk), soft (ahşap ve yumuşak), click (kısa tıklar)."""
import base64, json, pathlib, subprocess, wave
import numpy as np
ROOT = pathlib.Path(__file__).parent.parent; SRC = ROOT / "tools/sounds_src"; SR = 44100

def load(name):
    f = next(SRC.glob(name + ".*"))
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).astype(float)
    p = np.abs(x).max(); k = max(0, int(np.argmax(np.abs(x) > p * .04)) - 40)
    return x[k:] / p

def cut(x, ms, low=None, pitch=1.0):
    """ms: toplam uzunluk, low: üstünü yumuşatan süzgeç (Hz), pitch: hız. 110 Hz altı atılır: telefon hoparlörü zaten çalamaz."""
    if pitch != 1: x = np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x)
    x = np.pad(x, (0, max(0, int(SR * ms / 1000) - len(x))))[: int(SR * ms / 1000)]
    f = np.fft.rfftfreq(len(x) * 2, 1 / SR); S = np.fft.rfft(x, len(x) * 2)
    S *= 1 / np.sqrt(1 + (110 / np.maximum(f, 1)) ** 4)
    if low: S *= 1 / np.sqrt(1 + (f / low) ** 4)
    x = np.fft.irfft(S)[: len(x)]
    n = int(len(x) * .45); x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    x[:44] *= np.linspace(0, 1, 44)
    return x

def mix(*parts):
    """(ses, kazanç, gecikme ms)"""
    n = max(len(x) + int(SR * d / 1000) for x, _, d in parts); y = np.zeros(n)
    for x, g, d in parts: k = int(SR * d / 1000); y[k:k + len(x)] += g * x / (np.abs(x).max() + 1e-9)
    return y

def level(x, db):
    """Tepe değil, duyulan yükseklik: en güçlü 40 ms'nin ortalaması hedefe çekilir."""
    w = int(SR * .04); e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same").max()); x = x * 10 ** (db / 20) / e
    p = np.abs(x).max(); return x if p < .89 else np.tanh(x / p * 1.2) / np.tanh(1.2) * .89

def packs():
    L = load; P = "impact_plate_"; M = "impact_metal_"; S = "impact_soft_"; Wd = "impact_wood_"
    gym = {f"tick{i+1}": (cut(L(f"{P}medium_00{i}"), 210, 5200), -20) for i in range(4)}
    gym |= {
        "undo": (cut(L(P + "light_001"), 140, 3000), -25), "step": (cut(L("click_003"), 19), -32),
        "record": (mix((cut(L(P + "medium_002"), 260, 6000), 1, 0), (cut(L(P + "heavy_001"), 380, 6000), 1, 130)), -17),
        "rest_done": (mix((cut(L(P + "light_000"), 200, 5000), .8, 0), (cut(L(P + "light_002"), 240, 5000), 1, 170)), -19),
        "supplement": (cut(L(S + "medium_001"), 160, 4000), -22), "weight": (cut(L(P + "light_003"), 200, 4000), -22),
        "missed": (cut(L(S + "heavy_002"), 260, 1500), -21),
        "cleaned": (mix((cut(L(P + "medium_000"), 240, 5000), .7, 0), (cut(L(P + "heavy_000"), 420, 6500), 1, 180)), -17),
        "finish": (mix((cut(L(P + "heavy_002"), 480, 5500), 1, 0), (cut(L(S + "heavy_000"), 300, 900), .9, 4), (cut(L(M + "medium_001"), 160, 4500), .35, 230)), -15)}
    soft = {f"tick{i+1}": (cut(L(f"{Wd}light_00{i}"), 150, 3200), -21) for i in range(4)}
    soft |= {
        "undo": (cut(L(S + "medium_000"), 130, 1800), -25), "step": (cut(L("click_005"), 19), -32),
        "record": (mix((cut(L(Wd + "medium_000"), 200, 3500), .9, 0), (cut(L(Wd + "medium_002"), 260, 4200), 1, 120)), -18),
        "rest_done": (mix((cut(L(Wd + "light_001"), 160, 3500), .9, 0), (cut(L(Wd + "light_003"), 200, 3500), 1, 160)), -20),
        "supplement": (cut(L("drop_003"), 160, 3500), -23), "weight": (cut(L(Wd + "medium_001"), 200, 2500), -22),
        "missed": (cut(L(S + "heavy_001"), 240, 900), -22),
        "cleaned": (mix((cut(L(Wd + "light_000"), 160, 3500), .7, 0), (cut(L(Wd + "medium_003"), 280, 4000), 1, 150)), -18),
        "finish": (mix((cut(L(Wd + "heavy_001"), 340, 3000), 1, 0), (cut(L(S + "heavy_003"), 320, 800), 1, 0)), -16)}
    click = {f"tick{i+1}": (cut(L("select_002"), 62, 6000, 1 + i * .05), -22) for i in range(4)}
    click |= {
        "undo": (cut(L("back_002"), 90, 3000), -26), "step": (cut(L("click_003"), 19), -33),
        "record": (cut(L("confirmation_001"), 295, 4000), -22), "rest_done": (cut(L("maximize_008"), 245, 4000), -21),
        "supplement": (cut(L("select_002"), 62, 4000, .9), -23), "weight": (cut(L("drop_003"), 150, 3000), -23),
        "missed": (cut(L("minimize_008"), 245, 2500), -23), "cleaned": (cut(L("confirmation_004"), 480, 4500), -21),
        "finish": (cut(L("confirmation_004"), 500, 4500, .85), -20)}
    return {"gym": gym, "soft": soft, "click": click}

if __name__ == "__main__":
    raw = ROOT / "app/src/main/res/raw"; js = {}
    for old in raw.glob("*.wav"): old.unlink()
    for p, cues in packs().items():
        js[p] = {}
        for name, (x, db) in cues.items():
            d = (level(x, db) * 32767).astype("<i2").tobytes(); f = raw / f"{p}_{name}.wav"
            with wave.open(str(f), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d)
            js[p][name] = base64.b64encode(f.read_bytes()).decode()
    (ROOT / "web").mkdir(exist_ok=True)
    (ROOT / "web/sounds.js").write_text("window.SOUNDS=" + json.dumps(js) + ";\n")
    print(sum(1 for _ in raw.glob("*.wav")), "ses,", (ROOT / "web/sounds.js").stat().st_size // 1024, "KB web")
