import io
import json
import urllib.parse
import urllib.request
import speech_recognition as sr
from flask import Flask, jsonify, render_template_string, request, send_file
from gtts import gTTS

app = Flask(__name__)

STT_LOCALES = {
    "fa": "fa-IR",
    "en": "en-US",
    "de": "de-DE",
    "es": "es-ES",
}


def cloud_translate(text, src, tgt):
    if not text or src == tgt:
        return text
    # 1. Primary: Google Translate endpoint
    try:
        p = urllib.parse.urlencode(
            {"client": "gtx", "sl": src, "tl": tgt, "dt": "t", "q": text}
        )
        r = urllib.request.Request(
            "https://googleapis.com?" + p,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(r, timeout=6) as resp:
            d = json.loads(resp.read().decode("utf-8"))
            out = "".join(s[0] for s in d[0] if s and s[0])
            if out:
                return out
    except Exception:
        pass

    # 2. Fallback: Lingva API
    for base in ["https://lingva.ml", "https://thedaviddelta.com"]:
        try:
            u = f"{base}/api/v1/{src}/{tgt}/{urllib.parse.quote(text)}"
            r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(r, timeout=6) as resp:
                d = json.loads(resp.read().decode("utf-8"))
                if d.get("translation"):
                    return d["translation"]
        except Exception:
            pass
    return text


HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Kamali Translator">
<title>Kamali 4-Language Voice Translator</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #0b1120; color: #f8fafc; margin: 0; padding: 16px; }
  .header { text-align: center; margin-bottom: 12px; }
  .header h1 { font-size: 19px; color: #38bdf8; margin: 2px 0; }
  .header p { font-size: 12px; color: #94a3b8; margin: 0; }
  .row { display: flex; gap: 8px; align-items: center; margin-bottom: 12px; }
  select { flex: 1; padding: 11px; border-radius: 12px; border: 1px solid #334155; background: #1e293b; color: #fff; font-size: 15px; font-weight: bold; }
  .swap-btn { background: #334155; color: #38bdf8; border: none; border-radius: 12px; padding: 11px 13px; font-size: 17px; font-weight: bold; cursor: pointer; }
  .duo-mics { display: flex; gap: 10px; margin-bottom: 14px; }
  .duo-btn { flex: 1; padding: 16px 10px; border: none; border-radius: 16px; font-size: 15px; font-weight: bold; color: #fff; cursor: pointer; line-height: 1.35; box-shadow: 0 4px 12px rgba(0,0,0,0.35); }
  .btn-a { background: linear-gradient(135deg, #0284c7, #2563eb); }
  .btn-b { background: linear-gradient(135deg, #059669, #16a34a); }
  .duo-btn.recording { background: #dc2626 !important; animation: pulse 1s infinite; }
  .card { background: #111827; border: 1px solid #1e293b; border-radius: 16px; padding: 13px; margin-bottom: 12px; }
  .label { font-size: 11px; color: #38bdf8; font-weight: bold; margin-bottom: 5px; text-transform: uppercase; }
  textarea { width: 100%; height: 74px; background: transparent; border: none; color: #fff; font-size: 18px; resize: none; outline: none; }
  .controls { display: flex; gap: 8px; margin-top: 6px; }
  button.small { flex: 1; padding: 11px; border: none; border-radius: 12px; font-size: 14px; font-weight: bold; color: #fff; cursor: pointer; }
  .trans-btn { background: #334155; }
  .clr-btn { background: #475569; }
  .speak-btn { background: #7c3aed; margin-top: 6px; width: 100%; }
  .status { text-align: center; font-size: 13px; color: #38bdf8; font-weight: bold; margin-top: 6px; }
  @keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.6; } 100% { opacity: 1; } }
</style>
</head>
<body>
  <div class="header">
    <h1>KAMALI TWO-WAY VOICE TRANSLATOR</h1>
    <p>Farsi • English • German • Spanish</p>
  </div>

  <div class="row">
    <select id="langA" onchange="updateButtons()">
      <option value="fa" selected>Farsi (فارسی)</option>
      <option value="en">English</option>
      <option value="de">German (Deutsch)</option>
      <option value="es">Spanish (Español)</option>
    </select>
    <button class="swap-btn" onclick="swapLangs()">⇄</button>
    <select id="langB" onchange="updateButtons()">
      <option value="fa">Farsi (فارسی)</option>
      <option value="en">English</option>
      <option value="de">German (Deutsch)</option>
      <option value="es" selected>Spanish (Español)</option>
    </select>
  </div>

  <div class="duo-mics">
    <button id="micA" class="duo-btn btn-a" onclick="toggleMic('A')">🎤 Speak Farsi<br>→ Spanish</button>
    <button id="micB" class="duo-btn btn-b" onclick="toggleMic('B')">🎤 Speak Spanish<br>→ Farsi</button>
  </div>

  <div class="card">
    <div class="label" id="inLabel">Spoken / Input Text</div>
    <textarea id="inputText" placeholder="Tap either button above to speak, or type here..."></textarea>
    <div class="controls">
      <button class="small trans-btn" onclick="translateTyped()">Translate Typed (A → B)</button>
      <button class="small clr-btn" onclick="clearAll()">Clear</button>
    </div>
  </div>

  <div class="card">
    <div class="label" id="outLabel">Translation</div>
    <textarea id="outputText" readonly placeholder="Translation appears & speaks here..."></textarea>
    <button class="small speak-btn" onclick="speakOutput()">🔊 Speak Again</button>
  </div>

  <audio id="ttsPlayer" playsinline></audio>
  <div class="status" id="statusMsg">Ready — Tap a language button above to speak</div>

<script>
const NAMES = { fa: "Farsi", en: "English", de: "German", es: "Spanish" };
let audioCtx = null, mediaStream = null, processor = null, wavBuffers = [], sampleRate = 16000;
let activeSide = null, lastTargetLang = "es";

function updateButtons() {
  const a = document.getElementById("langA").value;
  const b = document.getElementById("langB").value;
  document.getElementById("micA").innerHTML = "🎤 Speak " + NAMES[a] + "<br>→ " + NAMES[b];
  document.getElementById("micB").innerHTML = "🎤 Speak " + NAMES[b] + "<br>→ " + NAMES[a];
  clearAll();
}

function clearAll() {
  document.getElementById("inputText").value = "";
  document.getElementById("outputText").value = "";
  const p = document.getElementById("ttsPlayer");
  p.pause();
  p.removeAttribute("src");
  document.getElementById("statusMsg").innerText = "Ready";
}

function swapLangs() {
  const a = document.getElementById("langA");
  const b = document.getElementById("langB");
  const tmp = a.value; a.value = b.value; b.value = tmp;
  updateButtons();
}

function encodeWAV(samples, rate) {
  const buf = new ArrayBuffer(44 + samples.length * 2);
  const v = new DataView(buf);
  const wStr = (o, str) => { for (let i = 0; i < str.length; i++) v.setUint8(o + i, str.charCodeAt(i)); };
  wStr(0, "RIFF"); v.setUint32(4, 36 + samples.length * 2, true); wStr(8, "WAVE");
  wStr(12, "fmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, rate, true); v.setUint32(28, rate * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true);
  wStr(36, "data"); v.setUint32(40, samples.length * 2, true);
  let off = 44;
  for (let i = 0; i < samples.length; i++, off += 2) {
    let s = Math.max(-1, Math.min(1, samples[i]));
    v.setInt16(off, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
  }
  return new Blob([v], { type: "audio/wav" });
}

function mergeBuffers(buffers) {
  let len = 0;
  for (let b of buffers) len += b.length;
  const out = new Float32Array(len);
  let offset = 0;
  for (let b of buffers) { out.set(b, offset); offset += b.length; }
  return out;
}

async function toggleMic(side) {
  const a = document.getElementById("langA").value;
  const b = document.getElementById("langB").value;
  const src = (side === "A") ? a : b;
  const tgt = (side === "A") ? b : a;
  const btn = document.getElementById(side === "A" ? "micA" : "micB");

  if (activeSide) {
    const prevSide = activeSide;
    const prevBtn = document.getElementById(prevSide === "A" ? "micA" : "micB");
    prevBtn.classList.remove("recording");
    activeSide = null;

    if (processor) { processor.disconnect(); processor = null; }
    if (mediaStream) { mediaStream.getTracks().forEach(t => t.stop()); mediaStream = null; }

    const samples = mergeBuffers(wavBuffers);
    wavBuffers = [];
    if (audioCtx) { await audioCtx.close(); audioCtx = null; }

    if (prevSide === side) {
      await sendAudio(samples, sampleRate, src, tgt);
      return;
    }
  }

  try {
    document.getElementById("statusMsg").innerText = "Listening (" + NAMES[src] + ")... Tap button again to stop";
    mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    sampleRate = audioCtx.sampleRate;
    const source = audioCtx.createMediaStreamSource(mediaStream);
    processor = audioCtx.createScriptProcessor(4096, 1, 1);
    wavBuffers = [];

    processor.onaudioprocess = (e) => {
      wavBuffers.push(new Float32Array(e.inputBuffer.getChannelData(0)));
    };

    source.connect(processor);
    processor.connect(audioCtx.destination);
    activeSide = side;
    btn.classList.add("recording");
  } catch (err) {
    document.getElementById("statusMsg").innerText = "Mic error: " + err.message;
  }
}

async function sendAudio(samples, rate, src, tgt) {
  document.getElementById("statusMsg").innerText = "Recognizing & translating...";
  const wavBlob = encodeWAV(samples, rate);
  const fd = new FormData();
  fd.append("audio", wavBlob, "speech.wav");
  fd.append("src", src);
  fd.append("tgt", tgt);

  try {
    const res = await fetch("/stt_translate", { method: "POST", body: fd });
    const data = await res.json();
    if (data.error) {
      document.getElementById("statusMsg").innerText = data.error;
      return;
    }
    document.getElementById("inputText").value = data.text;
    document.getElementById("outputText").value = data.translation;
    lastTargetLang = tgt;
    document.getElementById("statusMsg").innerText = NAMES[src] + " → " + NAMES[tgt];
    await speakOutput();
  } catch (err) {
    document.getElementById("statusMsg").innerText = "Network error: " + err.message;
  }
}

async function translateTyped() {
  const text = document.getElementById("inputText").value.trim();
  if (!text) return;
  const src = document.getElementById("langA").value;
  const tgt = document.getElementById("langB").value;
  document.getElementById("statusMsg").innerText = "Translating...";

  try {
    const res = await fetch("/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, src, tgt })
    });
    const data = await res.json();
    document.getElementById("outputText").value = data.translation;
    lastTargetLang = tgt;
    document.getElementById("statusMsg").innerText = NAMES[src] + " → " + NAMES[tgt];
    await speakOutput();
  } catch (err) {
    document.getElementById("statusMsg").innerText = "Translate error: " + err.message;
  }
}

async function speakOutput() {
  const text = document.getElementById("outputText").value.trim();
  if (!text) return;
  const player = document.getElementById("ttsPlayer");
  player.src = "/tts?lang=" + encodeURIComponent(lastTargetLang) + "&text=" + encodeURIComponent(text);
  try {
    await player.play();
  } catch (err) {
    document.getElementById("statusMsg").innerText = "Tap 'Speak Again' to play audio";
  }
}
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/translate", methods=["POST"])
def translate_route():
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    src = data.get("src", "fa")
    tgt = data.get("tgt", "es")
    translated = cloud_translate(text, src, tgt)
    return jsonify({"translation": translated})


@app.route("/stt_translate", methods=["POST"])
def stt_translate():
    if "audio" not in request.files:
        return jsonify({"error": "No audio received"}), 400
    src = request.form.get("src", "fa")
    tgt = request.form.get("tgt", "es")
    audio_bytes = request.files["audio"].read()

    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio_data = recognizer.record(source)
        spoken_text = recognizer.recognize_google(audio_data, language=STT_LOCALES.get(src, "en-US"))
    except sr.UnknownValueError:
        return jsonify({"error": "Could not understand speech — try again"})
    except Exception as e:
        return jsonify({"error": f"STT error: {e}"})

    translated = cloud_translate(spoken_text, src, tgt)
    return jsonify({"text": spoken_text, "translation": translated})


@app.route("/tts")
def tts_route():
    text = request.args.get("text", "").strip()
    lang = request.args.get("lang", "en")
    if not text:
        return "", 400
    mp3_fp = io.BytesIO()
    tts = gTTS(text=text, lang=lang)
    tts.write_to_fp(mp3_fp)
    mp3_fp.seek(0)
    return send_file(mp3_fp, mimetype="audio/mpeg")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
