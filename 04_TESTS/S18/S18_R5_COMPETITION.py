#!/usr/bin/env python3
"""S18-R5 preregistered specialization: instant vs normal VP vs hybrid.
Baseline=unchanged S18-R2 military, all 3 opponents fixed.
Failed/blocked games are excluded from all win-rate denominators.
"""
import argparse, collections, gzip, hashlib, json, pathlib, sys, traceback
from S17_S16_INTEGRATED_ENGINE import S17Game,NAMES
from S17_R1_LEGAL_PLAYTHROUGHS import state_ledger
from S17_R2_CANONICAL_ORACLE import verify_industry_event,verify_purchase_event
from S14_AGENTS import Agent
from S18_COMPETITIVE_AGENTS import S18Agent,POLICIES,VERSION
from S18_R2_COMPETITIVE_AGENTS import S18R2Agent,VERSION_R2
from S18_R3_MILITARY_AGENTS import S18R3Agent,S18R3CounterAgent,VERSION_R3,forecast
from S18_R3_V02_MILITARY_AGENTS import S18R3V02Agent,VERSION_R3_V02
from S18_R4_MILITARY_AGENTS import S18R4Agent,S18R4CounterAgent,VERSION_R4,COUNTER_VERSION
from S18_R5_SPECIALIZATION_AGENTS import R5NormalVPAgent,R5HybridAgent,VERSION_NORMAL,VERSION_HYBRID
from S18_COMPETITIVE_AGENTS import upkeep
from S17_R2_CANONICAL_ORACLE import S16_INDUSTRY_APPROVED as INDUSTRY_CANONICAL

BASE="S17-R1-S14-policy-original"
RULE="S17-S16-ONLY-TRIAL-v0.1"
ENGINE_SHA256="56398e94cace2aae479176fa482fcbf9226f1596f885e8cd1"
def serialize(g):
    return "".join(json.dumps(e,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n" for e in g.events).encode()

def validate(g):
    assert g.ended in ("NORMAL","MILITARY")
    assert g.r<=6 and (g.r==6 if g.ended=="NORMAL" else True)
    assert g.U_created==g.U_paid+g.U_destroyed+g.U
    assert g.invariant()
    for prev,nxt in zip(g.events,g.events[1:]):
        assert {k:v for k,v in prev["post_state"].items() if k not in ("turn","turn_phase","pending_action")}=={k:v for k,v in nxt["pre_state"].items() if k not in ("turn","turn_phase","pending_action")},("ledger discontinuity",prev["step"],nxt["step"],{k:[prev["post_state"].get(k),nxt["pre_state"].get(k)] for k in prev["post_state"] if k not in ("turn","turn_phase","pending_action") and prev["post_state"].get(k)!=nxt["pre_state"].get(k)})
    for e in g.events:
        pre,post=e["pre_state"],e["post_state"]
        assert post["U_created"]==post["U_paid"]+post["U_destroyed"]+post["U"]
        if e["action"]=="INDUSTRY_DEVELOP":verify_industry_event(e)
        if e["action"]=="INDUSTRY_OIL_PURCHASE":verify_purchase_event(e)
        if e["action"]=="INDUSTRY_REJECT":assert pre==post
        if e["action"]=="AGENDA_VOTE":
            n=e["player"];spent=pre["players"][n]["G"]-post["players"][n]["G"]
            assert spent>=0 and spent%50==0
            assert pre["influence"][n]>=post["influence"][n]
        if e["action"]=="AG04_RESEARCH_SIMULTANEOUS":
            assert all(post["players"][n]["R"]-pre["players"][n]["R"]==2 for n in NAMES)
        if e["action"]=="AG04_TECH_BATCH":
            assert pre["players"]==post["players"]
        if e["action"]=="MILITARY_AUTO_END":
            assert post["ended"]=="MILITARY" and post["U"]==0
    if g.ended=="MILITARY":
        ix=next(i for i,e in enumerate(g.events) if e["action"]=="MILITARY_AUTO_END")
        assert all(e["action"] not in ("ROUND_END","FINAL_6R","AGENDA_BEGIN") for e in g.events[ix+1:])
    else:assert sum(e["action"]=="FINAL_6R" for e in g.events)==1
    state_ledger(g) # S17-R1 independent ledger: oil, final VP, politics, industry, DEC109
    return True

def round_diagnostics(g,assignments):
    """Reconstruct resource/action bottlenecks from original event pre/post states.
    No direct state mutation and no inferred payments beyond engine snapshots.
    """
    rows=[]
    for rnd in range(1,g.r+1):
        evs=[e for e in g.events if e["round"]==rnd]
        begins=[e for e in evs if e["action"]=="ROUND_START"]
        agenda=[e for e in evs if e["action"]=="AGENDA_BEGIN"]
        votes=[e for e in evs if e["action"]=="AGENDA_VOTE"]
        for n in NAMES:
            pstart=begins[0]["post_state"]["players"][n] if begins else {}
            ppre=agenda[0]["pre_state"]["players"][n] if agenda else {}
            estate=agenda[0]["post_state"] if agenda else (evs[-1]["post_state"] if evs else {})
            stage=estate.get("industry_levels",{}).get(n,0)
            gprice,oprice,iprice,vp=INDUSTRY_CANONICAL[min(stage,4)]
            influence=estate.get("influence",{}).get(n,0)
            available_gold=ppre.get("G",0)
            available_oil=ppre.get("O",0)
            # Sold I in votes may vary; this is a pre-vote resource snapshot,
            # not a post-ballot legally payable amount.
            pv=[e for e in votes if e["player"]==n]
            actions=[e for e in evs if e["player"]==n and
                     e["action"] in ("ECON-H-PROD","ECON-M-PROD","ECON-U-CASH",
                                    "ECON-H-CASH","ECON-F","POL-U","POL-F",
                                    "MIL-U-O","REINFORCE-A","REINFORCE-B",
                                    "MIL-H-S","MIL-M-B1","MIL-M-B2","MIL-VICTORY")]
            dev=[e for e in evs if e["player"]==n and e["action"]=="INDUSTRY_DEVELOP"]
            purchased=[e for e in evs if e["player"]==n and e["action"] in ("PURCHASE_OIL","INDUSTRY_OIL_PURCHASE")]
            p_before_industry=next((e["pre_state"] for e in evs if e["player"]==n and
                                e["action"] in ("INDUSTRY_DEVELOP","INDUSTRY_PASS","INDUSTRY_REJECT","INDUSTRY_OIL_PURCHASE")),None)
            if p_before_industry is None:p_before_industry=estate
            ip=p_before_industry.get("players",{}).get(n,{})
            remaining=p_before_industry.get("influence",{}).get(n,0)
            cost_G=max(0,gprice-(20 if p_before_industry.get("agenda_01") else 0))+50*max(0,iprice-remaining)
            stage_need_O=oprice
            oil_unit=max(8,20-ip.get("D",0)-(2 if n=="N01" else 0))
            short_o=max(0,stage_need_O-ip.get("O",0))
            deficit=max(0,cost_G+short_o*oil_unit-ip.get("G",0))
            rows.append(dict(round=rnd,nation=n,policy=assignments[n],start={k:pstart.get(k) for k in ("G","O","Q","P","rate")},
                before_agenda={k:ppre.get(k) for k in ("G","O","Q","P","rate")},
                before_industry={k:ip.get(k) for k in ("G","O","Q","P","rate")},
                stage_before=stage,required=dict(G=cost_G,O=stage_need_O,I=iprice,
                                              I_available=remaining,oil_unit_G=oil_unit),
                gold_shortfall_including_oil=deficit,oil_shortfall=short_o,
                vote_details=[e["atoms"] for e in pv],
                action_choices=[e["action"] for e in actions],
                oil_purchases=[dict(action=e["action"],G=e["pre_state"]["players"][n]["G"]-e["post_state"]["players"][n]["G"],
                   O=e["post_state"]["players"][n]["O"]-e["pre_state"]["players"][n]["O"]) for e in purchased],
                industry_success=bool(dev),industry_after=g.industry_levels[n] if rnd==g.r else
                   max([x["post_state"]["industry_levels"][n] for x in evs if "industry_levels" in x["post_state"]],default=stage)))
    return rows

def milestones_from_events(g,military):
    """Only actual original S17 post-state events can satisfy a milestone."""
    seen={}; timeline=[]
    for e in g.events:
        snap=e["post_state"];p=snap["players"][military]
        enemy=sum(q["M"] for n,q in snap["players"].items() if n!=military)
        must=upkeep(p["B"])
        owned=snap["occupied"].get("MIL-VICTORY")==military
        flags=dict(M80=p["M"]>=80,M100=p["M"]>=100,M125=p["M"]>=125,
                   M125_above_rivals=p["M"]>=125 and p["M"]>enemy,
                   M125_oil=p["M"]>=125 and p["M"]>enemy and p["O"]>=must,
                   victory_slot=owned,
                   win_ready=p["M"]>=125 and p["M"]>enemy and p["O"]>=must and owned and snap["round"]>=4,
                   own_turn_end=e["action"]=="MILITARY_AUTO_END" and e["player"]==military)
        for name,hit in flags.items():
            if hit and name not in seen:
                seen[name]=dict(round=snap["round"],step=e["step"],action=e["action"],
                                M=p["M"],B=p["B"],S=p["S"],O=p["O"],enemy_M=enemy,upkeep=must)
        if e["action"] in ("MIL-M-B1","MIL-M-B2","MIL-H-S","MIL-F","NU-06","MIL-VICTORY","MILITARY_AUTO_END"):
            timeline.append(dict(round=e["round"],step=e["step"],action=e["action"],player=e["player"],
                 M=p["M"],B=p["B"],S=p["S"],O=p["O"],enemy_M=enemy,slot=owned))
    return seen,timeline

def military_round_ledger(g,n,decisions):
    rows=[]
    for r in range(1,g.r+1):
        ev=[e for e in g.events if e["round"]==r]
        start=next((e for e in ev if e["action"]=="ROUND_START"),None)
        stop=next((e for e in ev if e["action"]=="ROUND_END"),None)
        if not start:continue
        p=start["post_state"]["players"][n]
        placement=[e for e in ev if e["player"]==n and e["action"] not in ("ADVANCE","PURCHASE_OIL","INDUSTRY_PASS","INDUSTRY_DEVELOP","INDUSTRY_OIL_PURCHASE","AGENDA_VOTE") and e["action"] in
          ("ECON-F","ECON-H-CASH","ECON-U-CASH","ECON-M-PROD","ECON-H-PROD","MIL-M-B1","MIL-M-B2","MIL-H-S","MIL-U-O","MIL-F","MIL-VICTORY",
           "POL-U","POL-F","POL-H","REINFORCE-A","REINFORCE-B","NU-01","NU-05","NU-06","TECH-F","TECH-U","TECH-H")]
        buys=[e for e in ev if e["player"]==n and e["action"]=="PURCHASE_OIL"]
        mil=[e for e in placement if e["action"] in ("MIL-M-B1","MIL-M-B2","MIL-H-S","MIL-F","NU-06")]
        poli=[e for e in placement if e["action"] in ("POL-U","POL-F","POL-H")]
        cash=[e for e in placement if e["action"] in ("ECON-F","ECON-H-CASH","ECON-U-CASH")]
        rival=sum(q["M"] for k,q in start["post_state"]["players"].items() if k!=n)
        ed=stop["post_state"]["players"][n] if stop else ev[-1]["post_state"]["players"][n]
        ds=[d for d in decisions if d["round"]==r]
        unavailable_s=sum("MIL-H-S" not in d["legal_actions"] and d["occupied"].get("MIL-H-S") not in (None,n) for d in ds)
        unavailable_b=sum(not any(a in d["legal_actions"] for a in ("MIL-M-B1","MIL-M-B2")) for d in ds)
        g_sunk=sum(max(0,e["pre_state"]["players"][n]["G"]-e["post_state"]["players"][n]["G"]) for e in mil)
        paid_o=sum(e["post_state"]["players"][n]["O"]-e["pre_state"]["players"][n]["O"] for e in buys)
        lost_o=ed["oil_spent"]-p["oil_spent"]
        rows.append(dict(round=r,begin={k:p[k] for k in ("G","O","P","rate","B","S","M","Q","workers","temp","action_order")},
             end={k:ed[k] for k in ("G","O","P","rate","B","S","M","workers","temp")},
             opponent_M_start=rival,target_gap=max(0,max(125,rival+1)-p["M"]),
             chosen_actions=[e["action"] for e in placement],
             military_actions=[e["action"] for e in mil],military_gold_spent=g_sunk,
             political_actions=[e["action"] for e in poli],
             economic_actions=[e["action"] for e in cash],
             oil_purchases=[dict(G=e["pre_state"]["players"][n]["G"]-e["post_state"]["players"][n]["G"],
                 O=e["post_state"]["players"][n]["O"]-e["pre_state"]["players"][n]["O"]) for e in buys],
             free_oil_actions=sum(e["action"]=="MIL-U-O" for e in placement),
             reinforcements=sum(e["action"] in ("REINFORCE-A","REINFORCE-B") for e in placement),
             upkeep_o_spent=lost_o,
             observed_no_premium_slot_decisions=unavailable_s,observed_no_middle_B_decisions=unavailable_b,
             military_legal_choices=[dict(action=d["selected"],top=d["top"]) for d in ds],
             income_impairment_next=max(0,ed["Q"]-((ed["Q"] if ed["rate"]==100 else (ed["Q"]+1)//2 if ed["rate"]==50 else 0))) if stop else None))
    return rows

def game(seed,rotation,version,mode,output):
    # Rotation crosses national identity and policy without modifying national powers.
    assignments={n:POLICIES[(j+rotation)%4] for j,n in enumerate(NAMES)}
    military=next(n for n,p in assignments.items() if p=="military")
    agents={n:((R5NormalVPAgent if version=="normal_vp" else R5HybridAgent if version=="hybrid" else S18R4Agent)(assignments[n],seed*17+j,"adaptive") if n==military else
       (S18R3CounterAgent if mode=="original_d3" else S18R2Agent)(assignments[n],seed*17+j,"adaptive")) for j,n in enumerate(NAMES)}
    id=f"S18-R5-{version}-{mode}-{seed}-rot{rotation}"
    g=S17Game(seed=seed,game_id=id)
    placements=collections.Counter(); votes=[];industry=[];chairs=collections.Counter()
    action_order=[];choices=[];illegal=0;decision_trace=[]
    for round_no in range(1,7):
        if g.ended:break
        g.start_round()
        guard=0
        while g.current() is not None and not g.ended:
            guard+=1
            assert guard<300,("action guard",round_no)
            n=g.current();agent=agents[n]
            obs=g.observe(n);obs["round"]=g.r
            obs["industry_level"]=g.industry_levels[n]
            obs["influence"]=g.influence[n]
            obs["agenda_01"]=g.agenda_01
            planned=agent.planning_snapshot(obs) if n==military else {}
            requested=agent.oil_request(obs)
            g_pre_purchase=g.p(n).G; o_pre_purchase=g.p(n).O
            if requested:
                p=g.p(n);price=max(8,20-p.D-(2 if n=="N01" else 0))
                qty=min(requested,p.G//price)
                if qty:assert g.purchase(n,qty)
            obs=g.observe(n);obs["round"]=g.r
            obs["industry_level"]=g.industry_levels[n]
            obs["influence"]=g.influence[n]
            obs["agenda_01"]=g.agenda_01
            action,score,top=agent.select(obs)
            assert action in g.legal_actions(n),("illegal action",n,action)
            if n==military:
                decision_trace.append(dict(round=g.r,step=g.step,nation=n,action_order=g.p(n).action_order,
                   G=obs["players"][n]["G"],O=obs["players"][n]["O"],P=obs["players"][n]["P"],
                   rate=obs["players"][n]["rate"],B=obs["players"][n]["B"],S=obs["players"][n]["S"],
                   M=obs["players"][n]["M"],workers=g.avail(n),occupied=dict(obs["occupied"]),
                   legal_actions=list(obs["legal_actions"]),selected=action,selected_score=score,top=top,
                   score_table=dict(getattr(agent,"last_scores",{})) if n==military else dict(top),
                   forecast=planned,requested_oil=requested,
                   oil_bought=g.p(n).O-o_pre_purchase,oil_purchase_G=g_pre_purchase-g.p(n).G,
                   current_market_owner=g.market_owner,U=g.U))
            tech=agent.tech_choices(obs)
            assert g.place(n,action,tech_choices=tech) is True
            placements[(n,action)]+=1
            # The legacy S13/S17 takeover requires separate legal self approval.
            # This is a *contested policy choice*, never a forced acquisition.
            if action=="ECON-MARKET-TAKEOVER" and not g.ended:
                if g.p(n).B>=60 and g.p(n).G>=120:
                    assert g.approve(n,"ECON-MARKET-TAKEOVER") is True
            action_order.append([g.r,n,g.p(n).action_order,action])
            if not g.ended:g.finish_action(n)
            assert g.invariant()
        if g.ended:break
        card=g.begin_agenda()
        chairs[g.agenda_chair]+=1
        for n in g.vote_order():
            side,base,extra=agents[n].vote_choice(g,n,card)
            assert g.vote(n,side,base=base,extra=extra),("vote illegal",card,n,side,base,extra)
            votes.append([g.r,n,card,side,base,extra])
        for n in g.order:
            pass  # chronological industry decisions are handled by game.industry_current()
        while g.industry_current() is not None:
            n=g.industry_current();pre=g.snap()
            success=agents[n].develop(g,n)
            if success:
                industry.append([g.r,n,g.industry_levels[n],
                                 pre["players"][n]["G"]-g.p(n).G,
                                 pre["players"][n]["O"]-g.p(n).O,
                                 pre["influence"][n]-g.influence[n],
                                 g.p(n).VP-pre["players"][n]["VP"]])
            else:assert g.industry_pass(n)
        g.settle_round()
        assert g.invariant()
    validate(g)
    diagnostics=round_diagnostics(g,assignments)
    milestones,timeline=milestones_from_events(g,military)
    military_rounds=military_round_ledger(g,military,decision_trace)
    raw=serialize(g)
    output.mkdir(parents=True,exist_ok=True)
    (output/(id+".jsonl.gz")).write_bytes(gzip.compress(raw,mtime=0))
    # Individual event-based VP sources: differentiate actual industry and FINAL amounts.
    vp_sources={}
    for n in NAMES:
        src=collections.Counter()
        for e in g.events:
            pre,post=e["pre_state"],e["post_state"]
            delta=post["players"][n]["VP"]-pre["players"][n]["VP"]
            if delta:src[e["action"]]+=delta
        vp_sources[n]=dict(src)
    rank=sorted(NAMES,key=lambda n:(-g.p(n).VP,g.p(n).initial_vp,-g.p(n).action_order))
    if g.ended=="MILITARY":
        winners=[e["player"] for e in g.events if e["action"]=="MILITARY_AUTO_END"]
        assert len(winners)==1 and winners[0]==military
        rank=[military]+[x for x in rank if x!=military]
    return dict(id=id,seed=seed,rotation=rotation,version=version,
        policy_version=VERSION_R4 if version=="r4" else VERSION_NORMAL if version=="normal_vp" else VERSION_HYBRID,rule=RULE,
        opponent_version="R3-D3-original" if mode=="original_d3" else VERSION_R2,
        scenario=mode,assignments=assignments,military_nation=military,seat_order=list(g.order),
        status="PASS",end=g.ended,round=g.r,winner=rank[0],
        winner_policy=assignments[rank[0]],vp={n:g.p(n).VP for n in NAMES},
        vp_sources=vp_sources,industry_levels=dict(g.industry_levels),
        industry=industry,chairs=dict(chairs),votes=votes,
        P={n:g.p(n).P for n in NAMES},M={n:g.p(n).M for n in NAMES},
        O={n:g.p(n).O for n in NAMES},R={n:g.p(n).R for n in NAMES},
        tx_owner=g.tx_owner,tech_owners=dict(g.tech_owners),market_owner=g.market_owner,
        military_objective=g.p(military).objective,
        military_final_breakdown=dict(g.p(military).final_breakdown),
        military_start_B=15,military_start_S=(5 if military=="N03" else 0),
        military_actions_NU=[a[3] for a in action_order if a[1]==military and a[3].startswith("NU-")],
        U=dict(created=g.U_created,paid=g.U_paid,destroyed=g.U_destroyed,outstanding=g.U),
        placements={n:{a:v for (owner,a),v in placements.items() if owner==n} for n in NAMES},
        actions=action_order,events=len(g.events),diagnostics=diagnostics,
        military_milestones=milestones,military_timeline=timeline,military_rounds=military_rounds,
        opponent_denials={a:sum(1 for e in g.events if e["player"]!=military and e["action"]==a) for a in ("MIL-H-S","MIL-U-O","MIL-VICTORY","MIL-M-B1","MIL-M-B2","ECON-H-CASH","ECON-U-CASH","ECON-MARKET-TAKEOVER","APPROVE_ECON-MARKET-TAKEOVER")},
        military_decisions=decision_trace,
        event_sha256=hashlib.sha256(raw).hexdigest())

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--output",required=True)
    cli.add_argument("--seeds",default="18501,18502,18503,18504")
    cli.add_argument("--rotations",default="0,1,2,3")
    cli.add_argument("--versions",default="r4,normal_vp,hybrid")
    cli.add_argument("--mode",default="standard",choices=("standard","original_d3"))
    args=cli.parse_args()
    output=pathlib.Path(args.output);output.mkdir(parents=True,exist_ok=True)
    seeds=[int(x) for x in args.seeds.split(",")];rotations=[int(x) for x in args.rotations.split(",")]
    versions=args.versions.split(",");scenarios=[args.mode]
    planned=len(seeds)*len(rotations)*len(versions)*len(scenarios)
    assert 1<=planned<=128
    assert set(versions)<=set(("r4","normal_vp","hybrid"))
    rows=[];fail=[]
    for seed in seeds:
        for rotation in rotations:
            for version in versions:
                for scenario in scenarios:
                    ident=f"S18-R5-{version}-{scenario}-{seed}-rot{rotation}"
                    try:
                        row=game(seed,rotation,version,scenario,output);rows.append(row)
                        print(json.dumps(dict(game=ident,status="PASS",winner=row["winner_policy"],end=row["end"],industry=row["industry_levels"]),ensure_ascii=False),flush=True)
                    except Exception as exc:
                        fail.append(dict(id=ident,status="BLOCKED",error=repr(exc),traceback=traceback.format_exc()))
                        print(json.dumps(dict(game=ident,status="BLOCKED",error=repr(exc))),flush=True)
    wins=collections.Counter((r["version"],r["scenario"],r["winner_policy"]) for r in rows)
    cohorts={}
    for version in versions:
        for scenario in scenarios:
            group=[row for row in rows if row["version"]==version and row["scenario"]==scenario]
            metrics={}
            for policy in POLICIES:
                participants=[(row,n) for row in group for n,p in row["assignments"].items() if p==policy]
                if not participants:continue
                stage=[row["industry_levels"][n] for row,n in participants]
                points=[row["vp"][n] for row,n in participants]
                ballot=[v for row,n in participants for v in row["votes"] if v[1]==n]
                metrics[policy]=dict(games=len(participants),
                    wins=sum(row["winner"]==n for row,n in participants),
                    average_vp=round(sum(points)/len(points),3),
                    min_vp=min(points),max_vp=max(points),
                    industry_max=max(stage),industry_stage4=sum(x>=4 for x in stage),
                    industry_stage5=sum(x>=5 for x in stage),
                    chair_count=sum(row["chairs"].get(n,0) for row,n in participants),
                    votes_for=sum(v[3]=="FOR" for v in ballot),
                    votes_against=sum(v[3]=="AGAINST" for v in ballot),
                    extra_vote_G=50*sum(v[5] for v in ballot),
                    tx_claims=sum(row["tx_owner"]==n for row,n in participants),
                    market_takeovers=sum(row["market_owner"]==n for row,n in participants),
                    military_wins=sum(row["end"]=="MILITARY" and row["winner"]==n for row,n in participants),
                    total_U_created_in_games=sum(row["U"]["created"] for row,n in participants))
            cohorts[version+"/"+scenario]=metrics
    nation_wins=dict(collections.Counter(row["winner"] for row in rows))
    distinct_agenda=dict(collections.Counter(v[2]+":"+v[3] for row in rows for v in row["votes"]))
    aggregate=dict(planned=planned,valid=len(rows),blocked=len(fail),
        country_policy={n:{v:dict(games=sum(x["military_nation"]==n and x["version"]==v for x in rows),
              normal_wins=sum(x["military_nation"]==n and x["version"]==v and x["winner"]==n and x["end"]=="NORMAL" for x in rows),
              military_ends=sum(x["military_nation"]==n and x["version"]==v and x["end"]=="MILITARY" for x in rows),
              stage125=sum(x["military_nation"]==n and x["version"]==v and "M125" in x["military_milestones"] for x in rows),
              max_M=max([x["M"][n] for x in rows if x["military_nation"]==n and x["version"]==v] or [0])) for v in versions} for n in NAMES},
        counterplay_totals={v:{a:sum(x["opponent_denials"][a] for x in rows if x["version"]==v) for a in ("MIL-H-S","MIL-U-O","MIL-VICTORY","ECON-MARKET-TAKEOVER","APPROVE_ECON-MARKET-TAKEOVER")} for v in versions},
        wins=[dict(version=v,scenario=s,policy=p,wins=count) for (v,s,p),count in sorted(wins.items())],
        end_counts=dict(collections.Counter(r["end"] for r in rows)),
        military_milestones={v:{key:sum(key in x["military_milestones"] for x in rows if x["version"]==v) for key in ("M80","M100","M125","M125_above_rivals","M125_oil","victory_slot","win_ready","own_turn_end")} for v in versions},
        military_max_M={v:max((x["M"][x["military_nation"]] for x in rows if x["version"]==v),default=0) for v in versions},
        unique_seeds=len(set(x["seed"] for x in rows)),
        action_trajectory_unique=len(set(tuple(tuple(q) for q in x["actions"]) for x in rows)),
        cohorts=cohorts,nation_wins=nation_wins,ballot_tally=distinct_agenda,
        note="Only PASS games counted; mixed opponent policy and national ability confound comparisons. Exploratory, not final balance.")
    (output/"results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    (output/"failures.json").write_text(json.dumps(fail,ensure_ascii=False,indent=2))
    (output/"summary.json").write_text(json.dumps(aggregate,ensure_ascii=False,indent=2))
    print("S18_R5_SUMMARY "+json.dumps(aggregate,ensure_ascii=False),flush=True)
    if fail:raise SystemExit(1)
if __name__=="__main__":main()
