Param(
  [string]$Python = "python",
  [switch]$Clean
)

if ($Clean) {
  Remove-Item -Recurse -Force dist, build -ErrorAction SilentlyContinue
}

$ErrorActionPreference = "Stop"

& $Python -m pip install -r requirements.txt

& $Python -m PyInstaller `
  --name WinExec `
  --noconsole `
  --onefile `
  --add-data "app/ui/theme.qss;app/ui" `
  --add-data "plugins;plugins" `
  app/main.py

Write-Host "Build terminé. Voir dist/WinExec.exe"


