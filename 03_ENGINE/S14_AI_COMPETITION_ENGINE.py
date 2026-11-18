"""S14 isolated game adapter. Original S13B engine imported unmodified from staging.
Only bug-guard added: illegal placement must not retain _actor, and tech selection
invalidity is rejected before placement. No approved numeric changes.
"""
import copy
from S13B_COMPLETE_RULE_ENGINE import S13Game, Illegal, Blocked, NAMES, GENERAL, BASICS, TECH, THRESHOLDS

PROFILE='S13B-ENGINE-TRIAL-v0.2 | S14-AI-BASELINE-v0.1'
class S14Game(S13Game):
    def observe(self, actor):
        """Explicit public/read-only observation; never returns mutable Player objects."""
        if actor not in NAMES: raise Illegal('unknown player')
        s=self.snap()
        return copy.deepcopy({'round':s['round'],'phase':s['phase'],'turn':s['turn'],
            'turn_phase':s['turn_phase'],'players':s['players'],'occupied':s['occupied'],
            'closed':s['closed'],'tech_owners':s['tech_owners'], 'tx_owner':s['tx_owner'],
            'market_owner':s['market_owner'], 'U':s['U'], 'U_created':s['U_created'],
            'U_paid':s['U_paid'],'U_destroyed':s['U_destroyed'],
            'legal_actions':self.legal_actions(actor) if self.current()==actor and self.turn_phase=='ACTION_BEFORE' else [],
            'actor':actor, 'order':list(self.order), 'ended':self.ended})

    def legal_actions(self,n):
        # Base engine SPECIALS is a set; iteration order varies with PYTHONHASHSEED.
        # Sorting produces stable decision candidate order without changing legality.
        return sorted(super().legal_actions(n))

    def place(self,n,action,tech_choices=None,boundary_hook=None):
        self.require_turn(n)
        if action not in self.legal_actions(n):
            # Unlike S13B: never set _actor on illegal requests.
            return False
        # Choice validity in upcoming stage: detect obvious stale/alien picks before costs.
        for tier,cid in (tech_choices or {}).items():
            if tier not in TECH or cid not in [card[0] for card in TECH[tier]]:return False
            if cid in self.tech_owners:return False
        old_actor=self._actor
        try:result=super().place(n,action,tech_choices=tech_choices,boundary_hook=boundary_hook)
        except (Illegal,Blocked):
            # fail closed; runner marks affected match BLOCKED instead of treating it as completed
            self._actor=old_actor
            raise
        if result is not True:self._actor=old_actor
        return result
