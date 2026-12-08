param(
    [Parameter(Mandatory = $true)]
    [string]$ScriptName,

    [string]$VoiceName = "Algenib",

    [int]$MaxInputChars = 4500,

    [switch]$VerboseChunks,

    [double]$CostEurPer1MChars,

    [double]$CostUsdPer1MChars,

    [double]$EurPerUsd,

    [switch]$DryRun
)

$repoRoot = Split-Path -Parent $PSScriptRoot
$pythonExe = Join-Path $repoRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $pythonExe)) {
    Write-Error "Python virtual environment not found at $pythonExe. Create it first with: py -3 -m venv .venv"
    exit 1
}

$argsList = @(
    "generate",
    "--script", $ScriptName,
    "--language-code", "en-US",
    "--model-name", "gemini-3.1-flash-tts-preview",
    "--voice-name", $VoiceName,
    "--tone-prompt", "Tone: Out loud. Style: Instructional. Pacing: Medium-fast speed but with clear pauses. Energy: Natural. Emphasis: No emphasis. Mood: Direct and straightforward, focusing on clarity and approachability. Pronunciation: Clear and accurate, especially for cooking terms. Overall: Friendly, approachable, and informative, suitable for a home cooking audience.",
    "--max-input-chars", $MaxInputChars,
    "--output", "output/$ScriptName-friend.wav",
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

Push-Location $repoRoot
try {
    & $pythonExe -c "import sys; from yt_tts_app.cli import main; raise SystemExit(main(sys.argv[1:]))" @argsList
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
