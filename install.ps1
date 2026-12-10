param([Parameter(Mandatory=$true)][string]$Project)
$dest = Join-Path $Project ".claude\skills"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Get-ChildItem -Directory (Join-Path $PSScriptRoot "skills") | ForEach-Object {
  $target = Join-Path $dest $_.Name
  if (Test-Path $target) { Rename-Item $target ($target + ".bak-" + (Get-Date -Format "yyyyMMddHHmmss")) }
  Copy-Item -Recurse $_.FullName $target
  Write-Host "installed $($_.Name)"
}
Write-Host "Done. Skills in $dest"
