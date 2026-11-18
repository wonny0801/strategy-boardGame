#!/usr/bin/env python3
"""Competitive 4-country / 6-round Monte Carlo, deterministic policies and replay.
Usage (from repo root): PYTHONPATH='03_ENGINE:03_ENGINE/agents' python 03_ENGINE/runners/S14_SIMULATION_RUNNER.py --count 8 --out /tmp/s14-rngfix
All failed attempts remain in denominator. Source S13B file must be available on PYTHONPATH.
"""
import argparse,collections,csv,gzip,hashlib,json,pathlib,random,statistics,time,traceback,sys
from S14_AI_COMPETITION_ENGINE import S14Game,PROFILE
from S14_AGENTS import Agent,POLICIES
from S13B_COMPLETE_RULE_ENGINE import NAMES

# Historical S14-BASE-v0.1 (140 runs) is immutable. This runner is a separate corrected generation.
RUNNER_REVISION="S14-RNG-LOG-FIX-v0.2"
TRIAL_PROFILE=PROFILE+" | "+RUNNER_REVISION

def sha(b):return hashlib.sha256(b).hexdigest()
def j(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def assignments(i):
    # 7-policy balanced cyclic shifts; within group rotate nation offset and four distinct agents
    rng=random.Random(9713+i*38119);pool=list(POLICIES);rng.shuffle(pool);return {n:pool[k] for k,n in enumerate(NAMES)}
def run_one(i, engine_sha,agent_sha,profile=TRIAL_PROFILE, agent_class=None, mapping_override=None, fixed_orders=False):
    seed=1400000+7919*i; t0=time.perf_counter(); mapping=dict(mapping_override) if mapping_override is not None else assignments(i)
    if set(mapping)!=set(NAMES):raise ValueError('mapping must cover exactly four nations')
    actor_class=agent_class or Agent
    agents={n:actor_class(mapping[n],seed+104729*k) for k,n in enumerate(NAMES)}
    sr=random.Random(seed);draft=sr.sample(NAMES,4);avail=[f'NO-{k:02}' for k in range(1,5)]; objectives={}
    for n in draft:
        legal=avail+[f'NO-{int(n[-1])+4:02}'];target=agents[n].objective(n,legal); objectives[n]=target
        if target in avail:avail.remove(target)
    game_id=f'S14-RNGFIX-{i:04}';g=S14Game(seed,game_id=game_id,draft=draft,objectives=objectives)
    decisions=[];history=[];error='';attempted=0;illegal=0;status='BLOCKED';winner=None;ties=[]
    oil_purchased=collections.Counter();free=collections.Counter();rein=collections.Counter();approvals=collections.Counter();
    try:
        for round_no in range(1,7):
            if g.ended:break
            probe=random.Random();probe.setstate(g.rng.getstate());tie=NAMES[:];probe.shuffle(tie)
            priority=sorted(NAMES,key=lambda n:(g.p(n).VP,-g.p(n).action_order if round_no>1 else tie.index(n)))
            available_numbers=set(range(1,5));selections={}
            for n in priority:
                observation=g.observe(n);observation['round']=round_no
                pick=NAMES.index(n)+1 if fixed_orders else agents[n].action_number(available_numbers,observation)
                if pick not in available_numbers:raise AssertionError('illegal order selection')
                available_numbers.remove(pick);selections[n]=pick
            g.start_round(order_choices=selections);history.append({'round':round_no,'priority':priority,'numbers':selections,'order':list(g.order)})
            while not g.ended and g.current() is not None:
                attempted+=1
                if attempted>320:raise RuntimeError('turn guard >320')
                n=g.current();p=g.p(n);agent=agents[n];obs=g.observe(n)
                # DEC109; purchase only at legal action_before, without invalid purchase attempts
                req=agent.oil_request(obs)
                if req>0:
                    if not g.purchase(n,req):raise AssertionError('legal oil purchase rejected')
                    oil_purchased[n]+=req
                # A legal purchase can trigger MILITARY_AUTO_END at action_before.
                # Do not ask an agent for moves after the game has ended (S14.2-B 8006).
                if g.ended:break
                # reserved specials may succeed in action_before after previously prepared reservation
                for special in ('ECON-MARKET-TAKEOVER','ECON-GROWTH','TECH-INNOV','POL-SPECIAL'):
                    if g.occupied.get(special)!=n or special in g.closed:continue
                    if special=='ECON-MARKET-TAKEOVER':ok=p.B>=60 and p.G>=120
                    elif special=='ECON-GROWTH':ok=p.Q>=100 and p.G>=100 and p.O>=3
                    elif special=='TECH-INNOV':ok=g.r>=4 and p.R>=155 and p.G>=80
                    else:ok=g.r>=4 and p.P>=80 and p.G>=90
                    if ok:
                        if g.approve(n,special) is not True:raise AssertionError('legal special approval rejected')
                        approvals[n]+=1
                    if g.ended:break
                if g.ended:break
                obs=g.observe(n)
                if g.ended:break
                action,score,rank=agent.select(obs)
                before_p=g.p(n).placements
                tech=agent.tech_choices(obs)  # exactly one RNG draw sequence; reused for log and engine
                decisions.append({'game_id':game_id,'round':g.r,'actor':n,'policy':mapping[n],
                                  'action':action,'score':score,'top5':rank,'legal_count':len(obs['legal_actions']),
                                  'boundary':'action_before','seed':agent.seed,'tech_choices':tech})
                # policy can act at between_completed_atoms on its own prior reservations
                def atom_hook(game,actor,position):
                    if game.ended:return
                    for a in ('ECON-MARKET-TAKEOVER','ECON-GROWTH','TECH-INNOV','POL-SPECIAL'):
                        if game.occupied.get(a)!=actor or a in game.closed:continue
                        q=game.p(actor)
                        qualifies= a=='ECON-MARKET-TAKEOVER' and q.B>=60 and q.G>=120 or a=='ECON-GROWTH' and q.Q>=100 and q.G>=100 and q.O>=3 or a=='TECH-INNOV' and q.R>=155 and q.G>=80 or a=='POL-SPECIAL' and q.P>=80 and q.G>=90
                        if qualifies and game.approve(actor,a,boundary='between_completed_atoms') is True: approvals[actor]+=1
                result=g.place(n,action,tech_choices=tech,boundary_hook=atom_hook)
                if result is not True:illegal+=1;raise AssertionError('legal action refused '+str(action))
                if g.p(n).placements!=before_p+1:raise AssertionError('placement not consumed exactly once')
                if action in ('ECON-F','POL-F','TECH-F','MIL-F'):free[n]+=1
                if action.startswith('REINFORCE-'):rein[n]+=1
                if not g.ended:
                    # action_after is a separate legal phase; special approval after B/Q etc changes
                    for a in ('ECON-MARKET-TAKEOVER','ECON-GROWTH','TECH-INNOV','POL-SPECIAL'):
                        if g.occupied.get(a)!=n or a in g.closed:continue
                        q=g.p(n)
                        qualifies=a=='ECON-MARKET-TAKEOVER' and q.B>=60 and q.G>=120 or a=='ECON-GROWTH' and q.Q>=100 and q.G>=100 and q.O>=3 or a=='TECH-INNOV' and q.R>=155 and q.G>=80 or a=='POL-SPECIAL' and q.P>=80 and q.G>=90
                        if qualifies:
                            if g.approve(n,a,boundary='action_after') is not True:raise AssertionError('approved action_after rejected')
                            approvals[n]+=1
                    if not g.ended:g.finish_action(n)
                if not g.invariant():raise AssertionError('U/resource invariant during action')
            if not g.ended:
                g.settle_round()
                if not g.invariant():raise AssertionError('U/resource invariant after round')
        if g.ended not in ('NORMAL','MILITARY'):raise RuntimeError('game did not terminate')
        status=g.ended
        if status=='MILITARY':
            last=next(e for e in reversed(g.events) if e['action']=='MILITARY_AUTO_END');winner=last['player'];ties=[winner]
        else:
            top=max(p.VP for p in g.players.values());cands=[n for n in NAMES if g.p(n).VP==top]
            mininitial=min(g.p(n).initial_vp for n in cands);cands=[n for n in cands if g.p(n).initial_vp==mininitial]
            topnumber=max(g.p(n).action_order for n in cands);cands=[n for n in cands if g.p(n).action_order==topnumber]
            winner=cands[0] if len(cands)==1 else None;ties=cands
    except Exception as exc:
        status='FAIL' if isinstance(exc, AssertionError) else 'BLOCKED'
        error=repr(exc)+' | '+traceback.format_exc(limit=2)
    for e in g.events:
        u=e['U_ledger'];assert u['issued']==u['paid']+u['destroyed']+u['outstanding'],('event U invariant',game_id,e['step'])
    evbytes='\n'.join(j(e) for e in g.events).encode(); replay_sha=sha(evbytes)
    row={'game_id':game_id,'trial_profile':profile,'patch_profile':'NONE','engine_sha256':engine_sha,'agent_sha256':agent_sha,
         'seed':seed,'draft_order':j(draft),'objectives':j(objectives),'action_number_history':j(history),
         'nation_to_agent':j(mapping),'seat_order':j(NAMES),'status':status,'end_round':g.r,'winner':winner or '',
         'tie_group':j(ties),'replay_sha256':replay_sha,'errors':error,'actions':attempted,'illegal_actions':illegal,
         'events':len(g.events),'elapsed_s':round(time.perf_counter()-t0,5),'U_created':g.U_created,
         'U_paid':g.U_paid,'U_destroyed':g.U_destroyed,'U_outstanding':g.U,'market_owner':g.market_owner or '',
         'tx_owner':g.tx_owner or ''}
    national=[]
    for n,p in g.players.items():
        market_U=sum(x[2] for event in g.events if event['action']=='ROUND_END' for x in event['atoms'] if len(x)>=3 and x[0]=='U_PAID_MARKET_OWNER' and x[1]==n)
        national.append({'game_id':game_id,'nation':n,'agent':mapping[n],'seat':NAMES.index(n)+1,'draft_position':p.draft_order,
          'initial_VP':p.initial_vp,'final_VP':p.VP,'rounds_played':g.r,'placements':sum(1 for e in g.events if e['player']==n and e['action'] in obs_actnames),
          'free_basics':free[n],'reinforcement_claims':rein[n], 'ultimate_used':len(p.used), 'specials_approved':approvals[n],
          'tech_claims':len(p.claimed),'tx_owned':int(g.tx_owner==n),'market_owned':int(g.market_owner==n),
          'market_U_earned':market_U,'oil_purchased':oil_purchased[n],'oil_spent':p.oil_spent,
          'B_lost_to_upkeep':sum(max(0,x[2]-x[3]) for ev in g.events if ev['action']=='ROUND_END' for x in ev['atoms'] if len(x)>=5 and x[0]==n and x[1]=='UPKEEP'),
          'P_final':p.P,'Q_final':p.Q,'R_final':p.R,'B_final':p.B,'M_final':p.M,'G_final':p.G,'O_final':p.O,
          'win_type':status if winner==n else 'NONE', 'objective':p.objective})
    return row,national,g.events,decisions
obs_actnames=set(['ECON-MARKET-TAKEOVER','REINFORCE-A','REINFORCE-B']) | set(__import__('S13B_COMPLETE_RULE_ENGINE').GENERAL) |set(__import__('S13B_COMPLETE_RULE_ENGINE').BASICS) |set(__import__('S13B_COMPLETE_RULE_ENGINE').SPECIALS)|{f'NU-{i:02}' for i in range(1,9)}

def aggregate(matches,nations):
  counts=collections.Counter(row['status'] for row in matches);completed=[m for m in matches if m['status'] in ('NORMAL','MILITARY')]
  def tally(key):
    names=sorted({n[key] for n in nations});out={}
    for name in names:
      sub=[n for n in nations if n[key]==name];finished=[n for n in sub if any(m['game_id']==n['game_id'] and m['status'] in ('NORMAL','MILITARY') for m in completed)]
      wins=sum(n['win_type'] in ('NORMAL','MILITARY') for n in finished)
      rate=wins/len(finished) if finished else 0
      # Wilson interval, marginal only; correlated within games and heterogeneous opponents
      z=1.96;N=len(finished);den=1+z*z/N if N else 1
      mid=(rate+z*z/(2*N))/den if N else 0;half=z*((rate*(1-rate)/N+z*z/(4*N*N))**.5)/den if N else 0
      out[str(name)]={'entries_all':len(sub),'entries_completed':N,'wins':wins,'win_rate':rate,'wilson_95': [round(mid-half,4),round(mid+half,4)] if N else None,
                      'mean_VP_normal_only':round(statistics.mean(n['final_VP'] for n in finished if any(m['game_id']==n['game_id'] and m['status']=='NORMAL' for m in completed)),3) if any(any(m['game_id']==n['game_id'] and m['status']=='NORMAL' for m in completed) for n in finished) else None,
                      'free_fraction':round(sum(n['free_basics'] for n in sub)/max(1,sum(n['placements'] for n in sub)),4),
                      'mean_research':round(statistics.mean(n['R_final'] for n in finished),2) if N else None}
    return out
  return {'attempted_games':len(matches),'completed_games':len(completed),'status':dict(counts),
          'unique_matchups':len({m['nation_to_agent'] for m in matches}),
          'unique_draft_orders':len({m['draft_order'] for m in matches}),
          'by_nation':tally('nation'),'by_policy':tally('agent'),'by_seat':tally('seat'), 'by_draft_position':tally('draft_position'),
          'military_win_rounds':dict(collections.Counter(str(m['end_round']) for m in matches if m['status']=='MILITARY')),
          'market_acquisitions':sum(bool(m['market_owner']) for m in matches),
          'TX_claims':sum(bool(m['tx_owner']) for m in matches),
          'U_issued':sum(m['U_created'] for m in matches),'U_paid':sum(m['U_paid'] for m in matches),'U_destroyed':sum(m['U_destroyed'] for m in matches),
          'oil_purchased':sum(n['oil_purchased'] for n in nations),'oil_upkeep_spent':sum(n['oil_spent'] for n in nations),
          'B_lost_to_upkeep':sum(n['B_lost_to_upkeep'] for n in nations),'political_penalty_end_P_le_30':sum(n['P_final']<=30 for n in nations),
          'free_basic_rate':sum(n['free_basics'] for n in nations)/max(1,sum(n['placements'] for n in nations)),
          'military_wins_by_policy':dict(collections.Counter(next(n['agent'] for n in nations if n['game_id']==m['game_id'] and n['nation']==m['winner']) for m in matches if m['status']=='MILITARY'))}
def write_csv(path,rows):
 if rows:
  with open(path,'w',newline='',encoding='utf-8-sig') as f:
   w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,help='Separate output directory; never target historical S14 baseline');ap.add_argument('--count',type=int,default=120);args=ap.parse_args();out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
 mod=pathlib.Path(__import__('S13B_COMPLETE_RULE_ENGINE').__file__);engsha=sha(mod.read_bytes());agentsha=sha(pathlib.Path(__import__('S14_AGENTS').__file__).read_bytes());
 matches=[];nations=[];start=time.perf_counter()
 with gzip.open(out/'S14_RNGFIX_EVENT_REPLAYS.jsonl.gz','wt',encoding='utf-8') as fe,gzip.open(out/'S14_RNGFIX_AGENT_DECISIONS.jsonl.gz','wt',encoding='utf-8') as fd:
  for i in range(args.count):
   row,ns,events,decisions=run_one(i,engsha,agentsha);matches.append(row);nations+=ns
   for e in events:fe.write(j(e)+'\n')
   for d in decisions:fd.write(j(d)+'\n')
   if i<4 or (i+1)%20==0:print('game',i+1,row['status'],'round',row['end_round'],'winner',row['winner'],'events',row['events'],flush=True)
 write_csv(out/'S14_RNGFIX_MATCH_RESULTS.csv',matches);write_csv(out/'S14_RNGFIX_NATION_RESULTS.csv',nations)
 metrics=aggregate(matches,nations);metrics['elapsed_wall_s']=round(time.perf_counter()-start,3);metrics['agent_sha256']=agentsha;metrics['engine_sha256']=engsha;metrics['profile']=TRIAL_PROFILE
 (out/'S14_RNGFIX_AGGREGATE_METRICS.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:metrics[k] for k in ('attempted_games','completed_games','status','unique_matchups','unique_draft_orders','elapsed_wall_s')},ensure_ascii=False))
if __name__=='__main__':main()
