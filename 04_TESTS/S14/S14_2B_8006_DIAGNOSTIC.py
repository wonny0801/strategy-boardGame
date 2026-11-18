#!/usr/bin/env python3
"""Forensic reproduction of original index 8006; no engine or state injection."""
import json, pathlib
import S14_SIMULATION_RUNNER as runner
import S14_AGENTS as candidate
import S14_2_AGENTS as exploratory
from S14_2_COMBINED_COMPETITION import mapping_for

OUTPUT=pathlib.Path('/tmp/s14-2b-8006');OUTPUT.mkdir(parents=True,exist_ok=True)
original=runner.S14Game
sink=[]
def small(game):
    return {'ended':game.ended,'round':game.r,'phase':game.phase,
            'current':game.current(),'turn_phase':getattr(game,'turn_phase',None),
            'pending':getattr(game,'_pending_action',None),
            'actor':getattr(game,'_actor',None),'turn_i':game.turn_i,
            'order':list(game.order),
            'workers':{n:{'workers':p.workers,'temp':p.temp,'placements':p.placements}
                       for n,p in game.players.items()},
            'legal_current':game.observe(game.current())['legal_actions'] if game.current() else []}
class TracedGame(original):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        global current_game
        current_game=self
    def purchase(self,n,count=1,boundary=None):
        before=small(self);result=super().purchase(n,count,boundary)
        sink.append({'action':'purchase','player':n,'requested':count,'accepted':result,
                     'before':before,'after':small(self),
                     'last_event':self.events[-1]['action'] if self.events else None})
        return result
    def approve(self,n,action,boundary=None):
        before=small(self);result=super().approve(n,action,boundary)
        sink.append({'action':'approve','player':n,'special':action,'accepted':result,
                     'before':before,'after':small(self),
                     'last_event':self.events[-1]['action'] if self.events else None})
        return result
runner.S14Game=TracedGame
class Capture:
    def select(self,obs):
        if not obs['legal_actions']:
            last=current_game.events[-1] if current_game.events else None
            sink.append({'action':'EMPTY_LEGAL_SELECT','observation':obs,
                         'game':small(current_game),
                         'last_event':last,
                         'last_events':current_game.events[-5:]})
        return super().select(obs)
class Candidate(Capture,candidate.Agent):pass
class Explorer(Capture,exploratory.Agent):pass
for arm,cls in (('candidate',Candidate),('exploratory',Explorer)):
    sink.clear()
    i=8006
    mapping=mapping_for((i-8000)%32)
    if arm=='candidate':mapping={n:'market' if x.startswith('hybrid') else x for n,x in mapping.items()}
    m,ns,ev,dec=runner.run_one(i,'diagnostic-engine','diagnostic-agent',
         profile='S14.2-B-8006-unmodified',agent_class=cls,
         mapping_override=mapping,fixed_orders=True)
    empty=[x for x in sink if x['action']=='EMPTY_LEGAL_SELECT']
    report={'index':i,'seed':m['seed'],'arm':arm,'status':m['status'],
        'errors':m['errors'],'mapping':mapping,'event_count':len(ev),
        'last_valid_event':ev[-1] if ev else None,'empty_select':empty,
        'boundary_transitions':sink[-12:]}
    (OUTPUT/(arm+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({'arm':arm,'status':m['status'],'seed':m['seed'],
       'last_event':ev[-1]['action'] if ev else None,
       'empty_select_count':len(empty),
       'empty_game_state':empty[-1]['game'] if empty else None,
       'last_transitions':[{'action':x['action'],'last_event':x.get('last_event'),
            'ended_after':x.get('after',{}).get('ended')} for x in sink[-6:]]},ensure_ascii=False),flush=True)
    assert m['status']=='FAIL' and len(empty)==1,'historic 8006 reproduced unexpectedly differently'
print('HISTORICAL_FAILURE_REPRODUCED')
