using System.Linq;
using StrategyBoardGame.Domain;
using UnityEngine;

namespace StrategyBoardGame.Infrastructure
{
    [CreateAssetMenu(menuName = "Strategy Board Game/Rules/Action")]
    public sealed class ActionDefinition : ScriptableObject
    {
        [SerializeField, Tooltip("Stable ID from the approved rulebook.")] private string id;
        [SerializeField, Tooltip("Display metadata excluded from the rule set hash.")] private string displayName;
        [SerializeField, Tooltip("Workers placed to use or reserve this slot.")] private int workers;
        [SerializeField] private CostData placementCost;
        [SerializeField] private Occupancy occupancy;
        [SerializeField, Tooltip("Effects in execution order.")] private EffectData[] effects;
        [SerializeField] private SpecialRuleData special;

        internal string Id => id;
        internal string DisplayName => displayName;

        internal ActionRule ToRule() => new ActionRule(id, workers, placementCost.ToRule(), occupancy, effects?.Select(effect => effect.ToRule()), special.ToRule());
    }
}
