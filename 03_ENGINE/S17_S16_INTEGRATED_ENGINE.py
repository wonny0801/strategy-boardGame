#!/usr/bin/env python3
"""S17 isolated S16 agenda/industry trial adapter. Not an official DEC update."""
import copy
from S14_AI_COMPETITION_ENGINE import S14Game
from S13B_COMPLETE_RULE_ENGINE import NAMES, GENERAL, TECH, THRESHOLDS, Illegal, Blocked

PROFILE = "S17-S16-ONLY-TRIAL-v0.1"
INDUSTRY = ((35,1,1,4),(65,1,1,8),(110,2,1,21),(190,3,1,46),(350,4,1,70))
CARDS = tuple("AG-%02d" % k for k in range(1,7))
PROVISIONAL_POLITICAL_I = {"POL-M-FIX":1,"POL-M-SCALE":1} # P10I: not formally approved

class S17Game(S14Game):
    def __init__(self,*args,**kwargs):
        self.industry_levels={n:0 for n in NAMES}
        self.industry_rounds={n:[] for n in NAMES}
        self.influence={n:0 for n in NAMES}
        self.political_i={n:0 for n in NAMES}
        self.deck=list(CARDS);self.discard_pile=[]
        self.agenda_card=None;self.agenda_result=None;self.agenda_votes={}
        self.agenda_tech_choices={}
        self.agenda_chair=None;self.agenda_snapshot={}
        self.agenda_01=False;self.agenda_05=False;self.next_income_bonus={n:0 for n in NAMES}
        self.industry_index=0;self.industry_closed=set()
        super().__init__(*args,**kwargs)
        self._game_provenance="S17 S16 user-selected design; E25A/E26I trial only; P10I provisional"
    def snap(self):
        s=super().snap()
        s.update(industry_levels=copy.deepcopy(self.industry_levels),
                 industry_rounds=copy.deepcopy(self.industry_rounds),
                 influence=copy.deepcopy(self.influence),political_i=copy.deepcopy(self.political_i),
                 deck=list(self.deck),discard_pile=list(self.discard_pile),
                 agenda_card=self.agenda_card,agenda_result=self.agenda_result,
                 agenda_chair=self.agenda_chair,agenda_snapshot=dict(self.agenda_snapshot),
                 agenda_votes=copy.deepcopy(self.agenda_votes),
                 agenda_tech_choices=copy.deepcopy(self.agenda_tech_choices),
                 agenda_01=self.agenda_01,agenda_05=self.agenda_05,
                 next_income_bonus=dict(self.next_income_bonus),
                 industry_index=self.industry_index,industry_closed=sorted(self.industry_closed))
        return s
    def start_round(self,order_choices=None):
        if self.ended or self.r>=6:raise Illegal("game ended")
        # S13-B regular income must remain subject to its original rate rule.
        prior_bonus=dict(self.next_income_bonus)
        super().start_round(order_choices=order_choices)
        if self.ended:return
        before=self.snap();atoms=[]
        for n,amount in prior_bonus.items():
            if amount:
                paid=self.pay(amount,self.p(n).rate)
                self.p(n).G+=paid
                atoms.append([n,"AG06_INCOME",paid])
        self.next_income_bonus={n:0 for n in NAMES}
        self.political_i={n:0 for n in NAMES}
        self.influence={n:0 for n in NAMES}
        self.agenda_01=False;self.agenda_05=False
        self.agenda_card=None;self.agenda_result=None;self.agenda_votes={}
        self.agenda_tech_choices={}
        self.industry_closed=set();self.industry_index=0
        self.record(None,"S17_ROUND_INIT",before,atoms,boundary="AG06 next-round impaired income")
    def place(self,n,action,tech_choices=None,boundary_hook=None):
        if action not in PROVISIONAL_POLITICAL_I:
            return super().place(n,action,tech_choices=tech_choices,boundary_hook=boundary_hook)
        self.require_turn(n)
        if self._pending_action or self.turn_phase!="ACTION_BEFORE":raise Illegal("prior action not finished")
        if action in self.occupied:return False
        before=self.snap();p=self.p(n)
        self.consume(p);self.occupied[action]=n;self.political_i[n]+=PROVISIONAL_POLITICAL_I[action]
        self._actor=n;self._pending_action=True;self.turn_phase="ACTION_AFTER"
        self.record(n,action,before,[["I_PROVISIONAL",1]],boundary="P10I provisional replacement: no VP")
        # The old 9VP and proportional VP are intentionally absent in S17.
        return True
    def _require_post_actions(self):
        if self.ended or self.phase!="actions" or self._pending_action or any(self.avail(n)>0 for n in NAMES):
            raise Illegal("unfinished ACTIONS")
    def begin_agenda(self,card=None,tech_choices=None):
        self._require_post_actions()
        if tech_choices is not None:
            if set(tech_choices)-set(NAMES):raise Illegal("unknown tech choice owner")
            for n,by_tier in tech_choices.items():
                for tier,cid in by_tier.items():
                    if tier not in TECH or cid not in [x[0] for x in TECH[tier]]:
                        raise Illegal("unknown agenda tech choice")
        if card is not None and card not in (self.deck if self.deck else self.discard_pile):
            raise Illegal("card absent in active draw/discard pool")
        before=self.snap();self.agenda_tech_choices=copy.deepcopy(tech_choices or {});self.phase="agenda";self.turn_phase="AGENDA"
        self.agenda_snapshot={n:self.p(n).P for n in NAMES}
        self.agenda_chair=max(NAMES,key=lambda n:(self.agenda_snapshot[n],self.p(n).action_order))
        for n in NAMES:self.influence[n]=self.agenda_snapshot[n]//30+self.political_i[n]
        if not self.deck:
            if not self.discard_pile:raise Blocked("empty AG deck")
            self.deck=list(self.discard_pile);self.discard_pile=[];self.rng.shuffle(self.deck)
        if card is not None and card not in self.deck:raise Illegal("card absent in deck")
        if card is None:card=self.rng.choice(self.deck)
        self.deck.remove(card);self.agenda_card=card
        self.record(None,"AGENDA_BEGIN",before,[["CARD_REVEAL",card],["CHAIR",self.agenda_chair],
             ["P_SNAPSHOT",dict(self.agenda_snapshot)],["I_ISSUE",dict(self.influence)]],
             boundary="draw one visible card; chair last")
        return card
    def vote_order(self):
        if self.phase!="agenda":raise Illegal("not agenda")
        i=NAMES.index(self.agenda_chair)
        return [NAMES[(i+k)%4] for k in range(1,5)]
    def vote(self,n,side,base=1,extra=0):
        if self.phase!="agenda" or n in self.agenda_votes or n!=self.vote_order()[len(self.agenda_votes)]:
            return False
        if side not in ("FOR","AGAINST") or type(base)!=int or type(extra)!=int or base<0 or extra<0:
            return False
        p=self.p(n);cost=50*extra
        if base>self.influence[n] or p.G<cost:return False
        before=self.snap();p.G-=cost;self.influence[n]-=base
        count=base+extra
        self.agenda_votes[n]={"side":side,"base":base,"extra":extra,"count":count,"G":cost}
        self.record(n,"AGENDA_VOTE",before,[["I",-base],["G",-cost],["VOTES",side,count]],
                    boundary="votes consumed; no refund")
        if len(self.agenda_votes)==4:self.resolve_agenda()
        return True
    def resolve_agenda(self):
        if self.phase!="agenda" or len(self.agenda_votes)!=4:raise Illegal("votes incomplete")
        before=self.snap()
        forvotes=sum(v["count"] for v in self.agenda_votes.values() if v["side"]=="FOR")
        against=sum(v["count"] for v in self.agenda_votes.values() if v["side"]=="AGAINST")
        result="FOR" if forvotes>against else "AGAINST" if against>forvotes else "TIE_VOID"
        atoms=[["TALLY",forvotes,against,result]]
        if result=="FOR":
            card=self.agenda_card
            if card=="AG-01":self.agenda_01=True;atoms.append(["INDUSTRY_G_DISCOUNT",20])
            if card=="AG-02":
                for n in NAMES:self.p(n).O+=1;atoms.append([n,"O_DIRECT",1])
            if card=="AG-03":
                for n in NAMES:
                    p=self.p(n);old=p.P;p.P=min(100,p.P+10);atoms.append([n,"P",p.P-old])
            if card=="AG-04":
                # Research grant, TX decision, and each exclusive technology card
                # are real events. The parent AGENDA_RESOLVE is metadata only.
                grant_before=self.snap()
                for n in NAMES:self.p(n).R+=2
                self.record(None,"AG04_RESEARCH_SIMULTANEOUS",grant_before,
                            [[n,"R",2] for n in NAMES],boundary="one atomic four-country grant")
                tx_before=self.snap();tx_atoms=[]
                self._claim_tx(tx_atoms)
                self.record(None,"AG04_TX_PRE_BATCH",tx_before,tx_atoms,
                            boundary="single TX decision after common grant")
                for n in self.order:self._agenda_technology_batch(n)
                # Take a fresh snapshot AFTER child effects: no overlapping parent delta.
                before=self.snap()
                atoms=[["TALLY",forvotes,against,result],["AG04_CHILD_EVENTS_LEDGER_ONLY"]]
            if card=="AG-05":self.agenda_05=True;atoms.append(["UPKEEP_O_REDUCTION",1])
            if card=="AG-06":
                if self.r==6:atoms.append(["NO_R7",0])
                else:
                    for n in NAMES:self.next_income_bonus[n]=10
                    atoms.append(["NEXT_R_G_BASIC",10])
        else:atoms.append(["NO_EFFECT" if result=="AGAINST" else "TIE_VOID",self.agenda_card])
        self.agenda_result=result
        self.discard_pile.append(self.agenda_card)
        atoms.append(["I_REMAIN_FOR_INDUSTRY",dict(self.influence)])
        self.phase="industry";self.turn_phase="INDUSTRY_OPEN";self.industry_index=0
        self.refresh()
        self.record(None,"AGENDA_RESOLVE",before,atoms,boundary="summary only for AG04; no duplicated child payments")
    def _claim_tx(self,atoms):
        if self.tx_owner is not None:return
        eligible=[n for n in self.order if self.p(n).R>=320]
        if eligible:
            self.tx_owner=eligible[0];atoms.append(["TX-01_CLAIM",eligible[0]])

    def _agenda_technology_batch(self,n):
        """Only AG-04 uses this instrumented, card-by-card S9 technology path."""
        p=self.p(n);choices=self.agenda_tech_choices.get(n,{})
        guard=0;cards=0
        while True:
            pending=next((t for t,threshold in enumerate(THRESHOLDS,1)
                          if p.R>=threshold and
                          not any(x.startswith("T"+str(t)+"-") for x in p.claimed)),None)
            if pending is None:break
            available=[v for v in TECH[pending] if v[0] not in self.tech_owners]
            if not available:raise Blocked("no remaining card at stage "+str(pending))
            selected=choices.get(pending,available[0][0])
            card=next((v for v in available if v[0]==selected),None)
            if card is None:raise Illegal("invalid AG04 tech choice "+selected)
            cid,target,amount=card
            before=self.snap()
            self.tech_owners[cid]=n;p.claimed.append(cid)
            self.apply_target(p,target,amount,tech=True)
            self.record(n,"AG04_TECH_CARD",before,
                        [["CLAIM",cid],["TECH_TIER",pending],[target,amount]],
                        boundary="exclusive claim and full immediate effect; then eligibility recheck")
            cards+=1
            tx_before=self.snap();tx_atoms=[]
            self._claim_tx(tx_atoms)
            if tx_atoms:
                self.record(n,"AG04_TX_AFTER_CARD",tx_before,tx_atoms,
                            boundary="first TX eligibility after full card effect")
            guard+=1
            if guard>5:raise Blocked("AG04 tech unlock recursion")
        before=self.snap()
        self.record(n,"AG04_TECH_BATCH",before,[["BATCH_DONE",n,cards]],
                    boundary="zero resource delta: country batch completed")
    def industry_current(self):
        if self.phase!="industry" or self.industry_index>=4:return None
        return self.order[self.industry_index]
    def industry_purchase(self,n,count=1):
        if n!=self.industry_current() or type(count)!=int or count<1:return False
        p=self.p(n);price=max(8,20-p.D-(2 if n=="N01" else 0));cost=count*price
        if p.G<cost:return False
        before=self.snap();p.G-=cost;p.O+=count;self.U+=3*count;self.U_created+=3*count
        self.refresh()
        self.record(n,"INDUSTRY_OIL_PURCHASE",before,[["G",-cost],["O",count],["U",3*count]],
                    boundary="completed purchase never refunded")
        return True
    def industry_develop(self,n):
        if n!=self.industry_current():return False
        level=self.industry_levels[n]
        if level>=5 or self.r in self.industry_rounds[n]:return False
        g,o,i,vp=INDUSTRY[level];g=max(0,g-(20 if self.agenda_01 else 0))
        p=self.p(n);from_i=min(i,self.influence[n]);sub=50*(i-from_i)
        if p.G<g+sub or p.O<o:
            self.record(n,"INDUSTRY_REJECT",self.snap(),legality=False,
                        reason=f"insufficient G/O; need G={g+sub}, O={o}, have G={p.G}, O={p.O}; OPEN retained")
            return False
        before=self.snap();p.G-=g+sub;p.O-=o;self.influence[n]-=from_i;p.VP+=vp
        self.industry_levels[n]+=1;self.industry_rounds[n].append(self.r)
        self._industry_close(n)
        self.record(n,"INDUSTRY_DEVELOP",before,[["LEVEL",level+1],["G",-g-sub],["O",-o],["I",-from_i],
                    ["I_REPLACED_G",sub],["VP",vp],["INDUSTRY_CLOSED",n]],
                    boundary="one step per country per round; CLOSED reflected in post-state")
        return True
    def industry_pass(self,n):
        if n!=self.industry_current():return False
        before=self.snap();self._industry_close(n)
        self.record(n,"INDUSTRY_PASS",before,[["INDUSTRY_CLOSED",n]],boundary="explicit pass; CLOSED post-state")
        return True
    def _industry_close(self,n):
        self.industry_closed.add(n);self.industry_index+=1
        if self.industry_index==4:self.turn_phase="DEC109_READY"
    def settle_round(self):
        if self.phase!="industry" or self.industry_index!=4 or self.ended:
            raise Illegal("industry not complete")
        # Agenda-earned T2-04 worker has no legal placement after ACTIONS.
        # Expire at R end in a separately auditable, zero-U event.
        for p in self.players.values():
            if p.temp:
                expired=p.temp;expire_before=self.snap()
                p.temp=0
                self.record(p.id,"S17_TEMP_WORKER_EXPIRE",expire_before,
                            [["TEMP_WORKER_EXPIRE",expired]],
                            boundary="round end after industry; no action phase reopened")
        # S13-B settlement implemented here without changing old class or profile.
        before=self.snap();atoms=[]
        for p in self.players.values():
            old=p.B;maint=max(0,self.oil_cost(old)-(1 if self.agenda_05 else 0))
            if maint>p.O:
                p.B=max(b for b in [0,20,40,60,80,100,120,old] if b<=old and
                        max(0,self.oil_cost(b)-(1 if self.agenda_05 else 0))<=p.O)
                maint=max(0,self.oil_cost(p.B)-(1 if self.agenda_05 else 0))
            p.O-=maint;p.oil_spent+=maint;atoms.append([p.id,"UPKEEP",old,p.B,maint])
        self.refresh()
        if self.U:
            if self.market_owner is not None:
                payee=self.market_owner
                val=self.U;self.p(payee).G+=val;self.U_paid+=val;self.U=0
                atoms.append(["U_PAID_MARKET_OWNER",payee,val])
            else:
                high=max(p.M for p in self.players.values())
                leaders=[p for p in self.players.values() if p.M==high]
                if len(leaders)==1:
                    val=self.U;self.p(leaders[0].id).G+=val;self.U_paid+=val;self.U=0
                    atoms.append(["U_PAID",leaders[0].id,val])
                elif self.r==6:
                    self.U_destroyed+=self.U;atoms.append(["U_DESTROY_TIE",self.U]);self.U=0
                else:self.U_carried+=self.U;atoms.append(["U_CARRIED",self.U])
        atoms.append(["I_EXPIRE",dict(self.influence)])
        self.influence={n:0 for n in NAMES}
        self.occupied={}
        for p in self.players.values():
            p.temp=0;p.P=max(0,p.P-10)
            if p.P<=15:p.VP-=10;p.rate=0;atoms.append([p.id,"RIOT",-10])
            elif p.P<=30:p.VP-=4;p.rate=50;atoms.append([p.id,"CAUTION",-4])
            else:p.rate=100
        self.phase="between_rounds";self.turn_phase="ROUND_END"
        self.record(None,"ROUND_END",before,atoms,boundary="S17 post-industry DEC109")
        if self.r==6:self.finalize()
    def invariant(self):
        visible=int(self.phase=="agenda" and self.agenda_card is not None and
                    self.agenda_card not in self.discard_pile)
        cards=self.deck+self.discard_pile+([self.agenda_card] if visible else [])
        return (super().invariant() and len(cards)==6 and len(set(cards))==6 and
                all(card in CARDS for card in cards) and
                all(0<=v<=5 for v in self.industry_levels.values()) and
                all(len(set(rs))==len(rs) for rs in self.industry_rounds.values()))
