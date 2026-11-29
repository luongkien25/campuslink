# Short entry point. Forward named and positional parameters to the shared script.
param(
    [Parameter(Position = 0)][string]$Action = 'help',
    [Parameter(Position = 1)][string]$Arg1 = '',
    [Parameter(Position = 2)][int]$Arg2 = 90,
    [string]$Domain,
    [string]$RepoRoot
)

& (Join-Path $PSScriptRoot 'demo-laptop.ps1') @PSBoundParameters
exit $LASTEXITCODE
