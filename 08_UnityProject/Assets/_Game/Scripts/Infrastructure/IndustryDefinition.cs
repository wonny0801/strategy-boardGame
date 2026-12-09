using System.Linq;
using StrategyBoardGame.Domain;
using UnityEngine;

namespace StrategyBoardGame.Infrastructure
{
    [CreateAssetMenu(menuName = "Strategy Board Game/Rules/Industry")]
    public sealed class IndustryDefinition : ScriptableObject
    {
        [SerializeField] private int stage;
        [SerializeField] private CostData cost;
        [SerializeField, Tooltip("Effects in execution order.")] private EffectData[] rewards;

        internal IndustryRule ToRule() => new IndustryRule(stage, cost.ToRule(), rewards?.Select(effect => effect.ToRule()));
    }
}
