param([double]$Hours = 24, [string]$Name = '')
# Records both stations' transmitted levels digitally (tx_crest_log.py: WASAPI loopback before the IONOS) for $Hours hours
# into hfbench\txcrest-<stamp>.jsonl (stderr in txcrest-<stamp>-err.txt). The measured S:N (txlog_snr.py) needs it, together with
# the listen recordings (hfbench_start_listen.ps1). Start both BEFORE the campaign. Desktop session via a scheduled task.
$ErrorActionPreference = "Stop"
$dir = Join-Path $env:USERPROFILE 'hfbench'
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMdd-HHmm')
$out = if ($Name) { $Name } else { "txcrest-$stamp" }
$cmd = Join-Path $dir "txcrest_$stamp.cmd"
@"
@echo off
cd /d "$dir"
"C:\Program Files\Python312\python.exe" tx_crest_log.py $Hours $out.jsonl 2> $out-err.txt
"@ | Set-Content -Encoding ASCII $cmd
$action = New-ScheduledTaskAction -Execute $cmd -WorkingDirectory $dir
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "hfbench_txcrest_$stamp" -Action $action -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName "hfbench_txcrest_$stamp"
"started: $out.jsonl ($Hours h)"
