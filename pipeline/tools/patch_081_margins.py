"""Volume 81, after ingest.py 081 and before load_db.py 081: margin notes the HTR joined to the text line beside them are
taken apart again (read from the manuscript, scans 17 23 29 34 36). Each note is listed line by line; a part that stands at
the start of a text line is cut off there."""
import json
P="C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv081.json"
E=json.load(open(P,encoding="utf-8"))
NOTES={
"inv081_s0017_01":["seude remboursseerden","aen de Timmerlieden","ten dien fine viff„","hondert tailen"],
"inv081_s0023_02":["heden verstaende","'t coper tot","aenmaekerij van","copere Caskens, stille","staet, schynende","nu genongsaem tot","een yders geriefdaer","van aengemaekt te","zijn, dat dan apparent„","te beth sal doen toe.","vloeijen"],
"inv081_s0029_02":["#. onderstonden biy opgen:","Sinosied:e of de pedro","de porcque verleden","Jaer door d' E: Comp:e","aende maj: verschoncken,","naerder selver daeucht","en kracht bekent was,","daer ons geen rechte","openingh van conde doen,","vermeende noch niet ter","preuve was gestelt, bedancken","dat ons bedunckens doceert niet","veel geestimeert wort"],
"inv081_s0034_01":["de copere als Coper","verguld- en versilverde","Jacquans en beckens","die voor Conquijn","benodigt sijn, en vermeen","te laten vervaerdigen","gelycq den huijswaert","daer toe van ons inde","op reys naer Jedo al","ordre gegeven had,","connen nu niet","vsorght werden."],
"inv081_s0034_04":["Edoch, de afparsinge","vande hondertduijsent","tailen fijn silver,","in zyde, dervende","Tolcken alsse bij —","den anderen syn, niet","staende houden; uijt","reden, als op den 8e.","deser g'insereert,","veel min dat daer","op eenige pretensie","Compagnies wegen","den Gouverneur soude","derven voorslaen; soo","dat afgewacht moet","werden, wat d'komende","schepen desraekende","medebrengen, naer","welckers ordre ons","alsdan moeten richten,","te meer, alsoo dit","maer onder de Chinesen","matrosen gemonpelt","wert, ende door de","Chinese Tolcken den","Gouverneur niet","aengedient en zij."],
}
for e in E:
    N=NOTES.get(e["entry_id"])
    if not N: continue
    have={l["t"]:l for l in e["lines"] if l["m"]}; new=[]
    for t in N:
        if t in have: new.append(have.pop(t)); continue
        l=next(l for l in e["lines"] if not l["m"] and l["t"].startswith(t))
        l["t"]=l["t"][len(t):].strip(); new.append({"t":t,"m":True,"s":l["s"]}); assert l["t"]
    assert not have,have
    e["lines"]=[l for l in e["lines"] if not l["m"]]+new
json.dump(E,open(P,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
