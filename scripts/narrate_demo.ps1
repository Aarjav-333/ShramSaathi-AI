$ErrorActionPreference = 'Stop'
$projectRoot = (Get-Location).Path
$segments = Get-Content -LiteralPath (Join-Path $projectRoot 'scripts/demo_segments.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$voice = New-Object -ComObject SAPI.SpVoice
$voice.Rate = 1
foreach ($segment in $segments) {
    $stream = New-Object -ComObject SAPI.SpFileStream
    $file = Join-Path $projectRoot ('tmp/video/narration-' + $segment.start + '.wav')
    $stream.Open($file, 3, $false)
    $voice.AudioOutputStream = $stream
    $voice.Speak($segment.text) | Out-Null
    $stream.Close()
}
Write-Output 'Computer-generated narration created for the labelled manual-fallback recording.'
