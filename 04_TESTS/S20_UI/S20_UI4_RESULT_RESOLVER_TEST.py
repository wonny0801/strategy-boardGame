"""Independent synthetic tie and malformed-input tests for DEC-057."""
import copy
from S20_RESULT_RESOLVER import resolve_normal
N=("N01","N02","N03","N04")
def make(vp=(22,54,47,28),init=(10,8,6,4),order=(1,2,3,4)):
    s=dict(round=6,ended="NORMAL",players={n:dict(VP=vp[i],initial_vp=init[i],action_order=order[i]) for i,n in enumerate(N)})
    e=[dict(step=272,round=6,action="FINAL_6R",legality=True,post_state=copy.deepcopy(s))]
    return s,e
def check(s,e,expected):
    before=copy.deepcopy((s,e))
    for _ in range(3):
        result=resolve_normal(s,e,"NORMAL")
        assert result["status"]=="CONFIRMED",result
        assert [x["nation"] for x in result["ranking"]]==expected
        assert result["winner"]==expected[0]
    assert before==(s,e)
def main():
    s,e=make();check(s,e,["N02","N03","N04","N01"])
    s,e=make((20,20,10,0),(12,4,0,0));check(s,e,["N02","N01","N03","N04"])
    s,e=make((20,20,10,0),(4,4,0,0),(2,4,1,3));check(s,e,["N02","N01","N03","N04"])
    s,e=make((10,10,10,10),(5,5,5,5),(3,1,4,2));check(s,e,["N03","N01","N04","N02"])
    s,e=make((0,-2,-2,-8),(0,0,1,0));check(s,e,["N01","N02","N03","N04"])
    s,e=make();s["players"]=dict(reversed(list(s["players"].items())))
    e[0]["post_state"]["players"]=dict(reversed(list(e[0]["post_state"]["players"].items())))
    check(s,e,["N02","N03","N04","N01"])
    s,e=make()
    for ss,ee,typ in [(s,[],"NORMAL"),(s,e,"BLOCKED"),({**s,"round":5},e,"NORMAL"),
                       ({**s,"players":{n:p for n,p in s["players"].items() if n!="N04"}},e,"NORMAL")]:
        assert resolve_normal(ss,ee,typ)["winner"] is None
    for key,val in (("VP",True),("VP",None),("initial_vp","4"),("action_order",1.5),("action_order",None)):
        s,e=make();s["players"]["N01"][key]=val;e[0]["post_state"]=copy.deepcopy(s)
        assert resolve_normal(s,e,"NORMAL")["status"]=="UNRESOLVED"
    s,e=make();s["players"]["N01"]["action_order"]=2;e[0]["post_state"]=copy.deepcopy(s)
    assert resolve_normal(s,e,"NORMAL")["winner"] is None
    s,e=make();e[0]["post_state"]["players"]["N01"]["VP"]+=1
    assert resolve_normal(s,e,"NORMAL")["winner"] is None
    s,e=make();e[0]["legality"]=False
    assert resolve_normal(s,e,"NORMAL")["winner"] is None
    print("PASS DEC-057 independent synthetic rank/invalid/read-only tests")
if __name__=="__main__":main()
