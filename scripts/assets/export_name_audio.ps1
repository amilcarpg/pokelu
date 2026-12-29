param(
    [string]$Voice = 'Microsoft Sabina Desktop',
    [ValidateRange(-5, 5)][int]$Rate = -1,
    [ValidateRange(1, 151)][int]$Limit = 3,
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '../tmp/voices/names')
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$catalogPath = Join-Path $PSScriptRoot '../data/species.json'
$catalog = Get-Content -LiteralPath $catalogPath -Raw -Encoding UTF8 | ConvertFrom-Json
$rows = @($catalog.entries)
if ($rows.Count -ne 151 -or (@($rows.id | Sort-Object -Unique)).Count -ne 151) {
    throw 'El catalogo debe contener exactamente 151 IDs unicos.'
}
for ($index = 0; $index -lt 151; $index++) {
    if ($rows[$index].id -ne $index + 1 -or $rows[$index].name -isnot [string] -or
        [string]::IsNullOrWhiteSpace($rows[$index].name)) { throw 'ID o nombre incorrecto.' }
}
$target = [IO.Path]::GetFullPath($OutputDirectory)
$privateRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../tmp'))
if (-not $target.StartsWith($privateRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'La salida sin permisos revisados debe permanecer dentro de scripts/tmp/.'
}
New-Item -ItemType Directory -Path $target -Force | Out-Null
$manifestPath = Join-Path $target 'manifest.json'
$records = @{}
if (Test-Path -LiteralPath $manifestPath) {
    $previous = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($previous.voice -ne $Voice -or $previous.rate -ne $Rate -or
        $previous.catalogVersion -ne $catalog.catalogVersion) {
        throw 'La configuracion ha cambiado. Usa otro directorio para conservar la revision anterior.'
    }
    foreach ($record in $previous.entries) { $records[[int]$record.id] = $record }
}
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $installed = @($synth.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Name -eq $Voice })
    if ($installed.Count -ne 1 -or $installed[0].VoiceInfo.Culture.TwoLetterISOLanguageName -ne 'es') {
        throw 'Selecciona una voz local instalada en espanol.'
    }
    $synth.SelectVoice($Voice)
    $synth.Rate = $Rate
    $format = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(22050, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
    $generated = 0
    foreach ($row in $rows) {
        $fileName = '{0:000}.wav' -f [int]$row.id
        $filePath = Join-Path $target $fileName
        $record = $records[[int]$row.id]
        if ($record) {
            if ($record.name -ne $row.name -or $record.file -ne $fileName -or
                -not (Test-Path -LiteralPath $filePath) -or
                (Get-FileHash -LiteralPath $filePath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $record.sha256) {
                throw "El audio $fileName ha cambiado. Revisa el registro antes de continuar."
            }
            continue
        }
        if (Test-Path -LiteralPath $filePath) { throw "Audio sin registro: $fileName. Conservalo fuera del directorio antes de reintentar." }
        $synth.SetOutputToWaveFile($filePath, $format)
        $synth.Speak([string]$row.name)
        $synth.SetOutputToNull()
        $records[[int]$row.id] = [ordered]@{
            id = [int]$row.id; name = $row.name; file = $fileName
            sha256 = (Get-FileHash -LiteralPath $filePath -Algorithm SHA256).Hash.ToLowerInvariant()
            pronunciationReviewed = $false
        }
        $manifest = [ordered]@{
            schemaVersion = 1; catalogVersion = $catalog.catalogVersion
            source = 'Windows System.Speech; locally installed voice'
            voice = $Voice; culture = $installed[0].VoiceInfo.Culture.Name; rate = $Rate
            sampleRate = 22050; channels = 1; sampleWidth = 2
            distributionAuthorized = $false; permissionReference = ''
            entries = @($records.Values | Sort-Object { [int]$_.id })
        }
        $json = $manifest | ConvertTo-Json -Depth 6
        $temporaryManifest = Join-Path $target 'manifest.pending.json'
        [IO.File]::WriteAllText($temporaryManifest, $json, (New-Object Text.UTF8Encoding($false)))
        Move-Item -LiteralPath $temporaryManifest -Destination $manifestPath -Force
        $generated++
        Write-Output "Guardado $fileName ($($records.Count)/151)"
        if ($generated -ge $Limit) { break }
    }
    Write-Output "Archivos nuevos: $generated. Total registrados: $($records.Count). Voz: $Voice."
} finally {
    $synth.Dispose()
}
