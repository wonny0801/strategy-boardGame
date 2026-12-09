$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'TestResult.ps1')

$directory = Join-Path ([IO.Path]::GetTempPath()) ('Unity NUnit fixture ' + [guid]::NewGuid().ToString('N'))
[void][IO.Directory]::CreateDirectory($directory)
try {
    $passed = '<test-run testcasecount="1" total="1" passed="1" failed="0" skipped="0" inconclusive="0" result="Passed"><test-case fullname="Example.Pass" result="Passed" /></test-run>'
    $fixtures = @(
        @{ Name = 'success'; Xml = $passed; Exit = 0; Status = 'PASS' },
        @{ Name = 'zero'; Xml = '<test-run testcasecount="0" total="0" passed="0" failed="0" skipped="0" inconclusive="0" result="Passed"/>'; Exit = 0; Status = 'FAIL' },
        @{ Name = 'failure'; Xml = '<test-run testcasecount="1" total="1" passed="0" failed="1" skipped="0" inconclusive="0" result="Failed"><test-case fullname="Example.Fail" result="Failed"><failure><message>Expected 1, observed 0.</message></failure></test-case></test-run>'; Exit = 2; Status = 'FAIL' },
        @{ Name = 'skip'; Xml = '<test-run testcasecount="2" total="2" passed="1" failed="0" skipped="1" inconclusive="0" result="Passed"/>'; Exit = 0; Status = 'FAIL' },
        @{ Name = 'incomplete'; Xml = '<test-run testcasecount="2" total="2" passed="1" failed="0" skipped="0" inconclusive="1" result="Passed"/>'; Exit = 0; Status = 'FAIL' },
        @{ Name = 'malformed'; Xml = '<test-run'; Exit = 0; Status = 'FAIL' },
        @{ Name = 'missing'; Xml = $null; Exit = 0; Status = 'FAIL' },
        @{ Name = 'nonzero'; Xml = $passed; Exit = 1; Status = 'FAIL' },
        @{ Name = 'inconsistent'; Xml = $passed.Replace('passed="1"', 'passed="2"'); Exit = 0; Status = 'FAIL' },
        @{ Name = 'dtd'; Xml = '<!DOCTYPE test-run [<!ENTITY sample "data">]>' + $passed; Exit = 0; Status = 'FAIL' }
    )

    foreach ($fixture in $fixtures) {
        $path = Join-Path $directory ($fixture.Name + '.xml')
        if ($null -ne $fixture.Xml) { [IO.File]::WriteAllText($path, $fixture.Xml) }
        $result = Read-UnityTestResult -Path $path -ExitCode $fixture.Exit
        if ($result.Status -ne $fixture.Status) { throw "Unexpected status for $($fixture.Name): $($result.Status)." }
        if ($fixture.Name -eq 'failure' -and ($result.Failed -ne 1 -or
            $result.FailedTests[0].Name -ne 'Example.Fail' -or
            $result.FailedTests[0].Message -ne 'Expected 1, observed 0.')) {
            throw 'Failure counts and diagnostics do not match the fixture.'
        }
        if ($fixture.Name -eq 'incomplete' -and $result.Incomplete -ne 1) {
            throw 'Incomplete count does not match the fixture.'
        }
    }

    Write-Output "Test result parser PASS ($($fixtures.Count)/$($fixtures.Count) fixtures)."
}
finally {
    foreach ($file in Get-ChildItem -LiteralPath $directory -File) {
        Remove-Item -LiteralPath $file.FullName
    }
    Remove-Item -LiteralPath $directory
}
