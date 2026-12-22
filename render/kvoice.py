import soundfile as sf, sys, os
from kokoro_onnx import Kokoro
K = None
def say(text, path, voice="am_michael", speed=1.05):
    global K
    if K is None: d = os.environ.get("KOKORO_DIR", "/home/claude/kokoro"); K = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin")
    a, sr = K.create(text, voice=voice, speed=speed, lang="en-us")
    sf.write(path, a, sr); return a, sr
if __name__ == "__main__":
    for v in sys.argv[1:]:
        say("Everyone says AI can run your whole page. So I let it. Every video on this account.", f"/home/claude/flex/ep_agent/v_{v}.wav", v)
        print(v)
