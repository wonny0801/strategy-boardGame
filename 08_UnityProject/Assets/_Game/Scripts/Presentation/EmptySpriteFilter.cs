using UnityEngine;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    // Keep the slot editable and active without drawing Image's default white quad.
    [RequireComponent(typeof(Image))]
    public sealed class EmptySpriteFilter : BaseMeshEffect
    {
        public override void ModifyMesh(VertexHelper vertices)
        {
            if (IsActive() && ((Image)graphic).overrideSprite == null)
                vertices.Clear();
        }
    }
}
