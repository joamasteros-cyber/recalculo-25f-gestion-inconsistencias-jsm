param(
    [Parameter(Mandatory=$true)][string]$Motor,
    [Parameter(Mandatory=$true)][string]$Sec,
    [Parameter(Mandatory=$true)][string]$Ligera,
    [Parameter(Mandatory=$true)][string]$Canon,
    [Parameter(Mandatory=$true)][string]$Ensayos,
    [Parameter(Mandatory=$true)][string]$Salida,
    [string]$Python="python"
)
$ErrorActionPreference="Stop"
if (Test-Path -LiteralPath $Salida) {throw "Usar un directorio de salida nuevo."}
New-Item -ItemType Directory -Path $Salida | Out-Null
$out=(Resolve-Path -LiteralPath $Salida).Path
$root=(Resolve-Path -LiteralPath $Ensayos).Path
$items=Get-Content -Raw -Encoding UTF8 (Join-Path $root 'ensayos.json') | ConvertFrom-Json
$summary=[Collections.Generic.List[object]]::new()
function HashFile([string]$p) { return (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function PythonCheck([string[]]$a) {
    & $Python @a | Out-Host
    return $LASTEXITCODE
}
function RebuildLocal([string]$path,[string]$label,[string]$expected) {
    $cop=Join-Path $out ($label+'.xlsx')
    Copy-Item -LiteralPath $path -Destination $cop
    $before=HashFile $cop
    if ($expected -and $expected -ne $before) {throw "Huella de ensayo incompatible $label"}
    $watch=[Diagnostics.Stopwatch]::StartNew()
    $wb=$null
    try {
        $wb=$excel.Workbooks.Open($cop,0,$false)
        $apertura=$watch.Elapsed.TotalSeconds
        $excel.CalculateFullRebuild()
        while ($excel.CalculationState -ne 0) {
            if ($watch.Elapsed.TotalMinutes -gt 45) {throw "Tiempo de cálculo agotado en $label"}
            Start-Sleep -Seconds 1
        }
        $calculo=$watch.Elapsed.TotalSeconds-$apertura
        $wb.Save()
        $guardado=$watch.Elapsed.TotalSeconds-$apertura-$calculo
    } finally {
        if ($wb) {$wb.Close($false); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($wb)}
    }
    $rec=@{'Excel versión'=$excel.Version;'Excel compilación'=$excel.Build;
        'equipo'=$env:COMPUTERNAME;'fecha'=(Get-Date).ToString("o");'método'='Excel.CalculateFullRebuild';
        'SHA-256 entrada'=$before;'SHA-256 salida'=(HashFile $cop);'CalculationState'=0;
        'segundos apertura'=$apertura;'segundos recálculo'=$calculo;'segundos guardado'=$guardado}
    $receipt=Join-Path $out ($label+'.recibo.json')
    [IO.File]::WriteAllText($receipt,($rec | ConvertTo-Json -Depth 10),[Text.UTF8Encoding]::new($false))
    return @($cop,$receipt)
}

$ct=Join-Path $root 'contrato.json'
$ctInfo=Get-Content -Raw -Encoding UTF8 $ct | ConvertFrom-Json
if ((HashFile $Motor) -ne $ctInfo.motor_sha256 -or (HashFile $Ligera) -ne $ctInfo.ligera_sha256 -or
    (HashFile $Canon) -ne $ctInfo.canon_sha256) {
    throw "Motor, ligera o diagnóstico incompatibles con el contrato."
}
$excel=New-Object -ComObject Excel.Application
try {
    $excel.Visible=$false
    $excel.DisplayAlerts=$false
    $excel.AskToUpdateLinks=$false
    $excel.AutomationSecurity=3
    $ref=RebuildLocal $Motor 'referencia' (HashFile $Motor)
    $rc=PythonCheck @('-m','hito1.auditoria_v7','comparar','--motor',$ref[0],'--sec',$Sec,'--informe',(Join-Path $out 'referencia-contra-SEC.json'))
    $summary.Add([pscustomobject]@{ensayo='referencia';resultado=$(if($rc -eq 0) {'CONFORME'} else {'NO CONFORME'});codigo=$rc})
    foreach ($case in $items) {
        $id=$case.nombre
        try {
            $motorEnsayo=Join-Path $out ($id+'.preExcel.xlsx')
            $pre=Join-Path $out ($id+'.preflight.json')
            $c=Join-Path $root $case.candidata
            $pl=Join-Path $root $case.plan
            $code=PythonCheck @('-m','hito1.exportacion_v7','exportar','--motor',$Motor,'--referencia',$Ligera,
                '--candidata',$c,'--canon',$Canon,'--contrato',$ct,'--plan',$pl,'--informe',$pre,'--salida',$motorEnsayo)
            if ($code -ne 0) {throw "Exportación falló con código $code"}
            $nativo=RebuildLocal $motorEnsayo $id $case.'SHA-256'
            $code=PythonCheck @('-m','hito1.auditoria_v7','auditar','--motor',$Motor,'--referencia',$Ligera,
                '--candidata',$c,'--copia',$nativo[0],'--preflight',$pre,'--recibo-excel',$nativo[1],
                '--exigir-nativo','--informe',(Join-Path $out ($id+'.auditoria.json')))
            $summary.Add([pscustomobject]@{ensayo=$id;resultado=$(if($code -eq 0) {'CONFORME'} else {'NO CONFORME'});codigo=$code})
        } catch {
            $summary.Add([pscustomobject]@{ensayo=$id;resultado='NO CONFORME';error=$_.Exception.Message})
        }
    }
} finally {
    $excel.Quit()
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)
    $summary | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 (Join-Path $out 'resumen.json')
}
if ($summary | Where-Object resultado -ne 'CONFORME') {exit 2}
