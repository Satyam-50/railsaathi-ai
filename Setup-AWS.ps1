# Run without arguments for a read-only Windows preflight.
[CmdletBinding()]
param([switch]$Install, [switch]$Configure)
$ErrorActionPreference = 'Stop'

function Test-RailTool([string]$Name) {
    return [bool](Get-Command -Name $Name -CommandType Application -ErrorAction SilentlyContinue)
}

function Update-RailSessionPath {
    $userAws = Join-Path $env:LOCALAPPDATA 'Programs\Amazon\AWSCLIV2'
    $env:Path = @(
        $env:Path
        [Environment]::GetEnvironmentVariable('Path', 'User')
        [Environment]::GetEnvironmentVariable('Path', 'Machine')
        $userAws
    ) -join ';'
}

function Install-RailAwsMsi([string]$Name, [string]$Uri) {
    $file = Join-Path ([IO.Path]::GetTempPath()) ("rail-" + [guid]::NewGuid() + ".msi")
    try {
        Write-Host "Downloading the official $Name installer and checking its Windows signature."
        Invoke-WebRequest -UseBasicParsing -Uri $Uri -OutFile $file -TimeoutSec 300
        $signature = Get-AuthenticodeSignature -LiteralPath $file
        $publisher = '(?:^|,\s*)O="?(Amazon Web Services, Inc\.|Amazon\.com Services LLC|Amazon\.com, Inc\.)"?(?:,|$)'
        if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch $publisher) {
            throw "Could not verify the Amazon signature on $Name. Stopping without executing this installer."
        }
        $arguments = @('/i', ('"' + $file + '"'), '/qn', '/norestart')
        $process = Start-Process -FilePath 'msiexec.exe' -WindowStyle Hidden -Wait -PassThru -ArgumentList $arguments
        if ($process.ExitCode -eq 1601) {
            # The Windows Installer service can be stopped on a managed desktop.
            try { Start-Service -Name msiserver -ErrorAction Stop } catch { }
            $process = Start-Process -FilePath 'msiexec.exe' -WindowStyle Hidden -Wait -PassThru -ArgumentList $arguments
        }
        if ($process.ExitCode -eq 1601) { throw 'Windows Installer is unavailable here. Start the Windows Installer service (msiserver), reopen a regular Windows PowerShell terminal and run .\Setup-AWS.ps1 -Install.' }
        if ($process.ExitCode -eq 3010) { throw "$Name needs a restart. Restart Windows when ready and rerun setup." }
        if ($process.ExitCode -ne 0) {
            throw "$Name installer returned $($process.ExitCode). See docs/aws-deployment.md for manual installation."
        }
        Update-RailSessionPath
    } finally {
        if (Test-Path -LiteralPath $file) { Remove-Item -LiteralPath $file }
    }
}

# Reuse the local Python environment for uv and SAM in this shell only.
# Keep system tools first and never add these directories to the permanent PATH.
$userAws = Join-Path $env:LOCALAPPDATA 'Programs\Amazon\AWSCLIV2'
if (Test-Path -LiteralPath (Join-Path $userAws 'aws.exe') -PathType Leaf) {
    $env:Path = $env:Path + ';' + $userAws
}
$localScripts = Join-Path $PSScriptRoot '.aws-toolkit\Scripts'
if (Test-Path -LiteralPath $localScripts -PathType Container) {
    $env:Path = $env:Path + ';' + $localScripts
}
$tools = @('uv', 'uvx', 'aws', 'sam')
Write-Host 'RailSaathi Windows preflight | Profile railsaathi | Workload region ap-south-1 | No deployment'
$missing = @($tools | Where-Object { -not (Test-RailTool $_) })
foreach ($tool in $tools) {
    if ($missing -contains $tool) { Write-Host "$tool missing" }
    else { Write-Host "$tool found" }
}
if (-not (Test-RailTool 'docker')) { Write-Host 'Docker missing. Only SAM container tests need it.' }
if (-not $Install -and -not $Configure) {
    Write-Host 'No changes made. Use -Install for missing tools and -Configure for interactive setup.'
    return
}
if ($env:OS -ne 'Windows_NT' -or -not [Environment]::Is64BitOperatingSystem) { throw 'Requires 64-bit Windows.' }
if ($missing.Count -and -not $Install) { throw 'Run .\Setup-AWS.ps1 -Install first.' }

if ($Install -and $missing.Count) {
    if ((Read-Host "Install the missing tools listed above on this PC? [y/N]") -ne 'y') { return }
    if ($missing -contains 'uv' -or $missing -contains 'uvx') {
        if (-not (Test-RailTool 'winget')) { throw 'Install uv from https://docs.astral.sh/uv/getting-started/installation/ and retry.' }
        & winget.exe install --exact --id astral-sh.uv --source winget
        if ($LASTEXITCODE -ne 0) { throw 'WinGet did not install uv. Review its output before retrying.' }
        Update-RailSessionPath
    }
    if ($missing -contains 'aws') {
        Install-RailAwsMsi 'AWS CLI v2' 'https://awscli.amazonaws.com/AWSCLIV2-User.msi'
    }
    if ($missing -contains 'sam') {
        Install-RailAwsMsi 'AWS SAM CLI' 'https://github.com/aws/aws-sam-cli/releases/latest/download/AWS_SAM_CLI_64_PY3.msi'
    }
}
$previousTelemetry = $env:SAM_CLI_TELEMETRY
try {
    $env:SAM_CLI_TELEMETRY = '0'
    foreach ($tool in $tools) {
        if (-not (Test-RailTool $tool)) { throw "Cannot locate $tool. Reopen PowerShell and rerun preflight." }
        $binary = (Get-Command -Name $tool -CommandType Application | Select-Object -First 1).Source
        & $binary --version
        if ($LASTEXITCODE -ne 0) { throw "$tool version check failed." }
    }
    if ($Configure) {
        & python (Join-Path $PSScriptRoot 'infrastructure\toolkit.py')
        if ($LASTEXITCODE -ne 0) { throw 'Setup stopped. Review the message above before retrying.' }
    }
} finally {
    $env:SAM_CLI_TELEMETRY = $previousTelemetry
}
