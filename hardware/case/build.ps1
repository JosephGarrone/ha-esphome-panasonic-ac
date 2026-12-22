#Requires -Version 7.3
# Export the case STLs from src/ac_controller_case.scad into stl/, pack them
# into Bambu 3MFs in print/ (src/make_3mf.py), and refresh the PNGs in
# renders/. stl/ and print/ are gitignored; renders/ is committed.
# Needs PowerShell 7.3+ (pwsh): Windows PowerShell 5.1 strips the quotes in
# -D part="base", and OpenSCAD then reads base as a variable.
#
#   pwsh .\build.ps1
#   .\build.ps1 -OpenScad "C:\path\to\openscad.exe"
#
# Stops on any OpenSCAD warning/error or a missing output.
param([string]$OpenScad = "C:\Program Files\OpenSCAD\openscad.exe", [string]$Python = "python")
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$out  = Join-Path $root "stl"
$ren  = Join-Path $root "renders"
New-Item -ItemType Directory -Force $out, $ren | Out-Null

function Invoke-Scad([string]$file, [string]$part, [string[]]$extra) {
    if (Test-Path $file) { Remove-Item $file }
    $log = & $OpenScad @extra -o $file -D "part=`"$part`"" ac_controller_case.scad 2>&1 | Out-String
    $bad = ($log -split "`n") | Where-Object { $_ -match 'WARNING|ERROR' }
    if ($bad) { throw "OpenSCAD reported problems for ${file}:`n$($bad -join "`n")" }
    if (-not (Test-Path $file)) { throw "OpenSCAD did not write $file" }
    Write-Host "  $file"
}

Push-Location (Join-Path $root "src")
try {
    foreach ($p in "base", "lid", "lid_in_place") {
        Invoke-Scad (Join-Path $out "ac_controller_case_$p.stl") $p @("--export-format", "binstl")
    }
    $views = @{   # render name: part, camera (rotation x,y,z)
        "ac_controller_case_exploded"      = @("exploded", "0,0,0,55,0,320,100")
        "ac_controller_case_assembly"      = @("assembly", "0,0,0,62,0,210,100")
        "ac_controller_case_lid_underside" = @("lid_under", "0,0,0,35,0,30,100")
    }
    foreach ($v in $views.GetEnumerator()) {
        Invoke-Scad (Join-Path $ren "$($v.Key).png") $v.Value[0] @("--preview", "--viewall", "--autocenter",
            "--imgsize=1600,1200", "--colorscheme=Tomorrow", "--camera=$($v.Value[1])")
    }
    Write-Host "3MFs (make_3mf.py)"
    & $Python make_3mf.py
    if ($LASTEXITCODE -ne 0) { throw "make_3mf.py failed" }
    foreach ($f in "ac_controller_case", "ac_controller_case_base", "ac_controller_case_lid") {
        if (-not (Test-Path (Join-Path $root "print\$f.3mf"))) { throw "make_3mf.py did not write print\$f.3mf" }
    }
} finally { Pop-Location }
