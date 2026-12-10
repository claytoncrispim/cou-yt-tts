param(
    [Parameter(Mandatory = $true)]
    [string]$ScriptName,

    [string]$VoiceName = "Algenib", # Override with en-US-Chirp3-HD-Charon or en-US-Chirp3-HD-Fenrir for A/B tests.

    [int]$MaxInputChars = 4500,

    [switch]$VerboseChunks,

    [double]$CostEurPer1MChars,

    [double]$CostUsdPer1MChars,

    [double]$EurPerUsd,

    [switch]$DryRun,

    [string]$ModelName = "gemini-3.8-flash-tts",

    [string]$TonePrompt
)

$repoRoot = Split-Path -Parent $PSScriptRoot
$pythonExe = Join-Path $repoRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $pythonExe)) {
    Write-Error "Python virtual environment not found at $pythonExe. Create it first with: py -3 -m venv .venv"
    exit 1
}

if (-not $PSBoundParameters.ContainsKey('TonePrompt')) {
    $TonePrompt = & $pythonExe -c "from yt_tts_app.config import DEFAULT_NARRATION_STYLE_PROMPT; print(DEFAULT_NARRATION_STYLE_PROMPT)"
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Unable to load DEFAULT_NARRATION_STYLE_PROMPT from yt_tts_app.config."
        exit $LASTEXITCODE
    }
    $TonePrompt = $TonePrompt -join [Environment]::NewLine
}

$isGeminiVoice = $VoiceName -in @("Algenib", "Achernar")
$modelExplicit = $PSBoundParameters.ContainsKey('ModelName')
$useGeminiOptions = $isGeminiVoice -or ($modelExplicit -and $ModelName -match '^gemini-')

function Get-SafeSegment {
    param([string]$Value)
    if ([string]::IsNullOrWhiteSpace($Value)) {
        return "default"
    }

    $safe = ($Value -replace '[^A-Za-z0-9._-]', '-').Trim('-')
    if ([string]::IsNullOrWhiteSpace($safe)) {
        return "default"
    }
    return $safe
}

$safeVoice = Get-SafeSegment $VoiceName
$safeModel = if ($useGeminiOptions -and $ModelName) { Get-SafeSegment $ModelName } else { $null }
$outputPath = if ($safeModel) {
    "output/$ScriptName-narration-$safeVoice-$safeModel.wav"
} else {
    "output/$ScriptName-narration-$safeVoice.wav"
}

$argsList = @(
    "generate",
    "--script", $ScriptName,
    "--language-code", "en-US",
    "--voice-name", $VoiceName,
    "--max-input-chars", $MaxInputChars,
    "--enable-prosody",
    "--output", $outputPath,
    "--overwrite"
)

if ($DryRun) {
    $argsList += "--dry-run"
}

if ($VerboseChunks) {
    $argsList += "--verbose-chunks"
}

if ($PSBoundParameters.ContainsKey('CostEurPer1MChars')) {
    $argsList += @("--cost-eur-per-1m-chars", $CostEurPer1MChars)
}

if ($PSBoundParameters.ContainsKey('CostUsdPer1MChars')) {
    $argsList += @("--cost-usd-per-1m-chars", $CostUsdPer1MChars)
}

if ($PSBoundParameters.ContainsKey('EurPerUsd')) {
    $argsList += @("--eur-per-usd", $EurPerUsd)
}

if ($useGeminiOptions -and $ModelName) {
    $argsList += @("--model-name", $ModelName)
}

if ($useGeminiOptions -and $TonePrompt) {
    $argsList += @("--tone-prompt", $TonePrompt)
}

Push-Location $repoRoot
try {
    & $pythonExe -c "import sys; from yt_tts_app.cli import main; raise SystemExit(main(sys.argv[1:]))" @argsList
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
