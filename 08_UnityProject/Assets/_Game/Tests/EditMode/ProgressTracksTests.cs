using System;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Application;
using StrategyBoardGame.Presentation;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class ProgressTracksTests
    {
        [Test]
        public void SavedCellsShowRewardPositionsAndEverySeatAtItsProgressPosition()
        {
            var scene = EditorSceneManager.OpenScene("Assets/_Game/Scenes/Game.unity", OpenSceneMode.Additive);
            try
            {
                var tracks = scene.GetRootGameObjects()
                    .SelectMany(root => root.GetComponentsInChildren<ProgressTracks>(true)).Single();
                var rules = InitialStateTests.Rules;
                tracks.Initialize(rules);
                var binding = new SerializedObject(tracks);
                var research = binding.FindProperty("research");
                var industry = binding.FindProperty("industry");
                CheckRange(research, rules.Bounds.MinimumResearch, rules.Bounds.MaximumResearch);
                CheckRange(industry, rules.Bounds.MinimumIndustry, rules.Bounds.MaximumIndustry);
                var markers = Enumerable.Range(0, research.arraySize)
                    .Where(i => Label(research.GetArrayElementAtIndex(i), "reward").gameObject.activeSelf)
                    .Select(i => research.GetArrayElementAtIndex(i).FindPropertyRelative("position").intValue);
                Assert.That(markers, Is.EquivalentTo(rules.ResearchRewards.Select(reward => reward.Position)));
                foreach (var reward in rules.ResearchRewards.Where(reward => reward.Effect.Kind is
                    StrategyBoardGame.Domain.EffectKind.ChooseTechnology or StrategyBoardGame.Domain.EffectKind.AcquireFinalTechnology))
                    Assert.That(new SerializedObject(Label(research.GetArrayElementAtIndex(reward.Position), "reward"))
                        .FindProperty("m_text").stringValue, Is.EqualTo($"기술 {reward.Effect.Amount}"));

                string allSeats = SeatIcons(InitialStateTests.Seats);
                var session = TransactionTests.Ready(rules);
                tracks.Render(session.Public);
                Assert.That(Occupants(research, rules.Starting.Research), Is.EqualTo(allSeats));
                Assert.That(Occupants(industry, rules.Starting.Industry), Is.EqualTo(allSeats));

                var port = TransactionTests.Actor(session);
                string actor = port.Active.Preview.Actor;
                Assert.That(TransactionTests.Send(port, Move.Place, target: "R01"), Is.Null);
                int position = TransactionTests.Self(port).Research;
                Assert.That(position, Is.GreaterThan(rules.Starting.Research));
                tracks.Render(port.Active.Preview);
                Assert.That(Occupants(research, position), Is.EqualTo(SeatIcons(actor)));
                Assert.That(Occupants(research, rules.Starting.Research),
                    Is.EqualTo(SeatIcons(InitialStateTests.Seats.Where(seat => seat != actor).ToArray())));
                Assert.That(Occupants(industry, rules.Starting.Industry), Is.EqualTo(allSeats));

                tracks.Render(session.Public);
                Assert.That(Occupants(research, position), Is.Empty);
                Assert.That(Occupants(research, rules.Starting.Research), Is.EqualTo(allSeats));
            }
            finally
            {
                EditorSceneManager.CloseScene(scene, true);
            }
        }

        private static string SeatIcons(params string[] seats)
            => string.Concat(seats.Select(id => $"<sprite name=\"icon_nation_{id.ToLowerInvariant()}\">"));

        private static void CheckRange(SerializedProperty cells, int minimum, int maximum)
        {
            Assert.That(cells.arraySize, Is.EqualTo(maximum - minimum + 1));
            for (int i = 0; i < cells.arraySize; i++)
            {
                var cell = cells.GetArrayElementAtIndex(i);
                Assert.That(cell.FindPropertyRelative("position").intValue, Is.EqualTo(minimum + i));
                var savedCell = Label(cell, "occupants").transform.parent;
                Assert.That(savedCell, Is.TypeOf<RectTransform>());
                Assert.That(savedCell.GetComponent("Image"), Is.Not.Null);
            }
        }

        private static Component Label(SerializedProperty cell, string field)
            => (Component)cell.FindPropertyRelative(field).objectReferenceValue;

        private static string Occupants(SerializedProperty cells, int position)
        {
            var cell = Enumerable.Range(0, cells.arraySize).Select(cells.GetArrayElementAtIndex)
                .Single(candidate => candidate.FindPropertyRelative("position").intValue == position);
            return new SerializedObject(Label(cell, "occupants")).FindProperty("m_text").stringValue;
        }
    }
}
