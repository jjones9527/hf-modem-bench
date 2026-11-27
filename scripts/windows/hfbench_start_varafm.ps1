param([Parameter(Mandatory)][ValidateSet(1,2)][int]$Station, [switch]$Stop)
# Start (or restart) one station's VARA FM 4.4.1 in the desktop session (task hfbench_varafm<N>):
# stop every VARAFM.exe from that station's folder (C:\VARA FM or C:\VARA FM 2), start one again,
# and wait until it listens on its control port (8300 / 8310). Winlink's VARA FM auto launch stays off.
# Its settings (sound card, ALC drive level, FM Mode 1 narrow / 2 wide, ports) are in VARAFM.ini in
# the same folder; edit them only while it is closed (it rewrites the file on exit). -Stop only stops it.
# Every start and stop is appended to hfbench\varafm-restarts.log.
$ErrorActionPreference = "Stop"
$d = if ($Station -eq 1) { 'C:\VARA FM' } else { 'C:\VARA FM 2' }
$port = if ($Station -eq 1) { 8300 } else { 8310 }
$exe = Join-Path $d 'VARAFM.exe'
$log = Join-Path $env:USERPROFILE 'hfbench\varafm-restarts.log'
$old = @(Get-CimInstance Win32_Process -Filter "Name='VARAFM.exe'" | Where-Object { $_.ExecutablePath -eq $exe })
foreach ($p in $old) { Stop-Process -Id $p.ProcessId -Force }
$stamp = { (Get-Date).ToUniversalTime().ToString('yyyy-MM-dd HH:mm:ss') }
if ($Stop) {
    $line = "{0} UTC station {1}: stopped {2}" -f (& $stamp), $Station, (($old | ForEach-Object ProcessId) -join ',')
    Add-Content -Path $log -Value $line; $line; return
}
Start-Sleep 3
$busy = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
if ($busy) { throw "port $port is already in use by process $($busy[0].OwningProcess): stop the other modem first" }
$action = New-ScheduledTaskAction -Execute $exe -WorkingDirectory $d
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "hfbench_varafm$Station" -Action $action -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName "hfbench_varafm$Station"
$t0 = Get-Date
while (-not (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)) {
    if (((Get-Date) - $t0).TotalSeconds -gt 90) { throw "station $Station VARA FM not listening on $port after 90 s" }
    Start-Sleep 2
}
$new = @(Get-CimInstance Win32_Process -Filter "Name='VARAFM.exe'" | Where-Object { $_.ExecutablePath -eq $exe })
$line = "{0} UTC station {1}: stopped {2}, started {3}" -f (& $stamp), $Station, (($old | ForEach-Object ProcessId) -join ','), (($new | ForEach-Object ProcessId) -join ',')
Add-Content -Path $log -Value $line
$line
