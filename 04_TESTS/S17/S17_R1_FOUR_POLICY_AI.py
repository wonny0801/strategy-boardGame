#!/usr/bin/env python3
"""S17-R1 four-policy legal AI smoke, not balance/win-rate inference."""
import collections,json
from S17_S16_INTEGRATED_ENGINE import S17Game,NAMES,INDUSTRY
from S14_AGENTS import Agent

def run(seed=17701):
    policies={'N01':'economy','N02':'politics','N03':'military','N04':'research'}
    agents={n:Agent(policies[n],seed+100*k) for k,n in enumerate(NAMES)}
    g=S17Game(seed=seed,game_id=f'S17-R1-AI-{seed}')
    actions=collections.Counter(); illegal=0;draws=[]
    for rnd in range(1,7):
        if g.ended:break
        g.start_round()
        guard=0
        while g.current() is not None and not g.ended:
            guard+=1;assert guard<240
            n=g.current();obs=g.observe(n);obs["round"]=g.r
            requested=agents[n].oil_request(obs)
            if requested:
                # A policy request may be unaffordable after a previous action; only act if legal.
                p=g.p(n);price=max(8,20-p.D-(2 if n=='N01' else 0))
                qty=min(requested,p.G//price)
                if qty:assert g.purchase(n,qty)
            if g.ended:break
            obs=g.observe(n);action,score,rank=agents[n].select(obs)
            assert action in g.legal_actions(n),(n,action,obs)
            choice=agents[n].tech_choices(obs)
            assert g.place(n,action,tech_choices=choice) is True
            actions[policies[n]]+=1
            if not g.ended:g.finish_action(n)
            assert g.invariant()
        if g.ended:break
        card=g.begin_agenda();draws.append(card)
        for n in g.vote_order():
            # Default policy uses up to one existing influence per player, no invented 50G.
            assert g.vote(n,'FOR',base=min(1,g.influence[n]))
        while g.industry_current():
            n=g.industry_current()
            if not g.industry_develop(n):
                assert g.industry_pass(n)
        g.settle_round();assert g.invariant()
    assert g.ended in ('NORMAL','MILITARY')
    assert all(actions[p]>0 for p in policies.values())
    return dict(seed=seed,status=g.ended,round=g.r,actions=dict(actions),
                industry=g.industry_levels,VP={n:g.p(n).VP for n in NAMES},
                U_created=g.U_created,U_paid=g.U_paid,U_destroyed=g.U_destroyed,
                no_forced_state=True,cards=draws)
if __name__=='__main__':
    runs=[run(seed) for seed in (17701,17702,17703)]
    print(json.dumps(runs,ensure_ascii=False,indent=2))
