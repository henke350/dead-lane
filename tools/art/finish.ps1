# Finish the art Codex left half-done: rerun each Blender script in final mode.
# Usage: finish.ps1 creatures | finish.ps1 props
param([string]$queue = 'creatures')
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$dir = Join-Path $PSScriptRoot 'blender'
$logs = Join-Path $dir 'logs'
New-Item -ItemType Directory -Force $logs | Out-Null

$jobs = @{
    creatures = @(
        @('brute', 'brute.py', @('final')),
        @('brood', 'brood.py', @('final')),
        @('colossus', 'colossus.py', @('final'))
    )
    props = @(
        @('survivor', 'survivor.py', @('final')),
        @('pickups', 'gate_frame.py', @('final', 'cage', 'pu_minigun', 'pu_rocket', 'pu_flame', 'pu_reinforce', 'pu_airstrike', 'pu_shield')),
        @('streets', 'road_tile.py', @('final', 'building_b', 'building_c', 'props_roadside', 'road_tile'))
    )
}

foreach ($j in $jobs[$queue]) {
    $name, $script, $args2 = $j
    $log = Join-Path $logs "$name.log"
    $start = Get-Date
    Write-Output "$(Get-Date -Format HH:mm:ss) start $name"
    & $blender -b --factory-startup -P (Join-Path $dir $script) -- @args2 *> $log
    $mins = [math]::Round(((Get-Date) - $start).TotalMinutes, 1)
    $err = Select-String -Path $log -Pattern 'Traceback|Error:|AssertionError' | Select-Object -First 3
    if ($LASTEXITCODE -ne 0 -or $err) { Write-Output "$(Get-Date -Format HH:mm:ss) FAILED $name after $mins min (exit $LASTEXITCODE): $($err -join ' | ')" }
    else { Write-Output "$(Get-Date -Format HH:mm:ss) done $name in $mins min" }
}
Write-Output "queue $queue finished"
