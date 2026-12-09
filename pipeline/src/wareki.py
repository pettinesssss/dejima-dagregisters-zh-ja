"""Gregorian date -> Japanese lunar date table, config/wareki.tsv (HuTime conversion service, ap.hutime.org). Never asks the model.
usage: python wareki.py 1654-10-31 1655-10-23   (only dates not yet in the table are fetched)"""
import datetime as dt, re, sys, time, urllib.request
from common import ROOT
T = ROOT / "config/wareki.tsv"


def load():
    return dict(l.split("\t")[:2] for l in T.read_text(encoding="utf-8").splitlines()[1:]) if T.exists() else {}


def fetch(d):
    u = "http://ap.hutime.org/cal/?method=conv&ical=101.1&itype=date&ival=%s&ocal=1001.1" % d
    for k in range(4):
        try:
            with urllib.request.urlopen(u, timeout=30) as r:
                return r.read().decode("utf-8").strip()
        except OSError:
            time.sleep(3 * (k + 1))
    raise SystemExit("HuTime unreachable at %s" % d)


if __name__ == "__main__":
    for d, want in (("1646-10-28", "正保3年9月20日"), ("1655-02-07", "承応4年1月1日")):  # 訳文編 vol.10 p.1; diary 1655-02-07 "jappanse songuats" (new year)
        print("check", d, fetch(d), "expected", want)
    a, b = map(dt.date.fromisoformat, sys.argv[1:3])
    tab = load()
    for k in range((b - a).days + 1):
        d = str(a + dt.timedelta(k))
        if d not in tab:
            tab[d] = fetch(d)
            time.sleep(0.25)
    T.write_text("西曆\t和曆\n" + "".join("%s\t%s\n" % x for x in sorted(tab.items())), encoding="utf-8")
    v = [tab[str(a + dt.timedelta(k))] for k in range((b - a).days + 1)]
    bad = [(x, y) for x, y in zip(v, v[1:]) if not (int(re.search(r"(\d+)日", y)[1]) in (int(re.search(r"(\d+)日", x)[1]) + 1, 1))]
    print(len(tab), "dates; breaks in day order:", bad, "| months:", list(dict.fromkeys(re.sub(r"\d+日", "", x) for x in v)))
