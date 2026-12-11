using System.Linq;
using StrategyBoardGame.Domain;
using UnityEngine;

namespace StrategyBoardGame.Infrastructure
{
    [CreateAssetMenu(menuName = "Strategy Board Game/Rules/Technology")]
    public sealed class TechnologyDefinition : ScriptableObject
    {
        [SerializeField, Tooltip("Stable ID from the approved rulebook.")] private string id;
        [SerializeField, Tooltip("Display metadata excluded from the rule set hash.")] private string displayName;
        [SerializeField] private int tier;
        [SerializeField, Tooltip("Effects in execution order.")] private EffectData[] effects;

        internal string Id => id;
        internal string DisplayName => displayName;

        internal TechnologyRule ToRule() => new TechnologyRule(id, tier, effects?.Select(effect => effect.ToRule()));
    }
}
