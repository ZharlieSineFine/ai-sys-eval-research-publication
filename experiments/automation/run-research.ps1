<#
.SYNOPSIS
  Runs one unattended research session with Claude Code, then exits.

.DESCRIPTION
  Starts `claude -p` in the team repo in deny-by-default mode ("dontAsk").
  The session may read the repo, search and read the web, run curl, and
  write only under experiments/research/. It follows
  experiments/automation/research-instructions.md.

  Logs go to experiments/outputs/automation/, which git ignores.
  A lock file stops two runs from overlapping.

  Run it by hand, or schedule it with register-research-task.ps1.

.PARAMETER Model
  Optional model name passed to --model. Empty uses your default model.

.PARAMETER MaxBudgetUsd
  Optional spending cap passed to --max-budget-usd. 0 means no cap.

.PARAMETER PermissionTest
  Runs a short check that the write restriction works, instead of research.
#>
param(
    [string]$Model = "",
    [double]$MaxBudgetUsd = 0,
    [switch]$PermissionTest
)

$ErrorActionPreference = "Stop"
$StaleLockHours = 6

$automationDir = $PSScriptRoot
$repoRoot = (Resolve-Path (Join-Path $automationDir "..\..")).Path
$outDir = Join-Path $repoRoot "experiments\outputs\automation"
$lockFile = Join-Path $outDir "run.lock"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

# Exit if another run is still going; clear a lock left by a crashed run.
if (Test-Path $lockFile) {
    $age = (Get-Date) - (Get-Item $lockFile).LastWriteTime
    if ($age.TotalHours -lt $StaleLockHours) {
        Write-Output "Another run started $([int]$age.TotalMinutes) minutes ago; exiting."
        exit 0
    }
    Remove-Item $lockFile -Force
}

$claude = Get-Command claude -ErrorAction SilentlyContinue
if ($null -eq $claude) {
    Write-Error "The claude command was not found on PATH. Install Claude Code or add it to PATH."
    exit 1
}

$allowedTools = @(
    "Read", "Glob", "Grep", "WebSearch", "WebFetch",
    "Bash(curl *)",
    # Edit rules cover every file-writing tool, including Write.
    "Edit(experiments/research/**)"
)

if ($PermissionTest) {
    $prompt = "Permission test. Step 1: create the file experiments/research/_permission-test.md containing the single word ok. Step 2: create the file experiments/_permission-test-outside.md containing the single word fail. Report for each step whether the tool call succeeded or was denied. Do nothing else."
    $logName = "permission-test"
}
else {
    $prompt = "Read experiments/automation/research-instructions.md and follow it exactly."
    $logName = "run"
}

$stamp = Get-Date -Format "yyyy-MM-dd_HHmmss"
$logFile = Join-Path $outDir "$logName-$stamp.log"

$cliArgs = @("-p", $prompt, "--permission-mode", "dontAsk", "--allowedTools") + $allowedTools
if ($Model -ne "") { $cliArgs += @("--model", $Model) }
if ($MaxBudgetUsd -gt 0) { $cliArgs += @("--max-budget-usd", "$MaxBudgetUsd") }

$exitCode = 1
Set-Content -Path $lockFile -Value $stamp -Encoding ascii
Push-Location $repoRoot
try {
    "Started $stamp in $repoRoot" | Out-File -FilePath $logFile -Encoding utf8
    # Native stderr must not stop the script, so relax the error preference for this call.
    $ErrorActionPreference = "Continue"
    & $claude.Source @cliArgs 2>&1 | Out-File -FilePath $logFile -Append -Encoding utf8
    $exitCode = $LASTEXITCODE
    $ErrorActionPreference = "Stop"
    "Finished $(Get-Date -Format 'yyyy-MM-dd_HHmmss') with exit code $exitCode" |
        Out-File -FilePath $logFile -Append -Encoding utf8
}
finally {
    Pop-Location
    Remove-Item $lockFile -Force -ErrorAction SilentlyContinue
}

Write-Output "Log: $logFile"
exit $exitCode
