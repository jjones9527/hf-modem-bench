param([Parameter(Mandatory)][ValidateSet('dev', 'release', 'b587', 'b594')][string]$Build)
# Put an ARDOP_Win.exe build into both Winlink installs (C:\RMS Express, C:\RMS Express 2).
#   dev:     hfbench\ardop-dev\bin\ARDOP_Win.exe (Phil's 1.0.3.3 development build, built on the
#            bench; not published). The installed 1.0.2.9 is first kept as ARDOP_Win.exe.1.0.2.9
#            (once: an existing backup is never overwritten).
#   b587:    hfbench\ardop-20261204\ARDOP_Win.exe (1.0.3.587, sent by Phil 3 Dec 2026, sha256 804f8882...525b2). The installed
#            1.0.3.3 is first kept as ARDOP_Win.exe.1.0.3.3 (once); `-Build dev` puts it back from ardop-dev.
#   b594:    hfbench\ardop-20261210\ARDOP_Win.exe (1.9.0.594, sent by Phil 10 Dec 2026). The installed
#            1.0.3.587 is first kept as ARDOP_Win.exe.1.0.3.587 (once). `-Build b587` puts it back from ardop-20261204.
#   release: copy ARDOP_Win.exe.1.0.2.9 back.
# Refuses while any ARDOP_Win.exe runs (Winlink starts it with an ARDOP session). Prints each
# install's file version and sha256 after the copy, and appends them to hfbench\ardop-swap.log.
$ErrorActionPreference = "Stop"
$dev = Join-Path $env:USERPROFILE 'hfbench\ardop-dev\bin\ARDOP_Win.exe'
$b587 = Join-Path $env:USERPROFILE 'hfbench\ardop-20261204\ARDOP_Win.exe'
$b594 = Join-Path $env:USERPROFILE 'hfbench\ardop-20261210\ARDOP_Win.exe'
$log = Join-Path $env:USERPROFILE 'hfbench\ardop-swap.log'
if (Get-Process ARDOP_Win -ErrorAction SilentlyContinue) { throw "ARDOP_Win.exe is running: close the ARDOP sessions first" }
foreach ($inst in 'C:\RMS Express', 'C:\RMS Express 2') {
    $exe = Join-Path $inst 'ARDOP_Win.exe'
    $bak = Join-Path $inst 'ARDOP_Win.exe.1.0.2.9'
    if ($Build -eq 'b587') {
        $bak3 = Join-Path $inst 'ARDOP_Win.exe.1.0.3.3'
        if (-not (Test-Path $bak3)) {
            $v = (Get-Item $exe).VersionInfo.FileVersion
            if ($v -notlike '1.0.3.3*') { throw "$exe is $v, not 1.0.3.3: not backing it up" }
            Copy-Item $exe $bak3
        }
        Copy-Item $b587 $exe -Force
    } elseif ($Build -eq 'b594') {
        $bak587 = Join-Path $inst 'ARDOP_Win.exe.1.0.3.587'
        if (-not (Test-Path $bak587)) {
            $v = (Get-Item $exe).VersionInfo.FileVersion
            # an installed 1.0.2.9 (release) or other build needs no backup: `-Build b587` / `release` restore from their own copies
            if ($v -like '1.0.3.0.587*' -or $v -like '1.0.3.587*') { Copy-Item $exe $bak587 }
        }
        Copy-Item $b594 $exe -Force
    } elseif ($Build -eq 'dev') {
        if (-not (Test-Path $bak)) {
            $v = (Get-Item $exe).VersionInfo.FileVersion
            if ($v -notlike '1.0.2.9*') { throw "$exe is $v, not 1.0.2.9: not backing it up" }
            Copy-Item $exe $bak
        }
        Copy-Item $dev $exe -Force
    } else {
        if (-not (Test-Path $bak)) { throw "no backup $bak" }
        Copy-Item $bak $exe -Force
    }
    $line = "{0:u} {1} {2}: {3} sha256 {4}" -f (Get-Date).ToUniversalTime(), $Build, $exe,
        (Get-Item $exe).VersionInfo.FileVersion, (Get-FileHash $exe -Algorithm SHA256).Hash.ToLower()
    $line
    Add-Content $log $line
}
