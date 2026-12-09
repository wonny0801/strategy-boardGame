function Read-UnityTestResult {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [AllowNull()][Nullable[int]]$ExitCode
    )

    $result = [ordered]@{
        Status = 'FAIL'
        Discovered = $null
        Total = $null
        Executed = $null
        Passed = $null
        Failed = $null
        Skipped = $null
        Incomplete = $null
        ExitCode = $ExitCode
        Errors = @()
        FailedTests = @()
    }

    if ($null -eq $ExitCode -or $ExitCode -ne 0) {
        $result.Errors += "Unity did not exit successfully (exit code: $ExitCode)."
    }
    if (!(Test-Path -LiteralPath $Path -PathType Leaf)) {
        $result.Errors += 'Unity did not produce a test XML file.'
        return [pscustomobject]$result
    }

    $reader = $null
    try {
        $settings = New-Object System.Xml.XmlReaderSettings
        $settings.DtdProcessing = [System.Xml.DtdProcessing]::Prohibit
        $settings.XmlResolver = $null
        $reader = [System.Xml.XmlReader]::Create($Path, $settings)
        $document = New-Object System.Xml.XmlDocument
        $document.XmlResolver = $null
        $document.Load($reader)
        $run = $document.DocumentElement
        if ($run.Name -cne 'test-run') { throw 'Expected an NUnit test-run element.' }

        $counts = @{}
        foreach ($key in 'testcasecount', 'total', 'passed', 'failed', 'skipped', 'inconclusive') {
            $number = 0
            if (![int]::TryParse($run.GetAttribute($key), [ref]$number) -or $number -lt 0) {
                throw "Missing or invalid NUnit count: $key."
            }
            $counts[$key] = [long]$number
        }
        $result.Discovered = $counts.testcasecount
        $result.Total = $counts.total
        $result.Passed = $counts.passed
        $result.Failed = $counts.failed
        $result.Skipped = $counts.skipped
        $result.Executed = $counts.passed + $counts.failed + $counts.inconclusive
        $accounted = $result.Executed + $counts.skipped
        $result.Incomplete = [Math]::Max(0, [Math]::Max($counts.total, $counts.testcasecount) -
            $counts.passed - $counts.failed - $counts.skipped)
        if ($accounted -gt $counts.total -or $counts.total -ne $counts.testcasecount) {
            $result.Errors += 'NUnit counts are inconsistent or discovery did not complete.'
        }
        if ($result.Executed -eq 0) { $result.Errors += 'No tests executed.' }
        if ($run.GetAttribute('result') -cne 'Passed' -or $result.Failed -gt 0 -or
            $result.Skipped -gt 0 -or $result.Incomplete -gt 0) {
            $result.Errors += 'NUnit did not report every test as passed.'
        }

        $cases = $run.SelectNodes('.//test-case')
        if ($result.Errors.Count -eq 0 -and ($cases.Count -ne $result.Passed -or
            $null -ne $run.SelectSingleNode('.//test-case[not(@result="Passed")]'))) {
            $result.Errors += 'NUnit individual test results do not agree with the passing totals.'
        }

        foreach ($test in ($run.SelectNodes('.//test-case[@result="Failed"]') | Select-Object -First 10)) {
            $messageNode = $test.SelectSingleNode('failure/message')
            $message = if ($messageNode) { ($messageNode.InnerText -replace '\s+', ' ').Trim() } else { '' }
            if ($message.Length -gt 300) { $message = $message.Substring(0, 300) + '...' }
            $name = $test.GetAttribute('fullname')
            if (!$name) { $name = $test.GetAttribute('name') }
            $result.FailedTests += [pscustomobject]@{ Name = $name; Message = $message }
        }
    }
    catch {
        $result.Errors += "Could not read test results: $($_.Exception.Message)"
    }
    finally {
        if ($reader) { $reader.Dispose() }
    }

    if ($result.Errors.Count -eq 0) { $result.Status = 'PASS' }
    return [pscustomobject]$result
}
