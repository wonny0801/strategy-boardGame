using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.Compilation;
using UnityEngine;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class AssemblyBoundaryTests
    {
        private const string Prefix = "StrategyBoardGame.";

        // Dependencies precede their consumers in the approved graph.
        private static readonly (string Name, bool Pure, bool EditorOnly, string[] References)[] Layers =
        {
            ("Domain", true, false, Array.Empty<string>()),
            ("Application", true, false, new[] { "Domain" }),
            ("AI", true, false, new[] { "Application", "Domain" }),
            ("Presentation", false, false, new[] { "Application", "Domain" }),
            ("Infrastructure", false, false, new[] { "Application", "Domain" }),
            ("Composition", false, false, new[] { "Domain", "Application", "AI", "Presentation", "Infrastructure" }),
            ("Editor", false, true, new[] { "Domain", "Application", "Presentation", "Infrastructure" }),
            ("Tests.EditMode", false, true, new[] { "Domain", "Application", "AI", "Presentation", "Infrastructure", "Composition" }),
            ("Tests.PlayMode", false, false, new[] { "Domain", "Application", "AI", "Presentation", "Infrastructure", "Composition" }),
        };

        [Test]
        public void EditorGraphCompilesTheApprovedAssembliesWithoutCycles()
        {
            var graph = ProjectGraph(AssembliesType.Editor);
            CollectionAssert.AreEquivalent(Layers.Select(layer => Prefix + layer.Name), graph.Keys);

            var verified = new HashSet<string>(StringComparer.Ordinal);
            foreach (var layer in Layers)
            {
                string name = Prefix + layer.Name;
                var assembly = graph[name];
                var references = CheckReferences(assembly, layer.References, layer.Pure);
                Assert.That(references.All(verified.Contains), Is.True, name + " has a forward reference");
                verified.Add(name);

                Assert.That(File.Exists(assembly.outputPath), Is.True, assembly.outputPath);
                Assert.That((assembly.flags & AssemblyFlags.EditorAssembly) != 0, Is.EqualTo(layer.EditorOnly), name);
                CheckDefinition(name, layer.Pure);
                TestContext.WriteLine($"{name} -> [{string.Join(", ", references)}], EditorOnly={layer.EditorOnly}, Pure={layer.Pure}");
            }
        }

        [Test]
        public void StandardPlayerGraphContainsOnlyTheSixRuntimeAssemblies()
        {
            var graph = ProjectGraph(AssembliesType.PlayerWithoutTestAssemblies);
            var runtime = Layers.Where(layer => !layer.EditorOnly && !layer.Name.StartsWith("Tests.", StringComparison.Ordinal));
            CollectionAssert.AreEquivalent(runtime.Select(layer => Prefix + layer.Name), graph.Keys);
            foreach (var layer in runtime)
            {
                string name = Prefix + layer.Name;
                var references = CheckReferences(graph[name], layer.References, layer.Pure);
                TestContext.WriteLine($"{name} -> [{string.Join(", ", references)}]");
            }
        }

        private static Dictionary<string, Assembly> ProjectGraph(AssembliesType type)
        {
            return CompilationPipeline.GetAssemblies(type)
                .Where(assembly => assembly.name.StartsWith(Prefix, StringComparison.Ordinal))
                .ToDictionary(assembly => assembly.name, StringComparer.Ordinal);
        }

        private static string[] CheckReferences(Assembly assembly, string[] expected, bool pure)
        {
            string[] references = assembly.assemblyReferences.Select(reference => reference.name)
                .Where(name => name.StartsWith(Prefix, StringComparison.Ordinal)).ToArray();
            CollectionAssert.AreEquivalent(expected.Select(name => Prefix + name), references, assembly.name);
            if (pure)
            {
                Assert.That(assembly.allReferences.Select(Path.GetFileNameWithoutExtension)
                    .Where(name => name.StartsWith("UnityEngine", StringComparison.Ordinal) ||
                                   name.StartsWith("UnityEditor", StringComparison.Ordinal)), Is.Empty, assembly.name);
                var compiled = System.Reflection.Assembly.Load(assembly.name);
                Assert.That(compiled.GetReferencedAssemblies().Where(reference =>
                    reference.Name.StartsWith("Unity", StringComparison.Ordinal)), Is.Empty, assembly.name);
            }

            return references;
        }

        private static void CheckDefinition(string name, bool pure)
        {
            string path = CompilationPipeline.GetAssemblyDefinitionFilePathFromAssemblyName(name);
            var definition = JsonUtility.FromJson<Definition>(File.ReadAllText(path));
            Assert.That(definition.rootNamespace, Is.EqualTo(name));
            Assert.That(definition.autoReferenced, Is.False, name);
            Assert.That(definition.allowUnsafeCode, Is.False, name);
            Assert.That(definition.overrideReferences, Is.True, name);
            Assert.That(definition.noEngineReferences, Is.EqualTo(pure), name);
            foreach (string reference in definition.references)
            {
                Assert.That(reference, Does.StartWith("GUID:"), name);
                Assert.That(AssetDatabase.GUIDToAssetPath(reference.Substring(5)), Does.EndWith(".asmdef"), reference);
            }
        }

        [Serializable]
        private sealed class Definition
        {
            public string rootNamespace = string.Empty;
            public string[] references = Array.Empty<string>();
            public bool autoReferenced = true;
            public bool allowUnsafeCode = false;
            public bool overrideReferences = false;
            public bool noEngineReferences = false;
        }
    }
}
