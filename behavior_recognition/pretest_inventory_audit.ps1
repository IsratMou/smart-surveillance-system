$ErrorActionPreference = 'Stop'

$root = (Get-Location).Path
$data = Join-Path $root 'data\ucf_crime'
if (-not (Test-Path -LiteralPath $data -PathType Container)) {
    throw "Run this from the behavior_recognition project root; missing: $data"
}

Write-Output '=== READ-ONLY PRE-TEST INVENTORY AUDIT ==='
Write-Output "Project root: $root"
Write-Output 'No video files will be opened; no GPU, tensorization, inference, or scoring.'

# 1) Recipe-lock artefact pin
Write-Output "`n=== RECIPE LOCK ==="
$lockDir = Join-Path $root 'reports'
$lock = Get-ChildItem -LiteralPath $lockDir -Filter 'A2_recipe_lock*' -File -ErrorAction SilentlyContinue |
    Select-Object -First 1
if ($null -eq $lock) {
    Write-Output 'RECIPE_LOCK: MISSING'
} else {
    Write-Output ("File: {0}" -f $lock.FullName)
    Write-Output ("Bytes: {0}" -f $lock.Length)
    $lockHash = (Get-FileHash -LiteralPath $lock.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    Write-Output ("SHA256: {0}" -f $lockHash)
    if ($lockHash -eq '55156c4d33e085eb919a1ac87855d29e85ced418ab6f74f15cc1b7111d6fc0bd') {
        Write-Output 'RECIPE_LOCK_PIN: PASS'
    } else {
        Write-Output 'RECIPE_LOCK_PIN: FAIL — do not score; investigate before proceeding'
    }
}

# 2) Exact checkpoint identity (read-only hash)
Write-Output "`n=== PINNED A2 CHECKPOINT ==="
$runDir = Get-ChildItem -LiteralPath (Join-Path $root 'runs') -Directory -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -eq 'fold1_abl_v1_a2_backbone_lr3e5' } |
    Select-Object -First 1
if ($null -eq $runDir) {
    Write-Output 'CHECKPOINT: RUN DIRECTORY MISSING'
} else {
    $ckpt = Get-ChildItem -LiteralPath $runDir.FullName -Filter 'best.pt' -File -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($null -eq $ckpt) {
        Write-Output 'CHECKPOINT: best.pt MISSING'
    } else {
        Write-Output ("Bytes: {0}; expected 349315387" -f $ckpt.Length)
        $actual = (Get-FileHash -LiteralPath $ckpt.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        Write-Output ("SHA256: {0}" -f $actual)
        if ($ckpt.Length -eq 349315387 -and $actual -eq '95e3cf674571926b2fdef513c681527f9bc6a130b0f0c935f1593e79babf49b2') {
            Write-Output 'CHECKPOINT_PIN: PASS'
        } else {
            Write-Output 'CHECKPOINT_PIN: FAIL — do not score; investigate before proceeding'
        }
    }
}

# 3) Raw data folder names + video-file counts only (no file contents are read)
Write-Output "`n=== RAW VIDEO FOLDER INVENTORY (NAMES/COUNTS ONLY) ==="
$raw = Join-Path $data 'raw'
if (Test-Path -LiteralPath $raw -PathType Container) {
    Get-ChildItem -LiteralPath $raw -Directory -Force | ForEach-Object {
        $folder = $_
        $n = (Get-ChildItem -LiteralPath $folder.FullName -Recurse -File -ErrorAction SilentlyContinue |
            Where-Object { $_.Extension -match '^\.(mp4|avi|mkv|mov|mpeg|mpg)$' }).Count
        [pscustomobject]@{ Folder = $folder.Name; VideoFiles = $n; Path = $folder.FullName }
    } | Format-Table -AutoSize
} else {
    Write-Output 'RAW_DIRECTORY: MISSING'
}

# 4) Metadata/manifest/download inventory (filenames and sizes only; no sidecar contents opened)
Write-Output "`n=== SPLIT / LABEL / MANIFEST CANDIDATE FILES ==="
$scanDirs = @('downloads','metadata','manifests') | ForEach-Object { Join-Path $data $_ }
$found = @()
foreach ($dir in $scanDirs) {
    if (Test-Path -LiteralPath $dir -PathType Container) {
        $found += Get-ChildItem -LiteralPath $dir -Recurse -File -Force -ErrorAction SilentlyContinue |
            Where-Object {
                $_.Extension -match '^\.(txt|csv|json|yaml|yml|tsv|zip|7z|gz)$' -and
                $_.Name -match '(?i)(test|testing|split|label|annotation|manifest|ucf|anomaly)'
            } |
            Select-Object @{Name='Area';Expression={ Split-Path -Leaf $dir }},Name,Length,FullName
    }
}
if ($found.Count -gt 0) {
    $found | Sort-Object Area,FullName | Format-Table -AutoSize
} else {
    Write-Output 'No matching sidecar/archive filenames found in downloads, metadata, or manifests.'
}

# 5) Any directory explicitly named like a test split, anywhere under the dataset root
Write-Output "`n=== TEST-NAMED DIRECTORIES (NAMES ONLY) ==="
$testDirs = Get-ChildItem -LiteralPath $data -Directory -Recurse -Force -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -match '(?i)(^|[-_ ])(test|testing)([-_ ]|$)' } |
    Select-Object Name,FullName
if ($testDirs) { $testDirs | Format-Table -AutoSize } else { Write-Output 'No test-named directory found under data\ucf_crime.' }

Write-Output "`n=== END: INVENTORY ONLY; OFFICIAL TEST NOT OPENED OR SCORED ==="
