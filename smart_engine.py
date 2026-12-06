import json, ssl, urllib.parse, urllib.request
import argostranslate.translate

def smart_translate(text: str, src: str, tgt: str) -> str:
    text = (text or "").strip()
    if not text or src == tgt:
        return text
    try:
        params = urllib.parse.urlencode({"client": "gtx", "sl": src, "tl": tgt, "dt": "t", "q": text})
        url = "https://translate.googleapis.com/translate_a/single?" + params
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        ctx = ssl._create_unverified_context()
        with urllib.request.urlopen(req, timeout=6, context=ctx) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            translated = "".join(part[0] for part in data[0] if part[0])
            if translated:
                return translated
    except Exception:
        pass
    try:
        if src != "en" and tgt != "en":
            mid = argostranslate.translate.translate(text, src, "en")
            return argostranslate.translate.translate(mid, "en", tgt)
        return argostranslate.translate.translate(text, src, tgt)
    except Exception as e:
        return f"[Translation error: {e}]"
