using UnityEngine;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    [RequireComponent(typeof(Image))]
    public sealed class MenuShade : BaseMeshEffect
    {
        public override void ModifyMesh(VertexHelper vertices)
        {
            if (!IsActive()) return;
            var rect = graphic.GetPixelAdjustedRect();
            var vertex = new UIVertex();
            for (int i = 0; i < vertices.currentVertCount; i++)
            {
                vertices.PopulateUIVertex(ref vertex, i);
                float t = Mathf.InverseLerp(rect.xMin, rect.xMax, vertex.position.x);
                vertex.color.a = (byte)(vertex.color.a * (1f - t));
                vertices.SetUIVertex(vertex, i);
            }
        }
    }
}
