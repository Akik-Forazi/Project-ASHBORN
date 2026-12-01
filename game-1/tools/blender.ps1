# Wrapper for Blender 5.2.3 LTS used by this project.
# Prefers the permanent install; falls back to the original download.
# Forwards every argument to blender.exe.
#   .\blender.ps1 --version
#   .\blender.ps1 -b -P .\blender_smoke_test.py
$candidates = @(
    'C:\Programs\Blender Foundation\Blender 5.2.3 LTS\blender.exe',
    'C:\Users\user\Downloads\blender-5.2.3-windows-x64\blender.exe'
)
$exe = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $exe) {
    Write-Error "Blender not found in any known location"
    exit 1
}
& $exe @args
exit $LASTEXITCODE
