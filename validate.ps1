<#
.SYNOPSIS
  Checks the YAML frontmatter of SKILL.md before a release. Exit 0 when it passes, 1 with one line per problem.

.DESCRIPTION
  Run on its own, or let deploy.ps1 run it: deploy.ps1 stops before building or copying anything when this fails.
  Checks (copied from open-notebook, ONBS-US0351, for TP-US0735 AC 10):
    - the file starts with a --- line and the frontmatter ends with one;
    - every one-line value is strict YAML: a plain (unquoted) value must not hold ": ", end with ":",
      start with an indicator character or contain " #"; Buzz drops a skill whose frontmatter does not
      parse without a word, while Claude Code and Grok load it anyway (no-synced-folder-links, NSFL-US0251).
      Windows PowerShell 5.1 has no YAML parser, so these rules are what a one-line plain value breaks;
      a quoted value is always safe. The check is the one in market-data/deploy.ps1 (MD-US0256);
    - only the top-level keys the Agent Skills specification defines: name, description, license,
      compatibility, metadata, allowed-tools;
    - name: 1-64 characters, lowercase letters, digits and single hyphens, equal to -Name (the folder
      the skill is deployed to);
    - description: present, not empty, at most 1024 characters after unquoting;
    - metadata.version: present, in double quotes, of the form x.y.z (deploy.ps1 reads it);
    - SKILL.md under 500 lines.
  Non-interactive; reads SKILL.md only.

.PARAMETER Path
  The SKILL.md to check. Default: SKILL.md next to this script.

.PARAMETER Name
  The skill's folder name. Default: trading-partner.

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\validate.ps1 -Path .\SKILL.md
.EXAMPLE
  pwsh -File ./validate.ps1 -Path ./SKILL.md -Name trading-partner
#>
[CmdletBinding()]
param(
  [string]$Path = "",
  [string]$Name = "trading-partner"
)

$ErrorActionPreference = "Stop"

# Windows PowerShell 5.1 can leave $PSScriptRoot empty in a param default (Sol, PR1-24),
# so the default is resolved here.
if (-not $Path) {
  $root = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
  $Path = Join-Path $root "SKILL.md"
}

function Get-Unquoted([string]$Value) {
  # Undo YAML quoting of a one-line value, enough to measure its length.
  if ($Value.Length -ge 2 -and $Value.StartsWith('"') -and $Value.EndsWith('"')) {
    return $Value.Substring(1, $Value.Length - 2).Replace('\"', '"').Replace('\\', '\')
  }
  if ($Value.Length -ge 2 -and $Value.StartsWith("'") -and $Value.EndsWith("'")) {
    return $Value.Substring(1, $Value.Length - 2).Replace("''", "'")
  }
  return $Value
}

function Get-QuotedProblem([string]$Inner) {
  # YAML 1.2.2, 5.7: the escapes a double-quoted scalar may hold. Anything else is a parse error,
  # and so is a bare double quote inside the value (TP-US0735, Sol's review PR1-08).
  $simple = "0abt`tnvfre `"/\\N_LP"
  $i = 0
  while ($i -lt $Inner.Length) {
    $c = $Inner[$i]
    if ($c -eq '"') { return "an unescaped double quote inside the value" }
    if ($c -eq '\') {
      if ($i + 1 -ge $Inner.Length) { return "a backslash at the end of the value" }
      $n = [string]$Inner[$i + 1]
      $hexLength = switch -CaseSensitive ($n) { 'x' { 2 } 'u' { 4 } 'U' { 8 } default { 0 } }
      if ($hexLength -gt 0) {
        $hex = if ($i + 2 + $hexLength -le $Inner.Length) { $Inner.Substring($i + 2, $hexLength) } else { "" }
        if ($hex -cnotmatch '^[0-9A-Fa-f]+$' -or $hex.Length -ne $hexLength) {
          return "invalid escape '\$n' (needs $hexLength hex digits)"
        }
        $i += 2 + $hexLength
        continue
      }
      if ($simple.IndexOf([char]$n) -lt 0) { return "invalid escape '\$n'; YAML allows only the escapes in its spec, section 5.7" }
      $i += 2
      continue
    }
    $i++
  }
  return $null
}

function Get-SkillProblems([string]$File, [string]$Folder) {
  if (-not (Test-Path -LiteralPath $File)) { return @("$File does not exist") }
  $lines = @(Get-Content -LiteralPath $File -Encoding UTF8)
  if ($lines.Count -eq 0 -or $lines[0].TrimEnd() -ne "---") { return @("the file does not start with a --- line") }
  $end = -1
  for ($i = 1; $i -lt $lines.Count; $i++) { if ($lines[$i].TrimEnd() -eq "---") { $end = $i; break } }
  if ($end -lt 0) { return @("no closing --- line after the frontmatter") }

  $problems = @()
  $top = @{}
  $metadata = @{}
  $section = ""
  for ($i = 1; $i -lt $end; $i++) {
    $line = $lines[$i]
    if ($line.Trim() -eq "" -or $line.TrimStart().StartsWith("#")) { continue }
    if ($line -match '^(\s*)([A-Za-z0-9_.-]+):(\s+(.*))?$') {
      $indent = $Matches[1]
      $key = $Matches[2]
      $value = "$($Matches[4])".Trim()
      if ($indent -eq "") {
        if ($top.ContainsKey($key)) { $problems += "line $($i + 1): key '$key' appears twice" }
        $top[$key] = $value
        $section = $key
      } elseif ($section -eq "metadata") {
        $metadata[$key] = $value
      }
      if ($value -eq "" -or $value -match '^["''|>]') {
        if ($value -match '^"' -and -not ($value.Length -ge 2 -and $value.EndsWith('"'))) {
          $problems += "line $($i + 1) ($key): the double-quoted value does not end on this line with a closing quote"
        } elseif ($value -match '^"') {
          $quoted = Get-QuotedProblem $value.Substring(1, $value.Length - 2)
          if ($quoted) { $problems += "line $($i + 1) ($key): $quoted" }
        } elseif ($value -match "^'") {
          # YAML 1.2.2, 7.3.1: a single-quoted scalar ends with ' and escapes ' only as '' (PR1-10).
          if (-not ($value.Length -ge 2 -and $value.EndsWith("'"))) {
            $problems += "line $($i + 1) ($key): the single-quoted value does not end on this line with a closing quote"
          } elseif ($value.Substring(1, $value.Length - 2).Replace("''", "") -match "'") {
            $problems += "line $($i + 1) ($key): a single quote inside a single-quoted value must be doubled ('')"
          }
        }
        continue
      }
      if ($value -match ': ' -or $value -match ':$' -or $value -match '^([\[\]{}&*!%@`#,]|[-?:](\s|$))') {
        $problems += "line $($i + 1) ($key): put the value in double quotes; a plain YAML value cannot hold ': ', end with ':' or start with an indicator character"
      } elseif ($value -match ' #') {
        $problems += "line $($i + 1) ($key): put the value in double quotes; YAML reads ' #' as the start of a comment and cuts the value there"
      }
    } else {
      $problems += "line $($i + 1): not a 'key: value' line; keep every frontmatter value on one line"
    }
  }

  $allowed = @("name", "description", "license", "compatibility", "metadata", "allowed-tools")
  foreach ($key in $top.Keys) {
    if ($allowed -notcontains $key) { $problems += "unknown top-level key '$key'; allowed: $($allowed -join ', ')" }
  }

  if (-not $top.ContainsKey("name")) {
    $problems += "no top-level 'name:' key"
  } else {
    $skillName = Get-Unquoted $top["name"]
    if ($skillName -notmatch '^[a-z0-9]+(-[a-z0-9]+)*$' -or $skillName.Length -gt 64) {
      $problems += "name '$skillName': 1-64 characters, lowercase letters, digits and single hyphens, no hyphen at either end"
    }
    if ($skillName -ne $Folder) { $problems += "name '$skillName' does not match the folder name '$Folder'" }
  }

  if (-not $top.ContainsKey("description")) {
    $problems += "no top-level 'description:' key"
  } else {
    $description = Get-Unquoted $top["description"]
    if ($description.Trim() -eq "") { $problems += "description is empty" }
    if ($description.Length -gt 1024) { $problems += "description is $($description.Length) characters; the limit is 1024" }
  }

  if (-not $metadata.ContainsKey("version")) {
    $problems += "no 'version:' under metadata"
  } elseif ($metadata["version"] -notmatch '^"\d+\.\d+\.\d+"$') {
    $problems += "metadata version $($metadata["version"]) must be in double quotes and look like ""1.2.3"""
  }

  if ($lines.Count -ge 500) { $problems += "SKILL.md has $($lines.Count) lines; keep it under 500 and move detail to references/" }
  return $problems
}

$found = @(Get-SkillProblems $Path $Name)
if ($found.Count) {
  Write-Output "SKILL.md check failed ($Path):"
  $found | ForEach-Object { Write-Output "  $_" }
  exit 1
}
Write-Output "SKILL.md check passed ($Path)"
exit 0
