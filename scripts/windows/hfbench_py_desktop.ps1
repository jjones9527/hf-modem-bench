# Run one Python script from %USERPROFILE%\hfbench in the logged-in desktop session (audio access) and wait for it.
#   hfbench_py_desktop.ps1 -PyArgs "tone_io.py record --device ""Microphone (C-Media USB Audio Device   )"" --seconds 20 --out r.wav" -Out r.txt
param([Parameter(Mandatory)][string]$PyArgs, [Parameter(Mandatory)][string]$Out, [int]$TimeoutS = 120)
$ErrorActionPreference = "Stop"
$dir = Join-Path $env:USERPROFILE 'hfbench'
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMdd-HHmmssfff')
$cmd = Join-Path $dir "pydesk-$stamp.cmd"
@"
@echo off
cd /d "$dir"
"C:\Program Files\Python312\python.exe" $PyArgs > "$Out" 2>&1
echo EXIT %ERRORLEVEL% >> "$Out"
"@ | Set-Content -Encoding ASCII $cmd
$task = "hfbench_py_$stamp"
$action = New-ScheduledTaskAction -Execute $cmd -WorkingDirectory $dir
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive
Register-ScheduledTask -TaskName $task -Action $action -Principal $principal -Force | Out-Null
Start-ScheduledTask -TaskName $task
$t0 = Get-Date
do { Start-Sleep 1; $st = (Get-ScheduledTask -TaskName $task).State } while ($st -eq 'Running' -and ((Get-Date) - $t0).TotalSeconds -lt $TimeoutS)
Unregister-ScheduledTask -TaskName $task -Confirm:$false
Remove-Item $cmd -ErrorAction SilentlyContinue
Get-Content (Join-Path $dir $Out)
