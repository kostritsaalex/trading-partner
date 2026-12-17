<#
.SYNOPSIS
  Releases the trading-partner skill to every place its agents look.

.DESCRIPTION
  Run from a clean, pushed working tree after the release commit (see README.md, "Release").
  Copied from open-notebook/deploy.ps1 (ONBS-US0351), itself adapted from market-data/deploy.ps1, in TP-US0735.
  1. Runs validate.ps1 on SKILL.md and checks an existing ~\.claude\skills link; stops before
     anything is built or copied when either fails.
  2. Builds trading-partner-skill-<version>.zip for the Claude account upload.
  3. Copies the same files to the shared Windows agents folder (~\.agents\skills\trading-partner),
     which Codex, Grok, Qwen Code, Kimi Code and Antigravity read, and to the Buzz workspace skills folder
     (~\.buzz\.agents\skills\trading-partner), which buzz-agent.exe reads (DeepSeek, Kimi, Qwen, Gemini).
     Compares hashes file by file in both.
  4. Makes sure Claude Code on Windows without the account sync (the Claude agents in Buzz) sees the
     skill: ~\.claude\skills\trading-partner is a junction to the agents folder. Creates it when missing;
     never replaces or deletes anything already there.
  No WSL step: Alex decided on 2026-12-17 that this skill is not deployed to WSL (TP-US0735).
  Only SKILL.md and references\ are deployed, never README.md, evals\, validate.ps1 or this script:
  an agent under test can read anything inside the package, including the pass criteria.
  Nothing is deleted. Files in the target that are not part of the release are listed as EXTRA.

.EXAMPLE
  .\deploy.ps1
.EXAMPLE
  .\deploy.ps1 -AllowDirty   # test run on uncommitted changes; never for a release
#>
[CmdletBinding()]
param(
  [string]$Name = "trading-partner",
  [string]$Target = (Join-Path $HOME ".agents\skills\trading-partner"),
  [string]$BuzzTarget = (Join-Path $HOME ".buzz\.agents\skills\trading-partner"),
  [string]$OutDir = (Join-Path $HOME "Downloads"),
  [string]$ClaudeLink = (Join-Path $HOME ".claude\skills\trading-partner"),
  [switch]$AllowDirty
)

$ErrorActionPreference = "Stop"
$repo = $PSScriptRoot
Set-Location $repo

# 1. The release must be committed and pushed, so every target gets the same commit.
$dirty = git status --porcelain
if ($dirty -and -not $AllowDirty) {
  throw "Uncommitted changes in $repo. Commit and push first (or pass -AllowDirty for a test run)."
}
git fetch --quiet origin
if ($LASTEXITCODE -ne 0) { throw "git fetch failed; cannot check that the release is pushed." }
$ahead = git rev-list --count '@{u}..HEAD'
if ($ahead -ne "0" -and -not $AllowDirty) { throw "$ahead commit(s) not pushed. Push first." }
$commit = (git rev-parse HEAD).Trim()
$short = $commit.Substring(0, 7)

# 1b. The frontmatter must pass validate.ps1 (strict YAML, allowed keys, name, description length,
#     version). Nothing is built or copied when it fails (TP-US0735, AC 10).
& (Join-Path $repo "validate.ps1") -Path (Join-Path $repo "SKILL.md") -Name $Name
if ($LASTEXITCODE -ne 0) { throw "validate.ps1 failed; nothing was built or copied." }

$versionMatch = Select-String -Path (Join-Path $repo "SKILL.md") -Pattern '^\s*version:\s*"([^"]+)"' | Select-Object -First 1
if (-not $versionMatch) { throw "No metadata version found in SKILL.md." }
$version = $versionMatch.Matches[0].Groups[1].Value

# 1c. A wrong Claude Code link must stop the release before anything is built or copied, so the
#     targets never end up on different trees (TP-US0735, Sol's review PR1-09).
$targetFull = [System.IO.Path]::GetFullPath($Target).TrimEnd('\')
if (Test-Path -LiteralPath $ClaudeLink) {
  $existing = Get-Item -LiteralPath $ClaudeLink -Force
  $existingTarget = @($existing.Target) | Select-Object -First 1
  if (-not $existing.LinkType -or -not $existingTarget -or
      ([System.IO.Path]::GetFullPath($existingTarget).TrimEnd('\') -ne $targetFull)) {
    $found = if ($existing.LinkType) { "a $($existing.LinkType) to $existingTarget" } else { "a plain folder or file" }
    throw "$ClaudeLink is $found, not a junction to $targetFull. Fix it by hand; nothing was built or copied."
  }
}

# 2. The deployed file set, as paths relative to the repository, with forward slashes.
$files = @("SKILL.md")
foreach ($dir in @("references")) {
  Get-ChildItem -Path (Join-Path $repo $dir) -Recurse -File |
    ForEach-Object { $files += $_.FullName.Substring($repo.Length + 1).Replace("\", "/") }
}

# 3. ZIP with forward-slash entry names under trading-partner/ (Compress-Archive in
#    Windows PowerShell 5.1 writes backslashes, which other tools read as part of the file name).
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$zipPath = Join-Path $OutDir "$Name-skill-$version.zip"
if (Test-Path $zipPath) { Remove-Item $zipPath }
$zip = [System.IO.Compression.ZipFile]::Open($zipPath, [System.IO.Compression.ZipArchiveMode]::Create)
try {
  foreach ($rel in $files) {
    $source = Join-Path $repo ($rel.Replace("/", "\"))
    [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $source, "$Name/$rel") | Out-Null
  }
} finally {
  $zip.Dispose()
}

# 4. Copy to every copy target and compare hashes.
$copyTargets = @($Target, $BuzzTarget)
$diffs = 0
$targetOk = @{}
foreach ($dir in $copyTargets) {
  $okCount = 0
  foreach ($rel in $files) {
    $source = Join-Path $repo ($rel.Replace("/", "\"))
    $dest = Join-Path $dir ($rel.Replace("/", "\"))
    New-Item -ItemType Directory -Force -Path (Split-Path $dest -Parent) | Out-Null
    Copy-Item -LiteralPath $source -Destination $dest -Force
    $same = (Get-FileHash -LiteralPath $source).Hash -eq (Get-FileHash -LiteralPath $dest).Hash
    if ($same) { $okCount++ } else { $diffs++ }
    "{0}  {1}" -f $(if ($same) { "OK  " } else { "DIFF" }), $dest
  }
  $targetOk[$dir] = $okCount
  $expected = $files | ForEach-Object { $_.Replace("/", "\") }
  Get-ChildItem -Path $dir -Recurse -File | ForEach-Object {
    $rel = $_.FullName.Substring($dir.Length + 1)
    if ($expected -notcontains $rel) { "EXTRA {0}  (not part of the release; delete it by hand)" -f $_.FullName }
  }
}

# 5. Claude Code on Windows reads user skills from ~\.claude\skills, not from ~\.agents\skills.
#    A junction needs neither admin rights nor Developer Mode.
$linkState = "OK"
if (-not (Test-Path -LiteralPath $ClaudeLink)) {
  New-Item -ItemType Directory -Force -Path (Split-Path $ClaudeLink -Parent) | Out-Null
  New-Item -ItemType Junction -Path $ClaudeLink -Target $targetFull | Out-Null
  $linkState = "created"
} else {
  $item = Get-Item -LiteralPath $ClaudeLink -Force
  $pointsTo = @($item.Target) | Select-Object -First 1
  if (-not $item.LinkType -or -not $pointsTo -or
      ([System.IO.Path]::GetFullPath($pointsTo).TrimEnd('\') -ne $targetFull)) {
    $linkState = "PROBLEM: $ClaudeLink exists but is not a link to $targetFull; left as it is, fix it by hand"
  }
}
if ($linkState -notlike "PROBLEM*") {
  $seen = Join-Path $ClaudeLink "SKILL.md"
  if (-not (Test-Path -LiteralPath $seen) -or
      (Get-FileHash -LiteralPath $seen).Hash -ne (Get-FileHash -LiteralPath (Join-Path $repo "SKILL.md")).Hash) {
    $linkState = "PROBLEM: $seen does not match the release"
  }
}

Write-Output ""
Write-Output "Release $version, commit $short"
Write-Output "ZIP for the Claude account upload: $zipPath ($($files.Count) files)"
Write-Output "Windows agents folder: $Target, $($targetOk[$Target]) of $($files.Count) files OK"
Write-Output "Buzz agents folder: $BuzzTarget, $($targetOk[$BuzzTarget]) of $($files.Count) files OK"
Write-Output "Claude Code link: $ClaudeLink -> $Target, $linkState"
Write-Output ""
Write-Output "Still to do by hand:"
Write-Output "  1. Upload the ZIP to the Claude account (Customize > Skills); it replaces the previous version."
Write-Output "  2. Update README.md, Deploy targets, from each agent's own answer, never from this output."
if ($diffs -gt 0 -or $linkState -like "PROBLEM*") { exit 1 }
