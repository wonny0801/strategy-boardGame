[CmdletBinding()]
param(
    [ValidateSet('Quick', 'Regression')][string]$Mode = 'Quick',
    [ValidateSet('EditMode', 'PlayMode')][string]$Platform = 'EditMode',
    [ValidateNotNullOrEmpty()][string]$TestFilter,
    [ValidateNotNullOrEmpty()][string]$ProjectPath = (Join-Path $PSScriptRoot '../..'),
    [ValidateNotNullOrEmpty()][string]$UnityPath = (Join-Path $env:ProgramFiles 'Unity/Hub/Editor/6000.7.0f1/Editor/Unity.exe'),
    [ValidateRange(1, 240)][int]$TimeoutMinutes = 45
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'TestResult.ps1')

function Quote-WindowsArgument([string]$Value) {
    # Start-Process takes a single Windows command line. Preserve quotes and trailing slashes.
    '"' + [regex]::Replace($Value, '(\\*)("|$)', {
        param($Match)
        $slashes = $Match.Groups[1].Value
        if ($Match.Groups[2].Value -eq '"') { return $slashes + $slashes + '\"' }
        return $slashes + $slashes
    }) + '"'
}

function Quote-PowerShellArgument([string]$Value) {
    "'" + $Value.Replace("'", "''") + "'"
}

function Get-GitState([string]$Project) {
    $state = [ordered]@{ Head = $null; Dirty = $null }
    $git = Get-Command git -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (!$git) { return [pscustomobject]$state }
    # Git is optional, including when running in an exported project.
    $ErrorActionPreference = 'Continue'
    $head = & $git.Source -C $Project rev-parse --verify HEAD 2>$null
    if ($LASTEXITCODE -ne 0) { return [pscustomobject]$state }
    $state.Head = [string]$head
    $status = @(& $git.Source -C $Project status --porcelain --untracked-files=normal 2>$null)
    if ($LASTEXITCODE -eq 0) { $state.Dirty = $status.Count -ne 0 }
    return [pscustomobject]$state
}

$approvedVersion = '6000.7.0f1'
if ($Mode -eq 'Regression' -and ($PSBoundParameters.ContainsKey('Platform') -or $PSBoundParameters.ContainsKey('TestFilter'))) {
    throw 'Regression runs both complete platforms. Use Platform and TestFilter with Quick.'
}
if ($TestFilter -match '[\x00-\x1f]') { throw 'TestFilter must fit on one line.' }

$projectItem = Get-Item -LiteralPath $ProjectPath
if (!$projectItem.PSIsContainer) { throw 'ProjectPath must be a Unity project directory.' }
$project = $projectItem.FullName
$versionPath = Join-Path $project 'ProjectSettings/ProjectVersion.txt'
if (!(Test-Path -LiteralPath $versionPath -PathType Leaf)) { throw "Missing Unity project version file: $versionPath" }

$started = [DateTimeOffset]::UtcNow
$runName = '{0}-{1}-{2}' -f $started.ToString('yyyyMMddTHHmmssfffZ'), $Mode.ToLowerInvariant(), [guid]::NewGuid().ToString('N')
$resultPath = Join-Path (Join-Path $project 'TestResults') $runName
[void][IO.Directory]::CreateDirectory($resultPath)
$summaryPath = Join-Path $resultPath 'summary.json'
$summary = [ordered]@{
    StartedUtc = $started.ToString('o')
    FinishedUtc = $null
    Mode = $Mode
    Project = $project
    Unity = $UnityPath
    RequiredVersion = $approvedVersion
    ProjectVersion = $null
    EditorVersion = $null
    Git = Get-GitState $project
    Status = 'FAIL'
    Error = $null
    Runs = @()
}

try {
    $version = Select-String -LiteralPath $versionPath -Pattern '^m_EditorVersion:\s*(\S+)\s*$'
    if ($version) { $summary.ProjectVersion = $version.Matches[0].Groups[1].Value }
    if ($summary.ProjectVersion -cne $approvedVersion) {
        throw "Project requires '$($summary.ProjectVersion)'. Approved version is $approvedVersion."
    }
    $editor = Get-Item -LiteralPath $UnityPath
    if ($editor.PSIsContainer -or $editor.Name -ine 'Unity.exe') { throw 'UnityPath must point to Unity.exe.' }
    $summary.Unity = $editor.FullName
    $summary.EditorVersion = ($editor.VersionInfo.ProductVersion -split '[_\s+]')[0]
    if ($summary.EditorVersion -cne $approvedVersion) {
        throw "Editor version '$($summary.EditorVersion)' does not match $approvedVersion."
    }
    if (Test-Path -LiteralPath (Join-Path $project 'Temp/UnityLockfile')) {
        throw 'The project has a Unity lock. Save your work, close Unity for this project, and retry.'
    }

    $platforms = if ($Mode -eq 'Regression') { @('EditMode', 'PlayMode') } else { @($Platform) }
    foreach ($suite in $platforms) {
        $xml = Join-Path $resultPath "$suite.xml"
        $log = Join-Path $resultPath "$suite.log"
        $editorArguments = @('-batchmode', '-nographics', '-projectPath', $project,
            '-runTests', '-testPlatform', $suite, '-testResults', $xml, '-logFile', $log)
        if ($TestFilter) { $editorArguments += @('-testFilter', $TestFilter) }
        $command = '& ' + (Quote-PowerShellArgument $editor.FullName) + ' ' +
            (($editorArguments | ForEach-Object { Quote-PowerShellArgument $_ }) -join ' ')
        $line = ($editorArguments | ForEach-Object { Quote-WindowsArgument $_ }) -join ' '
        $run = [ordered]@{
            Platform = $suite
            TestFilter = $TestFilter
            Command = $command
            Xml = $xml
            Log = $log
            Result = $null
        }
        $summary.Runs += $run
        $process = $null
        $processError = $null
        $exitCode = $null
        try {
            $process = Start-Process -FilePath $editor.FullName -ArgumentList $line -WindowStyle Hidden -PassThru
            if (!$process.WaitForExit($TimeoutMinutes * 60000)) {
                $processError = "Timed out after $TimeoutMinutes minute(s)."
                if (!$process.HasExited) {
                    $process.Kill()
                    [void]$process.WaitForExit(10000)
                }
            }
            if ($process.HasExited) { $exitCode = $process.ExitCode }
        }
        catch {
            $processError = $_.Exception.Message
        }
        finally {
            if ($process) { $process.Dispose() }
        }

        $run.Result = Read-UnityTestResult -Path $xml -ExitCode $exitCode
        if ($processError) {
            $run.Result.Status = 'FAIL'
            $run.Result.Errors += $processError
        }
        $result = $run.Result
        Write-Output ("{0} {1} | executed {2}, passed {3}, failed {4}, skipped {5}, incomplete {6}, exit {7}" -f
            $suite, $result.Status, $result.Executed, $result.Passed, $result.Failed, $result.Skipped,
            $result.Incomplete, $result.ExitCode)
        if ($result.Status -ne 'PASS') {
            $result.Errors | ForEach-Object { Write-Output "  $_" }
            $result.FailedTests | ForEach-Object { Write-Output "  $($_.Name): $($_.Message)" }
            Write-Output "  Editor log: $log"
        }
    }

    if ($summary.Runs.Count -gt 0 -and @($summary.Runs | Where-Object { $_.Result.Status -ne 'PASS' }).Count -eq 0) {
        $summary.Status = 'PASS'
    }
}
catch {
    $summary.Error = $_.Exception.Message
    Write-Output "FAIL | $($summary.Error)"
}
finally {
    $summary.FinishedUtc = [DateTimeOffset]::UtcNow.ToString('o')
    $summary | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $summaryPath -Encoding UTF8
    Write-Output "Summary: $summaryPath"
}

if ($summary.Status -eq 'PASS') { exit 0 }
exit 1
