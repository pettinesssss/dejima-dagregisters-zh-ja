import json,sys,urllib.request,urllib.parse,re,time
sys.stdout.reconfigure(encoding="utf-8")
for a in sys.argv[1:]:
    t,pat=a.split("=")
    time.sleep(3)
    p=dict(action="query",prop="extracts",explaintext="1",redirects="1",titles=t,format="json",formatversion="2")
    try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://ja.wikipedia.org/w/api.php?"+urllib.parse.urlencode(p),headers={"User-Agent":"Mozilla/5.0 (research script)"}),timeout=60))["query"]["pages"][0]
    except Exception as e: print(t,e); continue
    x=d.get("extract","") or ""; print("==",t,len(x),"|",x[:80].replace("\n"," "))
    for m in list(re.finditer(pat,x))[:2]: print("   …"+x[max(0,m.start()-45):m.end()+40].replace("\n"," "))
