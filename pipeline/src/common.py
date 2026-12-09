"""Shared: paths, SQLite, model calls (Gemini, OpenAI). Every raw model reply is kept in `runs`; `entries` holds the adopted result."""
import json, os, re, sqlite3, subprocess, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT.parent / "荷蘭商館長日記 AI 批量翻譯工程架構（正體中文版）.md"
# Claude 2026-12-06: when the OpenAI credit is used up (insufficient_quota) the flag below is written; every later run waits here
# until it is removed (after the model is switched), so the queue does not run through the volumes with failing calls. NTH_NOWAIT=1 skips the wait.
QFLAG = ROOT / "data" / "look" / "QUOTA_OUT"
while QFLAG.exists() and not os.environ.get("NTH_NOWAIT"): time.sleep(120)
# the producer's decision of 2026-12-03: no new requests to Gemini; from volume 132 on GPT Terra. Volumes 68-130 were done with gemini-3.8-flash.
# Claude 2026-12-06: the OpenAI credit is nearly gone (the producer: 4.11 USD left); with data/look/USE_GEMINI present (set by data/look/switch_gemini.sh
# after b227, or when the credit runs out) runs go to the Gemini API again, as decided for that case (memory translation-model-decision).
MODEL = "gemini-3.8-flash" if (ROOT / "data" / "look" / "USE_GEMINI").exists() else "gpt-6.1-terra"
# the producer, 2026-12-06: use the Gemini API credit (258 HKD) up, then go on with Hydrogen through agy (the Gemini subscription, no charge per call).
# data/look/USE_AGY (set by data/look/switch_agy.sh when the spend reaches its line) or NTH_AGY=1 sends every model call to agy.  Claude 2026-12-06
AGY = (ROOT / "data" / "look" / "USE_AGY").exists() or bool(os.environ.get("NTH_AGY"))
AGY_MODEL = os.environ.get("NTH_AGY_MODEL", "gemini-4-hydrogen-high")
if AGY: MODEL = "agy-" + AGY_MODEL
GPT = MODEL.startswith("gpt")
# USD per 1M tokens at the standard price: input, cached input, output+thinking; the Batch API costs half (looked up 2026-12-01 and 2026-12-03)
PRICES = {"gemini-3.8-flash": (0.75, 0.075, 3.75), "gpt-6.1-terra": (1.0, 0.05, 5.0)}
PRICES.update({"agy-" + m: (0, 0, 0) for m in ("gemini-4-hydrogen-high", "gemini-4-hydrogen-medium", "gemini-4-neon-high", "gemini-pro-orchestrator")})  # subscription
PRICE = PRICES[MODEL]


def usd(model, i, k, o, batch):
    """cost of input, cached input, output tokens; Gemini gives no extra discount for cached tokens in a batch"""
    p = PRICES.get(model, (0, 0, 0)); i, k, o = i or 0, k or 0, o or 0
    return ((i - k) * p[0] + k * p[1] * (2 if batch and model.startswith("gemini") else 1) + o * p[2]) / (2e6 if batch else 1e6)


LOCK = threading.Lock()

DDL = """
CREATE TABLE IF NOT EXISTS entries (
  entry_id TEXT PRIMARY KEY, seq INTEGER, inv_nr TEXT NOT NULL, type TEXT NOT NULL, scan_start INTEGER, scan_end INTEGER, image_url TEXT,
  normalized_date TEXT, date_confidence TEXT, model_date TEXT, need_jp INTEGER NOT NULL, raw_htr TEXT NOT NULL, margin_lines TEXT,
  corrections TEXT, unmatched TEXT, illegible TEXT, corrected_dutch TEXT, htr_quality_score INTEGER, persons TEXT,
  zh_hant_translation TEXT, jp_translation TEXT, new_entities TEXT, status TEXT DEFAULT 'pending', qa_flags TEXT DEFAULT '[]',
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS copies (entry_id TEXT, copy_inv_nr TEXT, copy_scan TEXT, copy_htr TEXT);
CREATE TABLE IF NOT EXISTS runs (
  run_id INTEGER PRIMARY KEY, batch_id TEXT, pack_id TEXT, stage TEXT NOT NULL, model TEXT NOT NULL, prompt_version TEXT NOT NULL,
  entry_ids TEXT, raw_response TEXT, result TEXT, input_tokens INTEGER, cached_tokens INTEGER, output_tokens INTEGER, seconds REAL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
"""


def db():
    c = sqlite3.connect(ROOT / "db/pipeline.sqlite", check_same_thread=False, timeout=60)
    c.row_factory = sqlite3.Row
    c.executescript(DDL)
    return c


def env_key(name):
    return os.environ.get(name) or subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", "[Environment]::GetEnvironmentVariable('%s','User')" % name],
        capture_output=True, text=True).stdout.strip()


_key = None


def strict(x):
    if isinstance(x, dict):
        return {k: strict(v) for k, v in x.items()} | ({"additionalProperties": False} if x.get("type") == "object" else {})
    return [strict(v) for v in x] if isinstance(x, list) else x


def body(system, user, schema, max_out=60000):
    if GPT:
        return {"model": MODEL, "instructions": system, "input": user, "reasoning": {"effort": "medium"}, "max_output_tokens": max_out, "store": False,
                "text": {"format": {"type": "json_schema", "name": "entries", "strict": True, "schema": strict(schema)}}}
    return {"systemInstruction": {"parts": [{"text": system}]}, "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": schema, "maxOutputTokens": max_out}}


def batch_body(system, user, schema, max_out=32000):
    """the Batch API refused our real stage 1 requests built with body() (INVALID_ARGUMENT, 2026-12-02): schema goes into the prompt instead"""
    if GPT:
        return body(system, user, schema)
    b = body(system + "\n## 輸出的 JSON Schema\n" + json.dumps(schema, ensure_ascii=False) + "\n", user, schema, max_out)
    del b["generationConfig"]["responseJsonSchema"]
    return b


def api(path, data=None, retry=True):
    """GET/POST on generativelanguage.googleapis.com/v1beta. 429/5xx and network errors are retried with a growing wait."""
    global _key
    _key = _key or env_key("GEMINI_API_KEY")
    for k in range(6):
        try:
            req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/" + path, data and json.dumps(data).encode(),
                                         {"Content-Type": "application/json", "x-goog-api-key": _key})
            with urllib.request.urlopen(req, timeout=900) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:500]
            if e.code not in (429, 500, 502, 503, 504) or k == 5 or not retry:
                raise RuntimeError("HTTP %d %s" % (e.code, msg))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if k == 5 or not retry:
                raise
        time.sleep(15 * 2 ** k)


def openai(path, data=None, kind="application/json", raw=False, retry=True):
    """GET/POST on api.openai.com/v1; only network errors and 429/5xx of calls that cost nothing twice are retried"""
    global _key
    _key = _key or env_key("OPENAI_CREDIT_API_KEY")
    for k in range(6):
        try:
            req = urllib.request.Request("https://api.openai.com/v1/" + path, json.dumps(data).encode() if isinstance(data, dict) else data,
                                         {"Authorization": "Bearer " + _key} | ({"Content-Type": kind} if data is not None else {}))
            with urllib.request.urlopen(req, timeout=1800) as r:
                return r.read() if raw else json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:500]
            if e.code not in (429, 500, 502, 503, 504) or k == 5 or not retry:
                raise RuntimeError("HTTP %d %s" % (e.code, msg))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if k == 5 or not retry:
                raise
        time.sleep(15 * 2 ** k)


def openai_batch(job, make):
    """run_batch for OpenAI: upload a file of requests, create the batch, wait, fetch the answers"""
    if job.exists():
        J = json.loads(job.read_text(encoding="utf-8"))
        print("picking up", J["name"], flush=True)
    else:
        name, reqs, meta = make()
        if not reqs:
            return meta, {}, None, 0
        spent = openai_spent()
        if spent > 100:  # sanity only: no card there, the credit (87 USD) may be used up (producer, 2026-12-04)
            sys.exit("Error: OpenAI stop line reached, %.2f USD" % spent)
        F = "\n".join(json.dumps({"custom_id": k, "method": "POST", "url": "/v1/responses", "body": b}, ensure_ascii=False) for k, b in reqs.items()).encode()
        bd = "----b%d" % time.time()
        part = lambda h, v: ("--%s\r\nContent-Disposition: form-data; %s\r\n\r\n" % (bd, h)).encode() + v + b"\r\n"
        f = openai("files", part('name="purpose"', b"batch") + part('name="file"; filename="requests.jsonl"', F) + ("--%s--\r\n" % bd).encode(), "multipart/form-data; boundary=" + bd, retry=False)
        # not retried on error: creating a batch twice means paying twice
        r = openai("batches", {"input_file_id": f["id"], "endpoint": "/v1/responses", "completion_window": "24h"}, retry=False)
        J = {"name": r["id"], "meta": meta, "t0": time.time()}
        job.write_text(json.dumps(J, ensure_ascii=False), encoding="utf-8")
        print("submitted", J["name"], len(reqs), "requests", flush=True)
    last = ""
    while True:
        r = openai("batches/" + J["name"])
        if r["status"] != last:
            print(time.strftime("%H:%M:%S"), r["status"], r.get("request_counts"), flush=True)
            last = r["status"]
        if last in ("completed", "failed", "expired", "cancelled"):
            break
        time.sleep(30)
    if last == "failed":  # refused as a whole (wrong request, too many tokens waiting): nothing was run, nothing paid
        job.rename(job.with_suffix(".failed-" + J["name"]))
        sys.exit("Error: batch failed %s" % json.dumps(r.get("errors"))[:600])
    out = {}
    for k in ("output_file_id", "error_file_id"):
        if r.get(k):
            t = openai("files/%s/content" % r[k], raw=True)
            (ROOT / "data/03_batches" / ("%s_%s.jsonl" % (J["name"], k[:6].strip("_")))).write_bytes(t)
            for l in t.decode("utf-8").split("\n"):
                if l.strip():
                    x = json.loads(l); a = x.get("response") or {}
                    if a.get("status_code") == 200:
                        out[x["custom_id"]] = a["body"]
                    else:
                        print(x["custom_id"], "ERROR", str(x.get("error") or a.get("body"))[:200], flush=True)
    return J["meta"], out, J["name"], time.time() - J["t0"]


def openai_flex(job, make):
    """Same price as the Batch API, but answered at once (service_tier flex). Every answer is written to a file as it comes, so an interrupted
    run goes on where it was. 429 and 5xx cost nothing and are sent again after a wait; a request that timed out or was cut off may have been paid:
    it is NOT sent again here, its pack stays pending for the next run of the stage."""
    if job.exists():
        J = json.loads(job.read_text(encoding="utf-8")); print("picking up", J["name"], flush=True)
    else:
        name, reqs, meta = make()
        if not reqs:
            return meta, {}, None, 0
        J = {"name": "flex-%s-%d" % (name, time.time()), "meta": meta, "t0": time.time()}
        (job.parent / (J["name"] + ".req")).write_text(json.dumps(reqs, ensure_ascii=False), encoding="utf-8")
        job.write_text(json.dumps(J, ensure_ascii=False), encoding="utf-8")
    reqs = json.loads((job.parent / (J["name"] + ".req")).read_text(encoding="utf-8"))
    F = job.parent / (J["name"] + ".jsonl"); out, sent, stop = {}, set(), []
    for l in F.read_text(encoding="utf-8").split("\n") if F.exists() else []:
        if l:
            k, r = json.loads(l); sent.add(k)
            if r: out[k] = r
    todo = [k for k in reqs if k not in sent]
    print(J["name"], len(reqs), "requests,", len(todo), "to send", flush=True)
    if openai_spent() > 100:  # sanity only: no card there, the credit (87 USD) may be used up
        sys.exit("Error: OpenAI stop line reached, %.2f USD" % openai_spent())

    def note(k, r):
        with LOCK, open(F, "a", encoding="utf-8") as f:
            f.write(json.dumps([k, r], ensure_ascii=False) + "\n")

    def ask(k):
        note_sent = False
        for n in range(40):
            if stop: return
            try:
                if not note_sent: note(k, None); note_sent = True
                r = openai("responses", reqs[k] | {"service_tier": "flex"}, retry=False)
                note(k, r); out[k] = r
                if r.get("service_tier") != "flex": stop.append("answered in tier %s, not flex" % r.get("service_tier"))
                return
            except RuntimeError as e:
                m = str(e)
                if "insufficient_quota" in m or not re.match(r"HTTP (429|500|502|503)", m):
                    print(k, "ERROR", m[:300], flush=True)
                    if "insufficient_quota" in m: QFLAG.write_text(time.strftime("%Y-%m-%d %H:%M ") + m[:300], encoding="utf-8")
                    if "HTTP 504" not in m: stop.append(m[:200])
                    return
                print(k, "wait", m[:90].replace("\n", " "), flush=True); time.sleep(min(60 * (n + 1), 600))
            except Exception as e:  # time-out or line cut: perhaps paid
                print(k, "NO ANSWER, not sent again:", repr(e)[:150], flush=True); return

    if todo: ask(todo[0])  # alone, so that the others find the common beginning of the prompt in the cache
    with ThreadPoolExecutor(8) as ex: list(ex.map(ask, todo[1:]))
    if stop: sys.exit("Error: %s (answers kept in %s)" % (stop[0], F.name))
    return J["meta"], out, J["name"], time.time() - J["t0"]


def openai_spent():
    c = db()
    return sum(usd(r[0], *r[1:4], r[4]) for r in c.execute("select model, input_tokens, cached_tokens, output_tokens, batch_id from runs where model like 'gpt%'"))


def batch_load(job):
    """Input tokens Google still counts as active (estimate): batch jobs running now or finished in the last 50 minutes. The limit is 3 million
    (tier 1), and the tokens of a finished job are set free only some time after its end; over the limit a new job is refused with 429."""
    n = 0
    for j in job.parent.glob("s?-*"):
        age = time.time() - j.stat().st_mtime
        if j != job and (".done-" in j.name and age < 3000 or j.suffix == ".job" and age < 90000):
            m = json.loads(j.read_text(encoding="utf-8"))["meta"]
            n += m.get("est") or len(m.get("packs", [])) * (52000 if j.name.startswith("s2") else 6500)
    return n


AGY_DIR = ROOT / "data" / "03_batches" / "agy"


def agy_ask(req, tag):
    """one Gemini-style request body answered by agy (-p, the prompt in a file it may read) -> a GenerateContentResponse-like dict, or raises.
    The prompt has the system text, the JSON schema if the body carries one, and the user text; the answer must be the JSON alone."""
    sysp = "".join(x.get("text", "") for x in req.get("systemInstruction", {}).get("parts", []))
    user = "".join(x.get("text", "") for c in req.get("contents", []) for x in c.get("parts", []))
    sch = req.get("generationConfig", {}).get("responseJsonSchema")
    f = AGY_DIR / (tag + ".md"); f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("# 系統指示\n" + sysp + ("\n## 輸出的 JSON Schema\n" + json.dumps(sch, ensure_ascii=False) if sch else "")
                 + "\n\n# 本次輸入\n" + user + "\n\n# 回答格式\n只輸出一個符合上面 Schema 的 JSON 物件，從 { 開始到 } 結束；不要程式碼框，不要任何說明文字，不呼叫任何工具。\n", encoding="utf-8")
    fp = f.as_posix(); allow = json.dumps({"permissions": {"allow": ["read_file(%s/**)" % AGY_DIR.as_posix()]}})
    exe = os.environ.get("AGY_EXE", "C:/Users/USER/AppData/Local/agy/bin/agy.exe")
    for n in range(6):
        t0 = time.time()
        r = subprocess.run([exe, "-p", "讀取檔案 %s，嚴格照檔案裡的要求作答：只輸出那個 JSON 物件本身，不呼叫除讀這個檔案以外的任何工具。" % fp, "--model", AGY_MODEL,
                            "--settings", allow, "--print-timeout", "1500s"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
        out, err = r.stdout.strip(), r.stderr.strip()
        if "RESOURCE_EXHAUSTED" in out + err or "quota" in (out + err).lower() and "429" in out + err:
            print(tag, "agy quota, waiting 30 min", flush=True); time.sleep(1800); continue
        d = {"candidates": [{"content": {"parts": [{"text": out}]}, "finishReason": "STOP" if r.returncode == 0 else "EXIT%d" % r.returncode}],
             "usageMetadata": {"promptTokenCount": len(sysp + user) // 2, "candidatesTokenCount": len(out) // 2}, "agy_secs": round(time.time() - t0)}
        if parse(d)[0] is not None:
            return d
        print(tag, "agy no JSON (try %d): %s | %s" % (n + 1, out[-150:].replace("\n", " "), err[-150:].replace("\n", " ")), flush=True); time.sleep(30)
    return d


def agy_batch(job, make):
    """run_batch done by agy, 4 at a time; every answer is written to a file as it comes, so an interrupted run goes on where it was"""
    if job.exists():
        J = json.loads(job.read_text(encoding="utf-8")); print("picking up", J["name"], flush=True)
    else:
        name, reqs, meta = make()
        if not reqs:
            return meta, {}, None, 0
        J = {"name": "agy-%s-%d" % (name, time.time()), "meta": meta, "t0": time.time()}
        AGY_DIR.mkdir(parents=True, exist_ok=True)
        (AGY_DIR / (J["name"] + ".req")).write_text(json.dumps(reqs, ensure_ascii=False), encoding="utf-8")
        job.write_text(json.dumps(J, ensure_ascii=False), encoding="utf-8")
    reqs = json.loads((AGY_DIR / (J["name"] + ".req")).read_text(encoding="utf-8"))
    F = AGY_DIR / (J["name"] + ".jsonl"); out = {}
    for l in F.read_text(encoding="utf-8").split("\n") if F.exists() else []:
        if l:
            k, r = json.loads(l); out[k] = r
    todo = [k for k in reqs if k not in out]
    print(J["name"], len(reqs), "requests,", len(todo), "to ask agy", flush=True)

    def ask(k):
        try:
            r = agy_ask(reqs[k], "%s/%s" % (J["name"], k))
        except Exception as e:
            print(k, "agy ERROR", repr(e)[:200], flush=True); return
        with LOCK, open(F, "a", encoding="utf-8") as f:
            f.write(json.dumps([k, r], ensure_ascii=False) + "\n")
        out[k] = r

    with ThreadPoolExecutor(int(os.environ.get("NTH_AGY_PAR", "4"))) as ex: list(ex.map(ask, todo))
    return J["meta"], out, J["name"], time.time() - J["t0"]


def run_batch(job, make):
    """One Batch API job (half price), submitted and waited for. `job` is a file remembering a submitted job, so an interrupted run
    picks it up instead of paying twice. make() -> (display name, {key: request body}, meta). -> (meta, {key: response}, job name, seconds)"""
    if AGY and not (job.exists() and not json.loads(job.read_text(encoding="utf-8"))["name"].startswith("agy-")):  # a Gemini job already submitted is still fetched
        return agy_batch(job, make)
    if GPT:  # OPENAI_BATCH=1: the Batch API (up to 24 hours), should flex be taken away
        old = job.exists() and json.loads(job.read_text(encoding="utf-8"))["name"].startswith("batch_")
        return (openai_batch if old or os.environ.get("OPENAI_BATCH") else openai_flex)(job, make)
    if job.exists():
        J = json.loads(job.read_text(encoding="utf-8"))
        print("picking up", J["name"], flush=True)
    else:
        name, reqs, meta = make()
        if not reqs:
            return meta, {}, None, 0
        own = meta["est"] = sum(len(json.dumps(b, ensure_ascii=False)) for b in reqs.values()) // 2  # about 0.5 token per character
        # first come, first served: a waiting job leaves a .wait file (touched every minute); later jobs do not overtake it, except very small ones
        q = job.with_suffix(".wait"); t0 = time.time(); q.write_text(str(t0), encoding="utf-8")
        ahead = lambda: any(x != q and time.time() - x.stat().st_mtime < 300 and float(x.read_text(encoding="utf-8") or t0) < t0 for x in job.parent.glob("*.wait"))
        while (w := batch_load(job)) > max(300_000, 2_800_000 - own) or own > 100_000 and ahead():
            time.sleep(60); q.touch()
        q.unlink(missing_ok=True)
        # not retried on error: creating a job twice means paying twice
        r = api("models/%s:batchGenerateContent" % MODEL, {"batch": {"displayName": name, "inputConfig": {"requests": {"requests": [
            {"request": b, "metadata": {"key": k}} for k, b in reqs.items()]}}}}, retry=False)
        J = {"name": r["name"], "meta": meta, "t0": time.time()}
        job.write_text(json.dumps(J, ensure_ascii=False), encoding="utf-8")
        print("submitted", J["name"], len(reqs), "requests", flush=True)
    last = ""
    while True:
        r = api(J["name"])
        st = r.get("metadata", {}).get("state", "")
        if st != last:
            print(time.strftime("%H:%M:%S"), st, flush=True)
            last = st
        if r.get("done") or st.rsplit("_", 1)[-1] in ("SUCCEEDED", "FAILED", "CANCELLED", "EXPIRED"):
            break
        time.sleep(30)
    (ROOT / "data/03_batches" / (J["name"].replace("/", "_") + ".json")).write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
    res = (r.get("response") or {}).get("inlinedResponses") or {}
    res = res.get("inlinedResponses", []) if isinstance(res, dict) else res
    for x in res:
        if "response" not in x:
            print(x["metadata"]["key"], "ERROR", str(x.get("error"))[:200], flush=True)
    return J["meta"], {x["metadata"]["key"]: x["response"] for x in res if "response" in x}, J["name"], time.time() - J["t0"]


def batch_done(job, name):
    job.touch(); job.rename(job.with_suffix(".done-" + name.split("/")[-1]))


def gemini(system, user, schema, max_out=60000, model=MODEL):
    """-> (parsed JSON or None, info), answered at once at the standard price (by GPT where that is the MODEL)"""
    t0 = time.time()
    if AGY:
        return parse(agy_ask(body(system, user, schema, max_out), "direct/%d-%d" % (time.time() * 1000, threading.get_ident())), time.time() - t0)
    if GPT:
        return parse(openai("responses", body(system, user, schema, max_out) | {"service_tier": "flex"}, retry=False), time.time() - t0)
    return parse(api("models/%s:generateContent" % model, body(system, user, schema, max_out)), time.time() - t0)


def parse(d, secs=0):
    """one GenerateContentResponse, or one answer of the OpenAI Responses API -> (parsed JSON or None, info)"""
    if d.get("object") == "response":
        u = d.get("usage") or {}
        text = "".join(c.get("text", "") for o in d.get("output", []) if o.get("type") == "message" for c in o.get("content", []))
        info = {"text": text, "finish": d.get("status") + str(d.get("incomplete_details") or ""), "in": u.get("input_tokens") or 0, "cached": (u.get("input_tokens_details") or {}).get("cached_tokens") or 0,
                "out": u.get("output_tokens") or 0, "secs": round(secs, 1)}
        try:
            return json.loads(text, strict=False), info
        except json.JSONDecodeError:
            return None, info
    u = d.get("usageMetadata", {})
    c = (d.get("candidates") or [{}])[0]
    text = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
    info = {"text": text, "finish": c.get("finishReason") or str(d.get("promptFeedback")), "in": u.get("promptTokenCount") or 0,
            "cached": u.get("cachedContentTokenCount") or 0, "out": (u.get("candidatesTokenCount") or 0) + (u.get("thoughtsTokenCount") or 0),
            "secs": round(secs, 1)}
    text = re.sub(r'("line":\s*\d+)M\b', r"\1", text)  # margin lines are numbered 16M in the request
    text = re.sub(r'(?m)^(\s*"(?:from|to|reason|role|text|as_written)) "(?=\S)', r'\1": "', text)  # "to "'t succes" -> "to": "'t succes"
    text = re.sub(r",(\s*[}\]])", r"\1", text) if re.search(r'[\]}"\d]\s*,\s*[}\]]', text) else text  # trailing commas
    for cut in (text, text[text.find("{"):text.rfind("}") + 1]):
        try:
            return json.loads(cut, strict=False), info  # strict=False: raw line breaks inside strings
        except json.JSONDecodeError:
            pass
    return None, info


CJK = "\u3040-\u30ff\u3400-\u9fff"


def full_number(t):
    """3 萬 1000 -> 31000, 10 万 -> 100000; ranges such as 9 至 10 萬 are left alone (unclear which part carries 萬)"""
    return re.sub(r"(?<![\d.])(?<!\d [至到~〜、—–-] )(?<!\d[至到~〜、—–-])(\d+(?:\.\d+)?) ?[萬万] ?(\d{1,4}(?!\d))?",
                  lambda m: "%d" % round(float(m[1]) * 10000 + int(m[2] or 0)), t)


ZH_IN_JP = None


def no_chinese_names(jp):
    """a Chinese transliteration left in the Japanese text (因代克閣下, 福倫霍弗（フォレンホーフェ）号) -> the Japanese form from the glossary"""
    global ZH_IN_JP
    if ZH_IN_JP is None:
        ZH_IN_JP = {}
        for _, z, j, _ in glossary():
            if re.search("[ァ-ヴ]{3}", j) and "（" not in j and re.fullmatch("[一-鿿]{2,7}", z) and z not in j:
                ZH_IN_JP[z] = j
                if z.endswith("號") and j.endswith("号") and len(z) > 3:
                    ZH_IN_JP[z[:-1]] = j[:-1]
    for z in sorted(ZH_IN_JP, key=len, reverse=True):
        if z in jp:
            jp = re.sub(z + r"(?:（[ァ-ヴー・]+）)?", ZH_IN_JP[z], jp)
    return jp


def tidy(zh, jp):
    """layout only: spaces around digits (zh one space, jp none), and explanations in brackets that belong to the glossary, not to the text"""
    for a in ("（原文作皇帝）", "（內裏）", "（大員）", "（阿姆斯特丹磅）", "（鰩魚皮）", "（山歸來）", "（匁）", "（待核）"):
        zh = zh.replace(a, "")
    for a in ("（原文は皇帝）", "（内裏）", "（タイオワン）", "（待核）", "（カピタン）"):
        jp = jp.replace(a, "")
    zh, jp = zh.replace("屡", "屢"), jp.replace("原件字跡不清", "判読不能")
    zh, jp = full_number(zh), no_chinese_names(full_number(jp))
    k = zh.find("東京（越南北部）")
    if k >= 0:  # keep the explanation at the first mention only
        zh = zh[:k + 8] + zh[k + 8:].replace("東京（越南北部）", "東京")
    zh = re.sub(r"(?<=[%s])(?=\d)|(?<=\d)(?=[%s])" % (CJK, CJK), " ", zh)
    zh = re.sub(r"(?<=\d) (匹|斤|張|擔|包|籮|桶|箱|罐|件|枚|隻|捆|束|支|個|塊|袋|顆|尊|領|床) (?=[%s])" % CJK, r" \1", zh)
    zh = re.sub(r"(?m)^ +| +$", "", re.sub(r"(?<=\S) {2,}(?=\S)", " ", zh))
    jp = re.sub(r"(?<=[%s]) +(?=\d)|(?<=\d) +(?=[%s])" % (CJK, CJK), "", jp)
    return zh, jp


def glossary():
    """rows (variants, zh, jp, note, generic) read from the appendix of the project document (the only place names are kept)."""
    doc = DOC.read_text(encoding="utf-8")
    rows = []
    for line in doc[doc.index("## 附錄"):doc.index("## 修訂記錄")].splitlines():
        if line.startswith("| `"):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) >= 4:
                rows.append((c[0], c[1].replace("（待核）", ""), c[2].replace("（待核）", ""), c[3]))
    vol = next((int(x) for x in sys.argv[1:] if re.fullmatch(r"\d{3}", x)), 0)
    for z, v in json.loads((ROOT / "config/old_terms.json").read_text(encoding="utf-8")).items():
        if z != "_" and vol > v[0]:
            go = " / ".join(x for r in rows if r[1] == z for x in r[0].split(" / ") if re.search(v[2], x.strip("` "), re.I))
            rows = [(r[0] + (" / " + go if go and r[1] == v[1] else ""), *r[1:]) for r in rows if r[1] != z]
    return rows


def glossary_text():
    return "荷蘭語拼寫\t正體中文\t日文\t備註\n" + "\n".join(
        "\t".join([re.sub(r"[`※]", "", a).strip(), z, j, n]) for a, z, j, n in glossary()) + "\n"
