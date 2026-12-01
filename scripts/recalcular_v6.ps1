param(
    [Parameter(Mandatory=$true)][string]$Motor,
    [Parameter(Mandatory=$true)][string]$Copia,
    [Parameter(Mandatory=$true)][string]$Sec,
    [Parameter(Mandatory=$true)][string]$Salida,
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
if (Test-Path $Salida) { throw "Usar un directorio de salida nuevo." }
New-Item -ItemType Directory -Path $Salida | Out-Null
$sal = (Resolve-Path $Salida).Path
$excel = New-Object -ComObject Excel.Application
try {
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $excel.AskToUpdateLinks = $false
    $excel.AutomationSecurity = 3
    $datos = foreach ($item in @(@{Ruta=$Motor; Nombre="referencia"}, @{Ruta=$Copia; Nombre="ida-vuelta"})) {
        $src = (Resolve-Path $item.Ruta).Path
        $dst = Join-Path $sal ($item.Nombre + ".xlsx")
        Copy-Item -LiteralPath $src -Destination $dst
        $antes = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash
        $reloj = [System.Diagnostics.Stopwatch]::StartNew()
        $wb = $excel.Workbooks.Open($dst, 0, $false)
        try {
            # La llamada abre copias locales sin actualización de vínculos. No invocar RefreshAll.
            $excel.CalculateFullRebuild()
            while ($excel.CalculationState -ne 0) { Start-Sleep -Seconds 1 }
            $wb.Save()
        } finally {
            $wb.Close($false)
        }
        $reloj.Stop()
        [pscustomobject]@{nombre=$item.Nombre; engine=$excel.Version; build=$excel.Build;
            sha_antes=$antes; sha_despues=(Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash;
            segundos=$reloj.Elapsed.TotalSeconds}
    }
    $datos | ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $sal "recalculo.json")
} finally {
    $excel.Quit()
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)
}
& $Python -m hito1.exportacion_v6 comparar --motor (Join-Path $sal 'referencia.xlsx') --sec $Sec --informe (Join-Path $sal 'referencia-contra-SEC.json')
if ($LASTEXITCODE -ne 0) { throw "Falló la comparación nativa de referencia." }
& $Python -m hito1.exportacion_v6 comparar --motor (Join-Path $sal 'ida-vuelta.xlsx') --sec (Join-Path $sal 'referencia.xlsx') --informe (Join-Path $sal 'ida-vuelta-contra-referencia.json')
if ($LASTEXITCODE -ne 0) { throw "Falló la comparación nativa de ida y vuelta." }
