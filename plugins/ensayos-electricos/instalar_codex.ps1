# Instala el plugin ensayos-electricos para Codex (alcance personal).
# Uso: powershell -ExecutionPolicy Bypass -File instalar_codex.ps1
$ErrorActionPreference = 'Stop'
$origen  = Split-Path -Parent $MyInvocation.MyCommand.Path
$destino = Join-Path $HOME '.codex\plugins\ensayos-electricos'
$mpDir   = Join-Path $HOME '.agents\plugins'
$mpFile  = Join-Path $mpDir 'marketplace.json'

if (Test-Path $destino) {
    $respaldo = "$destino.respaldo_$(Get-Date -Format yyyyMMdd_HHmmss)"
    Move-Item $destino $respaldo
    Write-Host "Version anterior respaldada en $respaldo"
}
New-Item -ItemType Directory -Force -Path (Split-Path $destino) | Out-Null
Copy-Item $origen $destino -Recurse -Exclude '_temporales','__pycache__'

New-Item -ItemType Directory -Force -Path $mpDir | Out-Null
$entrada = [ordered]@{
    name     = 'ensayos-electricos'
    source   = [ordered]@{ source = 'local'; path = './.codex/plugins/ensayos-electricos' }
    policy   = [ordered]@{ installation = 'AVAILABLE'; authentication = 'ON_INSTALL' }
    category = 'Productivity'
}
if (Test-Path $mpFile) {
    Copy-Item $mpFile "$mpFile.bak" -Force
    $mp = Get-Content $mpFile -Raw | ConvertFrom-Json
    $otros = @($mp.plugins | Where-Object { $_.name -ne 'ensayos-electricos' })
    $mp.plugins = $otros + (New-Object psobject -Property $entrada)
} else {
    $mp = [ordered]@{
        name      = 'personal'
        interface = @{ displayName = 'Plugins personales' }
        plugins   = @((New-Object psobject -Property $entrada))
    }
}
$mp | ConvertTo-Json -Depth 10 | Set-Content $mpFile -Encoding UTF8
Write-Host "Instalado en $destino"
Write-Host "Registrado en $mpFile (ruta relativa a la raiz del marketplace, $HOME)."
Write-Host "Abra Codex y use /plugins para activarlo. Dependencias: pip install -r `"$destino\requirements.txt`""
