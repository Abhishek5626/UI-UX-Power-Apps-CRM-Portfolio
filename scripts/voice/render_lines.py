"""Re-render Ann's lines that have no clip (voice T: Chatterbox cloning a Kokoro af_bella clip).

Run with the voice venv:  C:/Users/Kuki/tools/voice-venv/Scripts/python.exe scripts/voice/render_lines.py
Reads the missing/stale lists from scripts/voice-lines.mjs, renders each missing line with the calm and fluster
settings, keeps the take closest to the old (stale) clip it replaces in length and pitch spread, matches that clip's
loudness, writes <sha1[:10]>.mp3 (24 kHz mono 48 kbps) and word starts into public/voice/voice.json.
"""
from difflib import SequenceMatcher
import hashlib, json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf, librosa, torch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
VOICE = os.path.join(ROOT, 'public', 'voice')
TMP = tempfile.mkdtemp(prefix='annvoice_')
SR = 24000
SETTINGS = {'calm': (0.8, 0.35), 'fluster': (1.0, 0.3)}
dev = 'cuda' if torch.cuda.is_available() else 'cpu'


def lines():
    out = subprocess.run(['node', '--experimental-strip-types', 'scripts/voice-lines.mjs', '--json'], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def pair(missing, stale):
    """Each missing Ann line with the stale Glint line it replaces (same text once the name is swapped)."""
    return [(m, next((s for s in stale if s.replace('Glint', 'Ann') == m), None)) for m in missing]


def ffmpeg(*a):
    return subprocess.run(['ffmpeg', '-hide_banner', '-y', *a], capture_output=True, text=True)


def lufs(path):
    err = ffmpeg('-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-').stderr
    return float(re.search(r'"input_i" : "(-?[\d.]+)"', err).group(1))


def f0_stats(y):
    f0, _, _ = librosa.pyin(y, fmin=120, fmax=600, sr=SR)
    f0 = f0[~np.isnan(f0)]
    return float(np.median(f0)), float(np.std(np.log(f0)))


def trim(y):
    """Cut silence like the old clips: ~20 ms before the first word, ~120 ms after the last."""
    idx = np.where(np.abs(y) > np.abs(y).max() * 10 ** (-35 / 20))[0]
    return y[max(0, idx[0] - int(0.02 * SR)): idx[-1] + int(0.12 * SR)]


def reference():
    path = os.path.join(TMP, 'bella_ref.wav')
    from kokoro import KPipeline
    pipe = KPipeline(lang_code='a')
    text = ("Hello there, and welcome in. I'm happy to walk you around today. We'll start with a few projects, "
            "then look at how each one was made, one small step at a time.")
    y = np.concatenate([a for _, _, a in pipe(text, voice='af_bella')])
    sf.write(path, y, SR)
    return path


def main():
    todo = lines()
    pairs = pair(todo['missing'], todo['stale'])
    if not pairs:
        return print('nothing missing')
    ref = reference()
    from chatterbox.tts import ChatterboxTTS
    from faster_whisper import WhisperModel
    tts = ChatterboxTTS.from_pretrained(device=dev)
    asr = WhisperModel('small.en', device=dev, compute_type='float16' if dev == 'cuda' else 'int8')
    manifest = json.load(open(os.path.join(VOICE, 'voice.json'), encoding='utf-8'))
    for text, old in pairs:
        old_clip = os.path.join(VOICE, manifest[old]['f'])
        oy, _ = librosa.load(old_clip, sr=SR)
        o_med, o_spread = f0_stats(oy)
        o_len, o_lufs = len(oy) / SR, lufs(old_clip)
        best = None
        for name, (ex, cfg) in SETTINGS.items():
            for seed in (1, 2):
                torch.manual_seed(seed)
                y = trim(tts.generate(text, audio_prompt_path=ref, exaggeration=ex, cfg_weight=cfg).squeeze().cpu().numpy())
                med, spread = f0_stats(y)
                words = [w for s in asr.transcribe(y, word_timestamps=True, language='en')[0] for w in s.words]
                said = ' '.join(w.word.strip() for w in words)
                ok = SequenceMatcher(None, norm(said), norm(text)).ratio() >= 0.85 and len(words) == len(text.split())
                score = abs(len(y) / SR - o_len) / o_len + abs(spread - o_spread) / o_spread + abs(med - o_med) / o_med
                print(f'{text[:30]!r} {name} s{seed}: ok={ok} len={len(y)/SR:.2f}/{o_len:.2f} f0={med:.0f}/{o_med:.0f} score={score:.2f}', flush=True)
                if ok and (best is None or score < best[0]):
                    best = (score, y, [round(w.start, 3) for w in words], name)
        assert best, f'no take matched the text: {text}'
        _, y, starts, name = best
        starts[0] = max(starts[0], 0.0)
        wav = os.path.join(TMP, 'take.wav')
        sf.write(wav, y, SR)
        gain = o_lufs - lufs(wav)
        f = hashlib.sha1(text.encode()).hexdigest()[:10] + '.mp3'
        ffmpeg('-i', wav, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.86:level=false', '-ar', str(SR), '-ac', '1',
               '-b:a', '48k', os.path.join(VOICE, f))
        manifest[text] = {'f': f, 'w': starts}
        print(f'-> {f} ({name}) lufs {lufs(os.path.join(VOICE, f)):.1f} vs old {o_lufs:.1f}', flush=True)
    for old in todo['stale']:
        manifest.pop(old, None)
    json.dump(manifest, open(os.path.join(VOICE, 'voice.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


def norm(s):
    return re.sub(r'[^a-z0-9 ]', '', s.lower().replace('/', ' ').replace('-', ' ')).split()


if __name__ == '__main__':
    assert norm("UI/UX role.") == ['ui', 'ux', 'role']
    main()
