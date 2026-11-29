$ErrorActionPreference = 'Stop'
$scriptPath = Join-Path $PSScriptRoot '../../ops/demo/demo-laptop.ps1'
$shortPath = Join-Path $PSScriptRoot '../../ops/demo/demo.ps1'
$tempBase = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
$tempRoot = Join-Path $tempBase ('campus-demo-' + [guid]::NewGuid())
$global:demoResponses = @()
$global:demoCodes = @()
$global:demoDelayMs = 0
function global:curl.exe {
    $global:demoCurlArgs = @($args)
    $response = $global:demoResponses[0]
    $global:demoResponses = @($global:demoResponses | Select-Object -Skip 1)
    $global:LASTEXITCODE = $global:demoCodes[0]
    $global:demoCodes = @($global:demoCodes | Select-Object -Skip 1)
    if ($global:demoDelayMs -gt 0) {
        $timeoutIndex = [Array]::IndexOf($global:demoCurlArgs, '--max-time')
        $timeoutMs = [double]::Parse($global:demoCurlArgs[$timeoutIndex + 1], [Globalization.CultureInfo]::InvariantCulture) * 1000
        Start-Sleep -Milliseconds ([int][Math]::Min($global:demoDelayMs, $timeoutMs))
        if ($global:demoDelayMs -gt $timeoutMs) { $global:LASTEXITCODE = 28 }
    }
    return $response
}
function Assert([bool]$Condition, [string]$Message) {
    if (-not $Condition) { throw $Message }
}
try {
    # -File evaluates parameter defaults differently from invocation with & in Windows PowerShell 5.1.
    # Exercise the documented entry point in a new process, without any network calls.
    $powershellPath = Join-Path $PSHOME 'powershell.exe'
    $output = & $powershellPath -NoProfile -ExecutionPolicy Bypass -File $scriptPath help 2>&1 | Out-String
    Assert ($LASTEXITCODE -eq 0 -and $output.Contains('Usage:')) 'help must work via powershell.exe -File without RepoRoot'
    $output = & $powershellPath -NoProfile -ExecutionPolicy Bypass -File $scriptPath hm8 2>&1 | Out-String
    $expectedCost = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../evidence/cost.csv'))
    Assert ($LASTEXITCODE -eq 0 -and $output.Contains($expectedCost)) 'hm8 via -File must resolve the default repo from the script location'
    $output = & $powershellPath -NoProfile -ExecutionPolicy Bypass -File $shortPath help 2>&1 | Out-String
    Assert ($LASTEXITCODE -eq 0 -and $output.Contains('demo.ps1 web')) 'short entry point must show readable commands via -File'

    New-Item -ItemType Directory -Path (Join-Path $tempRoot 'evidence/G0') -Force | Out-Null
    Set-Content -LiteralPath (Join-Path $tempRoot 'evidence/cost.csv') -Value 'date,cost' -Encoding UTF8
    Set-Content -LiteralPath (Join-Path $tempRoot 'evidence/G0/20261127-budget.txt') -Value 'evidence' -Encoding UTF8

    $global:demoResponses = @('200', '200', '200'); $global:demoCodes = @(0, 0, 0)
    $output = & $scriptPath pre -Domain 'example.test' 6>&1 | Out-String
    Assert ($LASTEXITCODE -eq 0 -and $output.Contains('https://app.example.test/healthz')) 'pre should pass and use override domain'

    $global:demoResponses = @('200', '200', '302', '401'); $global:demoCodes = @(0, 0, 0, 0)
    $output = & $shortPath web demo-new -Domain 'example.test' 6>&1 | Out-String
    Assert ($LASTEXITCODE -eq 0 -and $output.Contains('https://s.example.test/demo-new')) 'short web command must forward slug and named domain'

    $global:demoResponses = @('200', '503', '200'); $global:demoCodes = @(0, 0, 0)
    $output = & $scriptPath pre 6>&1 | Out-String
    Assert ($LASTEXITCODE -eq 1 -and $output.Contains('FAIL')) 'pre must fail on status mismatch'

    $global:demoResponses = @('200', '200', '302', '401'); $global:demoCodes = @(0, 0, 7, 0)
    $output = & $scriptPath app demo 6>&1 | Out-String
    Assert ($LASTEXITCODE -eq 1 -and $output.Contains('curl_exit=7')) 'app must fail on curl error even with expected status'

    $global:demoResponses = @('HTTP=302 time=0s redirect=x'); $global:demoCodes = @(28)
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $output = & $shortPath watch demo 1 6>&1 | Out-String
    $timer.Stop()
    Assert ($LASTEXITCODE -eq 1 -and $output.Contains('FAIL') -and -not $output.Contains(' PASS ')) 'failover must not pass on curl error'
    Assert ($timer.Elapsed.TotalSeconds -lt 2.5 -and $output.Contains('Samples: 1')) 'failover must stop at the deadline and report sample count'
    $timeoutIndex = [Array]::IndexOf($global:demoCurlArgs, '--max-time')
    $timeout = [double]::Parse($global:demoCurlArgs[$timeoutIndex + 1], [Globalization.CultureInfo]::InvariantCulture)
    Assert ($timeoutIndex -ge 0 -and $timeout -gt 0 -and $timeout -le 1) 'curl timeout must fit remaining duration'

    # May chu khoe phan hoi 1.25s: khong tao timeout gia khi gan het gio.
    $global:demoResponses = @('HTTP=302 time=1.25s redirect=x', 'HTTP=302 time=1.25s redirect=x')
    $global:demoCodes = @(0, 0)
    $global:demoDelayMs = 1250
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $output = & $scriptPath failover demo 3 6>&1 | Out-String
    $timer.Stop()
    Assert ($LASTEXITCODE -eq 0 -and $output.Contains('Samples: 1') -and -not $output.Contains('curl_exit=28')) 'healthy RTT must not become a false timeout in the final partial window'
    Assert ($output.Contains('No new probe:') -and $global:demoResponses.Count -eq 1) 'partial final window must be reported without sending another request'
    Assert ($timer.Elapsed.TotalSeconds -lt 3.5) 'skipping a partial window must keep the observation deadline'

    # Loi that truoc moc dung van phai lam ca luot that bai.
    $global:demoResponses = @('HTTP=000 time=1.25s redirect=')
    $global:demoCodes = @(7)
    $output = & $scriptPath failover demo 6 6>&1 | Out-String
    Assert ($LASTEXITCODE -eq 1 -and $output.Contains('curl_exit=7') -and $output.Contains('No new probe:')) 'stopping before a partial window must retain earlier real failures'
    $timeoutIndex = [Array]::IndexOf($global:demoCurlArgs, '--max-time')
    Assert ($global:demoCurlArgs[$timeoutIndex + 1] -eq '4.000') 'normal observations must retain the full four-second request timeout'
    $global:demoDelayMs = 0

    $output = & $shortPath cost -RepoRoot $tempRoot 6>&1 | Out-String
    Assert ($output.Contains($tempRoot) -and $output.Contains('20261127-budget.txt') -and $output.Contains('date,cost')) 'hm8 must use provided repo root'
    Assert (-not $output.Contains('53,65') -and -not $output.Contains('93,96')) 'hm8 must not include old forecast or credit'
    Assert ($LASTEXITCODE -eq 0) 'hm8 success must reset previous exit code'
    Remove-Item -LiteralPath (Join-Path $tempRoot 'evidence/cost.csv')
    $oldPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $output = & $scriptPath hm8 -RepoRoot $tempRoot 2>&1 | Out-String
    $ErrorActionPreference = $oldPreference
    Assert ($LASTEXITCODE -eq 1 -and $output.Contains('Cost file not found')) 'missing cost must fail'
    Write-Host 'Offline demo laptop tests passed.'
} finally {
    Remove-Item function:global:curl.exe -ErrorAction SilentlyContinue
    if (Test-Path -LiteralPath $tempRoot) {
        $resolved = (Resolve-Path -LiteralPath $tempRoot).ProviderPath
        $prefix = $tempBase.TrimEnd([IO.Path]::DirectorySeparatorChar, [IO.Path]::AltDirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar
        if (-not $resolved.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { throw 'Unsafe temporary directory path.' }
        $items = @((Get-Item -LiteralPath $resolved -Force)) + @(Get-ChildItem -LiteralPath $resolved -Force -Recurse)
        if (@($items | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint }).Count -gt 0) { throw 'Temporary directory contains a reparse point.' }
        Remove-Item -LiteralPath $resolved -Recurse -Force
    }
}
