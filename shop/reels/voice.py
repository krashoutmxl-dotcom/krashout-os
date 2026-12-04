# Voz IA estilo TikTok (femenina, MX, rápida y brillante)
import re, wave, io, numpy as np
from piper import PiperVoice
_V = None
SR = 44100
def voice():
    global _V
    if _V is None: _V = PiperVoice.load('/home/claude/tts/vits-piper-es_MX-claude-high/es_MX-claude-high.onnx')
    return _V
FIX = [(r'\bPOV:?', 'pi ou vi,'), (r'Heartbreaker', 'jartbréiker'), (r'Born Crazy', 'born créisi'),
       (r'Chucky Diablo', 'choki diablo'), (r'Chucky', 'choki'), (r'FTR Camo', 'efe te erre camo'), (r'B Cross', 'bi cros'),
       (r'Son of God', 'son of gad'), (r'Blackout', 'blákaut'), (r'\bAB\b', 'a be'), (r'DESERT EDITION', 'désert edíshon'),
       (r'NIGHT DROP', 'náit drop'), (r'AFTER DARK', 'áfter dark'), (r'VICE NIGHTS', 'váis náits'), (r'NEON COLLECTION', 'neón colécshon'),
       (r'RESTOCK', 'rístok'), (r'DROP', 'drop'), (r'\bLook (\d)', r'luk \1'), (r'LOOKS', 'luks'), (r'TOP 3', 'top tres'), (r'#3', 'número tres'),
       (r'#2', 'número dos'), (r'#1', 'número uno'), (r'^M$', 'la eme.'), (r'^L$', 'la ele.'), (r'\bM\b', 'eme'), (r'\bL\b', 'ele'),
       (r'^(\d)$', r'\1.'), (r'\buni\b', 'uni'), (r'@krashoutco', 'krash aut co')]
def norm(t):
    t = t.replace('\n', ' ').strip()
    for a, b in FIX: t = re.sub(a, b, t)
    t = t.lower() if t.isupper() else t
    t = t[0].upper() + t[1:] if t else t
    return t
_K = None
def say(text, voice_id='em_alex', speed=1.1):
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro
        _K = Kokoro('/home/claude/tts/kokoro/kokoro-v1.0.onnx', '/home/claude/tts/kokoro/voices-v1.0.bin')
    t = norm(text)
    a, sr = _K.create(t, voice=voice_id, speed=speed, lang='es'); x = np.asarray(a, np.float32)
    nz = np.where(np.abs(x) > 0.01)[0]
    if len(nz): x = x[max(0, nz[0] - 200): nz[-1] + 1500]
    n = int(len(x) * SR / sr); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    x = np.tanh(x / (np.max(np.abs(x)) + 1e-6) * 1.6) / np.tanh(1.6) * 0.9
    return x
def say_piper(text, pitch=1.07):
    v = voice(); buf = io.BytesIO()
    with wave.open(buf, 'wb') as w: v.synthesize_wav(norm(text), w)
    buf.seek(0)
    with wave.open(buf) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    # quitar silencios de orilla
    nz = np.where(np.abs(x) > 0.02)[0]
    if len(nz): x = x[max(0, nz[0] - 200): nz[-1] + 1500]
    # subir tono y velocidad (resample) y pasar a 44.1k
    n = int(len(x) * SR / sr / pitch); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    # brillo + compresión suave
    hp = x - np.convolve(x, np.ones(30) / 30, 'same'); x = x + 0.35 * hp
    x = np.tanh(x * 2.2) / np.tanh(2.2); x = x / (np.max(np.abs(x)) + 1e-6) * 0.9
    return x
