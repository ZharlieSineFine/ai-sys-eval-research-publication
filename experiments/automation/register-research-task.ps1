<#
.SYNOPSIS
  Registers, or removes, a Windows scheduled task that runs run-research.ps1
  every few hours while you are signed in.

.DESCRIPTION
  Each run does at most two research tasks from experiments/research/progress.md
  and then exits. If a run starts while your Claude usage limit is still
  exhausted, it fails quickly and the next run tries again; the progress file
  keeps the record consistent between runs.

.PARAMETER EveryHours
  Hours between runs. Default 5.

.PARAMETER ForDays
  How many days the schedule keeps repeating. Default 14.

.PARAMETER Model
  Optional model name passed through to run-research.ps1.

.PARAMETER MaxBudgetUsd
  Optional spending cap per run, passed through to run-research.ps1.

.PARAMETER Remove
  Deletes the scheduled task instead of creating it.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File register-research-task.ps1 -EveryHours 5 -ForDays 7

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File register-research-task.ps1 -Remove
#>
param(
    [int]$EveryHours = 5,
    [int]$ForDays = 14,
    [string]$Model = "",
    [double]$MaxBudgetUsd = 0,
    [switch]$Remove
)

$ErrorActionPreference = "Stop"
$TaskName = "AI Sys Eval research (Claude)"
$FirstRunDelayMinutes = 2
$RunTimeLimitHours = 3

if ($Remove) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Output "Removed the scheduled task '$TaskName'."
    exit 0
}

if ($EveryHours -lt 1) { throw "EveryHours must be at least 1." }
if ($ForDays -lt 1) { throw "ForDays must be at least 1." }

$runScript = Join-Path $PSScriptRoot "run-research.ps1"
if (-not (Test-Path $runScript)) { throw "run-research.ps1 not found next to this script." }

$argList = "-NoProfile -ExecutionPolicy Bypass -File `"$runScript`""
if ($Model -ne "") { $argList += " -Model `"$Model`"" }
if ($MaxBudgetUsd -gt 0) { $argList += " -MaxBudgetUsd $MaxBudgetUsd" }

$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $argList
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes($FirstRunDelayMinutes) `
    -RepetitionInterval (New-TimeSpan -Hours $EveryHours) `
    -RepetitionDuration (New-TimeSpan -Days $ForDays)
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours $RunTimeLimitHours)

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -Description "Runs one unattended Claude research session for experiments/research. See experiments/automation/." `
    -Force | Out-Null

Write-Output ("Registered '$TaskName': first run in about $FirstRunDelayMinutes minutes, then every " +
    "$EveryHours hours for $ForDays days, while you are signed in.")
Write-Output "Logs: experiments/outputs/automation/. Remove with: register-research-task.ps1 -Remove"
