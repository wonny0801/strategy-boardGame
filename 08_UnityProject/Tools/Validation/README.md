# Local Unity test runner

From a PowerShell prompt at the repository root:

```powershell
& ./08_UnityProject/Tools/Validation/Invoke-UnityTests.ps1 -Mode Quick -Platform EditMode -TestFilter ProgressTracksTests
& ./08_UnityProject/Tools/Validation/Invoke-UnityTests.ps1 -Mode Regression
```

Quick accepts EditMode or PlayMode and an optional Unity test filter. Regression runs the complete EditMode and PlayMode suites in sequence. Each run has a 45-minute timeout per platform. Use `-TimeoutMinutes` to change it.

The default project is the Unity project containing the script. Use `-ProjectPath` to override the project path and `-UnityPath` for an alternate Unity.exe location. Both paths accept spaces and Korean characters. The project and Editor must use 6000.7.0f1. Run validation in the shared GitHub clone. If this project is open in Unity, save your work and close the Editor before running the script. Ask the user for approval before creating a separate worktree or project copy.

Each invocation writes `summary.json`, the Unity logs, and the new NUnit XML files to its own directory under the project's ignored `TestResults`. The summary records the repro commands, Git HEAD and worktree status when available, platform results, and process exit codes. On failure, use the failed test and message in the summary to find the corresponding XML and Editor log. The runner exits with 0 only when all requested platforms pass.

Run the isolated XML fixture checks with `& ./08_UnityProject/Tools/Validation/Test-ResultParser.ps1`.
