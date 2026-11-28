param([double]$Minutes = 15, [double]$Setting = 20, [int]$Repeat = 1, [string]$Band = '')
# Records true per-direction S:N during runs: listen-<stamp>[-<n>].json/.txt in %USERPROFILE%\hfbench.
# -Repeat N records N back-to-back files of -Minutes each (long campaigns), with a gap of a few seconds.
# -Band "300 6300" measures the IONOS 6 kHz band (wide FM modes) and names the files listen6k-<stamp>...;
# it can run alongside a 3 kHz recorder (both read the microphones in shared mode).
$ErrorActionPreference = "Stop"
$dir = Join-Path $env:USERPROFILE 'hfbench'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMdd-HHmm')
$name = if ($Band) { "listen6k-$stamp" } else { "listen-$stamp" }
$bandArg = if ($Band) { "--band $Band" } else { '' }
$cmd = Join-Path $dir "audio_$name.cmd"
$exe = '"C:\Program Files\Python312\Scripts\hfbench.exe"'
if ($Repeat -le 1) {
@"
@echo off
cd /d "$dir"
$exe audio listen --minutes $Minutes --setting $Setting $bandArg --json $name.json > $name.txt 2>&1
echo EXIT %ERRORLEVEL% >> $name.txt
"@ | Set-Content -Encoding ASCII $cmd
} else {
@"
@echo off
cd /d "$dir"
for /L %%i in (1,1,$Repeat) do (
  $exe audio listen --minutes $Minutes --setting $Setting $bandArg --json $name-%%i.json > $name-%%i.txt 2>&1
  echo EXIT %%ERRORLEVEL%% >> $name-%%i.txt
)
"@ | Set-Content -Encoding ASCII $cmd
}
$action = New-ScheduledTaskAction -Execute $cmd -WorkingDirectory $dir
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "hfbench_audio_$name" -Action $action -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName "hfbench_audio_$name"
"started: $name ($Repeat x $Minutes min, setting $Setting$(if ($Band) { ", band $Band Hz" }))"
