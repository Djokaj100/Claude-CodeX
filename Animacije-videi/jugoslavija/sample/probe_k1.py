# Tri nova snimka početka (k1) sa različitim modelima, za izbor najprirodnijeg srpskog izgovora
import json, ssl, base64, urllib.request, subprocess
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); VOICE = "pNInz6obpgDQGcFmaJgB"
T = "Kragujevac. Grad automobila. Spustimo se bliže."
V = [("a", "eleven_v3", T, {"stability": 0.5, "similarity_boost": 0.8}),
     ("b", "eleven_multilingual_v2", T, {"stability": 0.45, "similarity_boost": 0.85, "style": 0.3, "use_speaker_boost": True}),
     ("c", "eleven_v4", T, {"stability": 0.5, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": True})]
for n, m, t, vs in V:
    body = {"text": t, "model_id": m, "voice_settings": vs}
    if m != "eleven_multilingual_v2": body["language_code"] = "sr"
    rq = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128", data=json.dumps(body).encode(),
                                headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    try: r = json.loads(urllib.request.urlopen(rq, context=CA, timeout=180).read())
    except Exception as e: print(n, m, "GREŠKA", getattr(e, "read", lambda: b"")()[:200]); continue
    open(f"probe_k1/{n}.mp3", "wb").write(base64.b64decode(r["audio_base64"])); json.dump(r.get("normalized_alignment") or r["alignment"], open(f"probe_k1/{n}.al.json", "w"))
    print(n, m, "ok")
