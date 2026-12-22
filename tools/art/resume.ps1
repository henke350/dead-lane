# Waits for the Codex usage limit to reset, then resumes the three art
# sessions one after another (most visible art first).
param([string]$At = '17:27')

$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root
$when = [datetime]::Today.Add([timespan]::Parse($At))
$wait = ($when - (Get-Date)).TotalSeconds
if ($wait -gt 0) { Write-Output "waiting until $At"; Start-Sleep -Seconds ([int]$wait) }

$note = @'
You were cut off by a usage limit part-way through this task. Continue it now.
First list what already exists under assets/models and assets/renders for your task and do not
redo finished work. Anything that has a model file but no renders or NOTES.md still needs its
critique passes, renders and notes. Then build what is missing and write the summary file.
One change since you started: the road now has THREE lanes, each 3.33 m wide. Road objects that
filled half the road (gate frame, barrier) are scaled by the game, so keep them as they are; make
any NEW road object fit a 3.33 m lane.
'@

$jobs = @(
    @('survivor_props', '01a28e57-e3e9-7201-9128-ded465a4c326'),
    @('bosses',         '01a28e57-e402-7452-9b2e-87e444ab1bbb'),
    @('zombies',        '01a28e57-e3f2-76e2-a028-65a472cfbe70')
)
foreach ($j in $jobs) {
    Write-Output "=== resuming $($j[0]) at $(Get-Date -Format HH:mm)"
    $note | codex exec resume $j[1] - 2>&1 | Select-Object -Last 15
    Write-Output "=== $($j[0]) ended at $(Get-Date -Format HH:mm) with exit code $LASTEXITCODE"
}
