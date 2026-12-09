"""GPT weekly quota as recorded by the latest codex session (no request is made)."""
import glob, json, os, time
for f in sorted(glob.glob(os.path.expanduser("~/.codex/sessions/*/*/*/rollout-*.jsonl")), key=os.path.getmtime)[::-1][:20]:
    L = [l for l in open(f, encoding="utf-8", errors="replace") if '"rate_limits"' in l]
    if L:
        s = L[-1]; i = s.index('"used_percent"'); print(time.ctime(os.path.getmtime(f)), s[i:i + 90]); break
