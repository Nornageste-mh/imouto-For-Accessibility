# imouto-a11y 0.1.0.0-EXP-2 uninstaller (generated file; ASCII-only on purpose).
# 1) Delete only files registered in a11y_manifest.json whose SHA256 still matches.
#    Modified files are kept unless -Force is given.
# 2) Clean Ren'Py *.rpyc caches under game/a11y_platform and game/a11y_assets,
#    then remove those directories only when empty.
# Only these two patch directories are touched; other game/*.rpy / *.rpyc are never touched.
# Idempotent: if the manifest is already gone, cleanup continues and exits 0.
param(
    [string]$Manifest = (Join-Path $PSScriptRoot "a11y_manifest.json"),
    [switch]$Force
)

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

function Get-A11ySha256([string]$Path) {
    if ($null -ne (Get-Command Get-FileHash -ErrorAction SilentlyContinue)) {
        return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLower()
    }
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $stream = [System.IO.File]::OpenRead($Path)
        try {
            $bytes = $sha.ComputeHash($stream)
        } finally {
            $stream.Dispose()
        }
    } finally {
        $sha.Dispose()
    }
    return ([System.BitConverter]::ToString($bytes) -replace "-", "").ToLower()
}

$patchRels = @("game\a11y_platform", "game\a11y_assets")
$selfPath = Join-Path $root "uninstall.ps1"
$manifestWasSpecified = $PSBoundParameters.ContainsKey("Manifest")
$removed = 0
$skipped = 0
$failed = 0
$manifestExists = Test-Path -LiteralPath $Manifest -PathType Leaf

if ($manifestExists) {
    try {
        $plan = Get-Content -LiteralPath $Manifest -Raw -Encoding UTF8 | ConvertFrom-Json
    } catch {
        Write-Host "Cannot parse manifest: $Manifest ($($_.Exception.Message))" -ForegroundColor Red
        exit 2
    }

    foreach ($entry in @($plan.files)) {
        if ($null -eq $entry -or [string]::IsNullOrWhiteSpace($entry.path)) { continue }
        $rel = $entry.path -replace '/', '\'
        $full = Join-Path $root $rel
        # Keep the uninstaller until the end: the user may need it again with -Force.
        if ($full -ieq $selfPath) { continue }
        if (-not (Test-Path -LiteralPath $full -PathType Leaf)) {
            Write-Host "Already absent: $rel"
            continue
        }
        try {
            $hash = Get-A11ySha256 $full
        } catch {
            Write-Host "Cannot hash: $rel ($($_.Exception.Message))" -ForegroundColor Yellow
            $failed++
            continue
        }
        if ($hash -ne ([string]$entry.sha256).ToLower() -and -not $Force) {
            Write-Host "Modified, kept: $rel" -ForegroundColor Yellow
            $skipped++
            continue
        }
        try {
            Remove-Item -LiteralPath $full -Force
            Write-Host "Deleted: $rel"
            $removed++
        } catch {
            Write-Host "Delete failed: $rel ($($_.Exception.Message))" -ForegroundColor Red
            $failed++
        }
    }
} elseif ($manifestWasSpecified) {
    Write-Host "Manifest not found: $Manifest" -ForegroundColor Red
    exit 2
} else {
    Write-Host "Manifest already absent (maybe uninstalled before); continuing directory cleanup." -ForegroundColor Yellow
}

foreach ($patchRel in $patchRels) {
    $patchDir = Join-Path $root $patchRel
    if (-not (Test-Path -LiteralPath $patchDir -PathType Container)) {
        Write-Host "Already absent: $patchRel"
        continue
    }
    try {
        $rpycs = @(Get-ChildItem -LiteralPath $patchDir -Filter "*.rpyc" -File -Force)
    } catch {
        Write-Host "Cannot list directory: $patchRel ($($_.Exception.Message))" -ForegroundColor Red
        $failed++
        $rpycs = @()
    }
    foreach ($file in $rpycs) {
        try {
            Remove-Item -LiteralPath $file.FullName -Force
            Write-Host "Deleted cache: $patchRel\$($file.Name)"
            $removed++
        } catch {
            Write-Host "Delete failed: $patchRel\$($file.Name) ($($_.Exception.Message))" -ForegroundColor Red
            $failed++
        }
    }
    try {
        $left = @(Get-ChildItem -LiteralPath $patchDir -Force)
    } catch {
        $left = @($null)
        $failed++
    }
    if ($left.Count -eq 0) {
        try {
            Remove-Item -LiteralPath $patchDir -Force
            Write-Host "Deleted empty directory: $patchRel"
        } catch {
            Write-Host "Cannot remove directory: $patchRel ($($_.Exception.Message))" -ForegroundColor Red
            $failed++
        }
    } else {
        $names = ($left | ForEach-Object { $_.Name }) -join ", "
        Write-Host "Directory not empty, kept: $patchRel (left: $names)" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "Done: removed $removed, skipped $skipped, failed $failed."

$dirsLeft = $false
foreach ($patchRel in $patchRels) {
    if (Test-Path -LiteralPath (Join-Path $root $patchRel)) { $dirsLeft = $true }
}
if ($manifestExists -and $skipped -eq 0 -and $failed -eq 0 -and -not $dirsLeft) {
    $logPath = Join-Path $root "a11y_speech.log"
    if (Test-Path -LiteralPath $logPath -PathType Leaf) {
        Remove-Item -LiteralPath $logPath -Force
        Write-Host "Deleted: a11y_speech.log"
    }
    $selfManifest = Join-Path $root "a11y_manifest.json"
    if ((Test-Path -LiteralPath $selfManifest -PathType Leaf) -and
        ((Resolve-Path -LiteralPath $selfManifest).Path -eq (Resolve-Path -LiteralPath $Manifest).Path)) {
        Remove-Item -LiteralPath $selfManifest -Force
        Write-Host "Deleted: a11y_manifest.json"
        $planPath = Join-Path $root "deploy_plan.json"
        if (Test-Path -LiteralPath $planPath -PathType Leaf) {
            Remove-Item -LiteralPath $planPath -Force
            Write-Host "Deleted: deploy_plan.json"
        }
        if (Test-Path -LiteralPath $selfPath -PathType Leaf) {
            Remove-Item -LiteralPath $selfPath -Force
            Write-Host "Deleted: uninstall.ps1"
        }
    }
}
if ($failed -gt 0) { exit 1 }
exit 0
