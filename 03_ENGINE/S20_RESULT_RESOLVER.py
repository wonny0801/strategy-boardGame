"""Pure DEC-057 normal-result projection. No mutation and no RNG."""
NAMES = ("N01", "N02", "N03", "N04")
RULE = "DEC-057:VP_DESC_INITIAL_ASC_R6_ACTION_DESC"

def unresolved(reason, step=None):
    return dict(type="NORMAL",status="UNRESOLVED",winner=None,ranking=[],
                rule_id=RULE,source_event_step=step,
                winner_authority="insufficient authoritative data",reason=reason)

def resolve_normal(state, events, outcome):
    if outcome!="NORMAL" or not isinstance(state,dict) or not isinstance(events,(list,tuple)):
        return unresolved("not a normal ending or missing original data")
    if type(state.get("round")) is not int or state["round"]!=6 or state.get("ended")!="NORMAL":
        return unresolved("not a normal 6R terminal snapshot")
    finals=[e for e in events if isinstance(e,dict) and e.get("action")=="FINAL_6R"
            and e.get("legality") is not False]
    if len(finals)!=1 or not events or events[-1] is not finals[0]:
        return unresolved("unique final event absent")
    end=finals[0]
    step=end.get("step")
    if type(step) is not int or step<=0 or type(end.get("round")) is not int or end["round"]!=6:
        return unresolved("invalid final event metadata")
    if end.get("post_state")!=state:
        return unresolved("event/snapshot contradiction",step)
    players=state.get("players")
    if not isinstance(players,dict) or set(players)!=set(NAMES):
        return unresolved("four nations not present",step)
    ranking=[]
    action_numbers=set()
    for nation in NAMES:
        p=players[nation]
        if not isinstance(p,dict):return unresolved("invalid nation",step)
        vp,initial,action=p.get("VP"),p.get("initial_vp"),p.get("action_order")
        if any(type(x) is not int for x in (vp,initial,action)):
            return unresolved("VP, initial VP or action number is not integer",step)
        if action not in (1,2,3,4) or action in action_numbers:
            return unresolved("invalid or duplicate 6R action number",step)
        action_numbers.add(action)
        ranking.append(dict(nation=nation,final_vp=vp,initial_vp=initial,action_order=action))
    ranking.sort(key=lambda x:(-x["final_vp"],x["initial_vp"],-x["action_order"]))
    ranking=[dict(rank=i+1,**item) for i,item in enumerate(ranking)]
    return dict(type="NORMAL",status="CONFIRMED",winner=ranking[0]["nation"],
                ranking=ranking,round=6,rule_id=RULE,source_event_step=step,
                winner_authority="FINAL_6R post_state and DEC-057")
