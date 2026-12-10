import io
import speech_recognition as sr
from flask import Flask, jsonify, render_template_string, request, send_file
from gtts import gTTS
from smart_engine import smart_translate

app = Flask(__name__)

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
    <h1>KAMALI TWO-WAY VOICE TRANSLATOR v2.0 v2.0 v2.0 v2.0</h1>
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
  document.getElementById("ttsPlayer").pause();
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

async function toggleMic(side) {
  const a = document.getElementById("langA").value;
  const b = document.getElementById("langB").value;
  const src = (side === "A") ? a : b;
  const tgt = (side === "A") ? b : a;
  const btn = document.getElementById(side === "A" ? "micA" : "micB");

  if (!activeSide) {
    clearAll();
    document.getElementById("ttsPlayer").play().catch(() => {});
    try {
      mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
      audioCtx = new (window.AudioContext || window.webkitAudioContext)(); await audioCtx.resume();
      sampleRate = audioCtx.sampleRate;
      const srcNode = audioCtx.createMediaStreamSource(mediaStream);
      processor = audioCtx.createScriptProcessor(4096, 1, 1);
      wavBuffers = [];
      processor.onaudioprocess = (e) => {
        if (activeSide) wavBuffers.push(new Float32Array(e.inputBuffer.getChannelData(0)));
      };
      srcNode.connect(processor);
      processor.connect(audioCtx.destination);
      activeSide = side;
      btn.classList.add("recording");
      btn.innerHTML = "⏹ Tap to Stop<br>(" + NAMES[src] + ")";
      document.getElementById("statusMsg").innerText = "Listening in " + NAMES[src] + "... Tap button again when done.";
    } catch (err) {
      document.getElementById("statusMsg").innerText = "Allow Microphone access in Safari/Chrome.";
    }
  } else {
    const finishedSide = activeSide;
    const fSrc = (finishedSide === "A") ? a : b;
    const fTgt = (finishedSide === "A") ? b : a;
    activeSide = null;
    document.getElementById("micA").classList.remove("recording");
    document.getElementById("micB").classList.remove("recording");
    updateButtons();

    if (processor) processor.disconnect();
    if (mediaStream) mediaStream.getTracks().forEach(t => t.stop());
    if (audioCtx) audioCtx.close();

    let totalLen = wavBuffers.reduce((acc, buf) => acc + buf.length, 0);
    let merged = new Float32Array(totalLen), offset = 0;
    for (let buf of wavBuffers) { merged.set(buf, offset); offset += buf.length; }
    const wavBlob = encodeWAV(merged, sampleRate);

    document.getElementById("inLabel").innerText = "You Spoke (" + NAMES[fSrc] + ")";
    document.getElementById("outLabel").innerText = "Translation (" + NAMES[fTgt] + ")";
    document.getElementById("statusMsg").innerText = "Translating " + NAMES[fSrc] + " → " + NAMES[fTgt] + "...";

    const fd = new FormData();
    fd.append("audio", wavBlob, "voice.wav");
    fd.append("src", fSrc);
    fd.append("tgt", fTgt);

    const res = await fetch("/voice_translate", { method: "POST", body: fd });
    const data = await res.json();
    document.getElementById("inputText").value = data.transcript || "";
    document.getElementById("outputText").value = data.translated || "";
    lastTargetLang = fTgt;

    if (data.translated) {
      document.getElementById("statusMsg").innerText = "Speaking " + NAMES[fTgt] + "...";
      speakOutput();
    } else {
      document.getElementById("statusMsg").innerText = data.error || "Could not hear clearly — try again.";
    }
  }
}

async function translateTyped() {
  const text = document.getElementById("inputText").value.trim();
  if (!text) return;
  const src = document.getElementById("langA").value;
  const tgt = document.getElementById("langB").value;
  document.getElementById("statusMsg").innerText = "Translating...";
  const res = await fetch("/translate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, src, tgt })
  });
  const data = await res.json();
  document.getElementById("outputText").value = data.translated || "";
  lastTargetLang = tgt;
  speakOutput();
}

function speakOutput() {
  const text = document.getElementById("outputText").value.trim();
  if (!text) return;
  const player = document.getElementById("ttsPlayer");
  player.src = "/tts?lang=" + encodeURIComponent(lastTargetLang) + "&text=" + encodeURIComponent(text) + "&t=" + Date.now();
  player.play().then(() => {
    document.getElementById("statusMsg").innerText = "Done (" + NAMES[lastTargetLang] + ")";
  }).catch(() => {
    document.getElementById("statusMsg").innerText = "Tap 'Speak Again' to listen";
  });
}
</script>

<script>
function _applyRtlDirs(){
  const a=document.getElementById('langA'), b=document.getElementById('langB');
  const inp=document.querySelector('textarea, #inText'), out=document.getElementById('outText');
  if(a && inp){ const r=(a.value==='fa'); inp.dir=r?'rtl':'ltr'; inp.style.textAlign=r?'right':'left'; }
  if(b && out){ const r=(b.value==='fa'); out.dir=r?'rtl':'ltr'; out.style.textAlign=r?'right':'left'; out.style.fontSize=r?'1.2rem':'1.05rem'; }
}
document.addEventListener('change', _applyRtlDirs);
setInterval(_applyRtlDirs, 400);
</script>
</body>
</html>
"""

SPEECH_MAP = {"fa": "fa-IR", "en": "en-US", "de": "de-DE", "es": "es-ES"}

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/voice_translate", methods=["POST"])
def voice_translate():
    src = request.form.get("src", "fa")
    tgt = request.form.get("tgt", "es")
    audio_file = request.files.get("audio")
    if not audio_file:
        return jsonify({"error": "No audio received"})
    try:
        r = sr.Recognizer()
        with sr.AudioFile(io.BytesIO(audio_file.read())) as source:
            audio_data = r.record(source)
        transcript = r.recognize_google(audio_data, language=SPEECH_MAP[src])
        translated = smart_translate(transcript, src, tgt)
        return jsonify({"transcript": transcript, "translated": translated})
    except sr.UnknownValueError:
        return jsonify({"error": "Could not hear clearly — speak closer to mic."})
    except Exception as e:
        return jsonify({"error": f"Voice notice: {e}"})

@app.route("/translate", methods=["POST"])
def translate():
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    src = data.get("src", "fa")
    tgt = data.get("tgt", "es")
    if not text:
        return jsonify({"translated": ""})
    return jsonify({"translated": smart_translate(text, src, tgt)})

@app.route("/tts")
def tts():
    text = request.args.get("text", "").strip()
    lang = request.args.get("lang", "es")
    if not text:
        return ("", 204)
    buf = io.BytesIO()
    gTTS(text=text, lang=lang).write_to_fp(buf)
    buf.seek(0)
    return send_file(buf, mimetype="audio/mpeg")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=False, ssl_context=("cert.pem", "key.pem"))
