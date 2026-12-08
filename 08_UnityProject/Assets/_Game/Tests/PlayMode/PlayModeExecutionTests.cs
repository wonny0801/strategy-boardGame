using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

namespace StrategyBoardGame.Tests.PlayMode
{
    public sealed class PlayModeExecutionTests
    {
        [UnityTest]
        public IEnumerator UnityAdvancesAFrameInPlayMode()
        {
            Assert.That(UnityEngine.Application.isPlaying, Is.True);
            int firstFrame = Time.frameCount;
            yield return null;
            Assert.That(Time.frameCount, Is.GreaterThan(firstFrame));
        }
    }
}
