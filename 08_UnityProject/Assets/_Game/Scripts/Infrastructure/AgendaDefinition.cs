using System.Linq;
using StrategyBoardGame.Domain;
using UnityEngine;

namespace StrategyBoardGame.Infrastructure
{
    [CreateAssetMenu(menuName = "Strategy Board Game/Rules/Agenda")]
    public sealed class AgendaDefinition : ScriptableObject
    {
        [SerializeField, Tooltip("Stable ID from the approved rulebook.")] private string id;
        [SerializeField, Tooltip("Display metadata excluded from the rule set hash.")] private string displayName;
        [SerializeField] private EffectData[] yesEffects;
        [SerializeField] private EffectData[] noEffects;

        internal string Id => id;
        internal string DisplayName => displayName;

        internal AgendaRule ToRule() => new AgendaRule(id, yesEffects?.Select(effect => effect.ToRule()), noEffects?.Select(effect => effect.ToRule()));
    }
}
