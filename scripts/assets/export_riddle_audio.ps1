param(
    [ValidateRange(1, 453)][int]$Limit = 3,
    [switch]$All,
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '../tmp/voices/riddles')
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$target = [IO.Path]::GetFullPath($OutputDirectory)
$privateRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../tmp'))
if (-not $target.StartsWith($privateRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Las muestras deben permanecer dentro de scripts/tmp/.'
}
$plan = Get-Content -LiteralPath (Join-Path $target 'plan.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$sourcePath = Join-Path $PSScriptRoot '../data/riddles.json'
$originalSourceHash = (Get-FileHash -LiteralPath $sourcePath -Algorithm SHA256).Hash.ToLowerInvariant()
$sourceHasher = [Security.Cryptography.SHA256]::Create()
try {
    $sourceText = [Text.Encoding]::UTF8.GetString([IO.File]::ReadAllBytes($sourcePath)).Replace("`r`n", "`n")
    $sourceHash = ([BitConverter]::ToString($sourceHasher.ComputeHash([Text.Encoding]::UTF8.GetBytes($sourceText)))).Replace('-', '').ToLowerInvariant()
} finally { $sourceHasher.Dispose() }
$source = Get-Content -LiteralPath (Join-Path $PSScriptRoot '../data/riddles.json') -Raw -Encoding UTF8 | ConvertFrom-Json
if ($plan.schemaVersion -ne 1 -or $plan.strategy -ne '50/50' -or $plan.sourceSha256 -ne $sourceHash -or $plan.entries.Count -ne 453) {
    throw 'Plan invalido o desactualizado. Ejecuta primero riddle_audio.py prepare.'
}
# Validate every planned path and text before writing any recording.
$utf8 = New-Object Text.UTF8Encoding($false)
$hasher = [Security.Cryptography.SHA256]::Create()
try {
    $seen = @{}
    $position = 0
    $slugs = @('easy', 'medium', 'hard')
    foreach ($row in $plan.entries) {
        $expectedId = [int][Math]::Floor($position / 3) + 1
        $expectedLevel = $position % 3
        $original = $source.entries[$expectedId - 1].riddles[$expectedLevel]
        $expectedKey = ('{0:000}-{1}' -f $expectedId, $slugs[$expectedLevel])
        $expectedReviewer = if ($position % 2 -eq 0) { 'Codex' } else { 'Mistral' }
        $expectedPilot = @('001-easy', '007-medium', '025-hard') -ccontains $expectedKey
        $textHash = ([BitConverter]::ToString($hasher.ComputeHash($utf8.GetBytes([string]$row.text)))).Replace('-', '').ToLowerInvariant()
        if ($row.key -notmatch '^\d{3}-(easy|medium|hard)$' -or $row.file -cne ($row.key + '.wav') -or
            $row.id -isnot [int] -or $row.id -lt 1 -or $row.id -gt 151 -or $seen.ContainsKey($row.key) -or
            [string]::IsNullOrWhiteSpace($row.text) -or $textHash -cne $row.textSha256) {
            throw 'Registro de plan invalido.'
        }
        if ($row.key -cne $expectedKey -or $row.id -ne $expectedId -or $row.difficulty -cne $original.difficulty -or
            $row.text -cne $original.text -or $row.reviewer -cne $expectedReviewer -or $row.pilot -ne $expectedPilot) {
            throw 'El plan no coincide con las pistas originales y el reparto aprobado.'
        }
        $seen[$row.key] = $true
        $position++
    }
} finally { $hasher.Dispose() }

$voice = 'Microsoft Sabina Desktop'
$rate = -1
$manifestPath = Join-Path $target 'manifest.json'
$records = @{}
if (Test-Path -LiteralPath $manifestPath) {
    $previous = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($previous.schemaVersion -ne 1 -or $previous.voice -cne $voice -or $previous.rate -ne $rate -or
        $previous.sourceSha256 -cne $sourceHash -or $previous.catalogVersion -cne $plan.catalogVersion -or
        $previous.strategy -cne '50/50') {
        throw 'La configuracion ha cambiado. Conserva la coleccion y usa otro directorio.'
    }
    foreach ($record in $previous.entries) {
        if ($records.ContainsKey($record.key) -or -not $seen.ContainsKey($record.key)) { throw 'Registro de audio duplicado o desconocido.' }
        $original = @($plan.entries | Where-Object { $_.key -ceq $record.key })[0]
        foreach ($field in @('id', 'difficulty', 'file', 'text', 'textSha256', 'reviewer', 'pilot')) {
            if ($record.$field -cne $original.$field) { throw 'Registro de audio distinto del plan.' }
        }
        $filePath = Join-Path $target $original.file
        if (-not (Test-Path -LiteralPath $filePath) -or
            (Get-FileHash -LiteralPath $filePath -Algorithm SHA256).Hash.ToLowerInvariant() -cne $record.sha256) {
            throw 'Audio modificado o ausente; no se sobrescribira.'
        }
        $records[$record.key] = $record
    }
    if ($previous.originalSourceFileSha256) { $originalSourceHash = $previous.originalSourceFileSha256 }
}
foreach ($file in Get-ChildItem -LiteralPath $target -Filter '*.wav' -File) {
    if (-not $records.ContainsKey($file.BaseName)) { throw 'Audio sin registro; conservar antes de reintentar.' }
}

$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $installed = @($synth.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Name -ceq $voice })
    if ($installed.Count -ne 1 -or $installed[0].VoiceInfo.Culture.Name -cne 'es-MX') { throw 'Sabina es-MX no esta disponible.' }
    $synth.SelectVoice($voice)
    $synth.Rate = $rate
    $format = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(22050, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
    $generated = 0
    foreach ($row in $plan.entries) {
        if ((-not $All -and -not $row.pilot) -or $records.ContainsKey($row.key)) { continue }
        $filePath = Join-Path $target $row.file
        if (Test-Path -LiteralPath $filePath) { throw 'Audio sin registro; no se sobrescribira.' }
        $synth.SetOutputToWaveFile($filePath, $format)
        $synth.Speak([string]$row.text)
        $synth.SetOutputToNull()
        $records[$row.key] = [ordered]@{
            id = $row.id; difficulty = $row.difficulty; key = $row.key; file = $row.file
            text = $row.text; textSha256 = $row.textSha256; reviewer = $row.reviewer; pilot = $row.pilot
            sha256 = (Get-FileHash -LiteralPath $filePath -Algorithm SHA256).Hash.ToLowerInvariant()
            listeningReviewed = $false
        }
        $manifest = [ordered]@{
            schemaVersion = 1; catalogVersion = $plan.catalogVersion; sourceSha256 = $sourceHash
            sourceHashNormalization = 'LF'; originalSourceFileSha256 = $originalSourceHash
            source = 'Windows System.Speech; locally installed voice'; strategy = '50/50'
            voice = $voice; culture = 'es-MX'; rate = $rate
            sampleRate = 22050; channels = 1; sampleWidth = 2
            distributionAuthorized = $false; permissionReference = ''
            mvpUseApproved = $false; mvpUseReference = ''
            entries = @($records.Values | Sort-Object { $_.key })
        }
        $temporaryManifest = Join-Path $target 'manifest.pending.json'
        [IO.File]::WriteAllText($temporaryManifest, ($manifest | ConvertTo-Json -Depth 6), $utf8)
        Move-Item -LiteralPath $temporaryManifest -Destination $manifestPath -Force
        $generated++
        Write-Output "Guardado $($row.file) ($($records.Count)/453)"
        if ($generated -ge $Limit) { break }
    }
    Write-Output "Archivos nuevos: $generated. Total registrados: $($records.Count)."
} finally { $synth.Dispose() }
