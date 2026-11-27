param([string]$Extra = "--hold-timeout-disconnect --drop-busy", [switch]$Restart, [int]$Listen = 8320, [int]$Target = 8310, [switch]$Stop)
# The bench relay for VARA-type modems (VARA HF, Mercury, Data2G): station 2's Winlink
# connects to 8320/8321, the relay passes everything to station 2's modem on 8310/8311
# and logs it (relay-<stamp>.log). By default it holds Winlink's 5-min P2P timer
# DISCONNECTs and drops the modem's BUSY reports (busy detection off; VARA and Data2G can't
# switch theirs off; 21 Nov 2026) (see vara_relay.py); -Extra "" makes it a plain logger.
# If a relay is already running it is left alone (restarting it would drop Winlink's
# connection to the modem); -Restart stops it first.
# -Listen/-Target run another relay (task hfbench_relay<Listen>), e.g. station 1 through a relay:
#   hfbench_start_relay.ps1 -Listen 8300 -Target 8340 -Extra "--vara-connected"
# -Stop stops the relay on -Listen.
$dir = Join-Path $env:USERPROFILE 'hfbench'
$task = if ($Listen -eq 8320) { 'hfbench_relay' } else { "hfbench_relay$Listen" }
$running = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'vara_relay\.py' -and $_.CommandLine -match "--listen $Listen " })
if ($Stop) {
    Stop-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue
    $running | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    "stopped relay on $Listen ($(($running | ForEach-Object ProcessId) -join ','))"; return
}
if ($running -and -not $Restart) {
    $log = if ($running[0].CommandLine -match '--log "?([^"]+?\.log)') { Split-Path $Matches[1] -Leaf } else { '?' }
    $hold = if ($running[0].CommandLine -match 'hold-timeout-disconnect') { 'holding timer DISCONNECTs' } else { 'logging only' }
    if ($running[0].CommandLine -match 'drop-busy') { $hold += ', dropping BUSY' } else { $hold += ', passing BUSY (restart with -Restart to drop it)' }
    if ($running[0].CommandLine -match 'vara-connected') { $hold += ', rewriting CONNECTED' }
    "relay already running ($hold), log: $log"
    return
}
if ($running) { Stop-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue; $running | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }; Start-Sleep 2 }
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMdd-HHmm')
$cmd = Join-Path $dir $(if ($Listen -eq 8320) { 'relay.cmd' } else { "relay$Listen.cmd" })
@"
@echo off
title hfbench relay $Listen to modem $Target - leave running during VARA-type campaigns
cd /d "$dir"
"C:\Program Files\Python312\python.exe" -I "$dir\vara_relay.py" --listen $Listen --target $Target --log "$dir\relay$(if ($Listen -ne 8320) { $Listen })-$stamp.log" $Extra
pause
"@ | Set-Content -Encoding ASCII $cmd
$action = New-ScheduledTaskAction -Execute $cmd -WorkingDirectory $dir
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero)
Register-ScheduledTask -TaskName $task -Action $action -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $task
"started relay $Listen -> $Target, log: relay$(if ($Listen -ne 8320) { $Listen })-$stamp.log"
