<#
.SYNOPSIS
  Regenerate the Pyreverse artifacts under docs\codemap (dot / mmd / svg).

.DESCRIPTION
  Most backend directories have no __init__.py (implicit namespace packages), and
  pyreverse fails when it is given such a directory. So this script passes an
  explicit list of .py files together with --source-roots . instead.

  Place this file at: ruoyi-fastapi-backend\docs\codemap\generate.ps1
  It can be run from any directory.

.EXAMPLE
  .\docs\codemap\generate.ps1                          # all modules, all formats
  .\docs\codemap\generate.ps1 -Module admin,task       # selected modules
  .\docs\codemap\generate.ps1 -Module admin -Format dot
  .\docs\codemap\generate.ps1 -Module admin -PyreverseArgs '-k'   # class names only

.NOTES
  Requires pylint (pyreverse) in the active virtual environment.
  Graphviz 'dot' is only needed for the svg format.
  To add or change a module, edit the $modules table below.
#>
param(
    [string[]]$Module = @(),
    [ValidateSet('dot', 'svg', 'mmd')]
    [string[]]$Format = @('dot', 'svg', 'mmd'),
    [string[]]$PyreverseArgs = @()
)

$ErrorActionPreference = 'Stop'

# Backend root = two levels above this script (docs\codemap -> backend root)
$backend = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $backend

# Module table. Paths: directories (scanned recursively for *.py) or single files.
# Exclude: path prefixes (relative to the backend root) to leave out.
$modules = [ordered]@{
    'infrastructure' = @{ Paths = @('common', 'utils', 'exceptions', 'middlewares', 'config'); Exclude = @('config\scheduler') }
    'scheduler'      = @{ Paths = @('config\scheduler'); Exclude = @() }
    'admin'          = @{ Paths = @('module_admin'); Exclude = @() }
    'identity'       = @{ Paths = @('module_identity'); Exclude = @() }
    'generator'      = @{ Paths = @('module_generator'); Exclude = @('module_generator\templates') }
    'plugin'         = @{ Paths = @('module_plugin'); Exclude = @() }
    'plugin-core'    = @{ Paths = @('plugins\core'); Exclude = @() }
    'task'           = @{ Paths = @('module_task'); Exclude = @() }
    'cli'            = @{ Paths = @('cli'); Exclude = @() }
    'application'    = @{ Paths = @('app.py', 'server.py', 'sub_applications'); Exclude = @() }
}

function Get-SourceFiles($spec) {
    $files = foreach ($p in $spec.Paths) {
        if (Test-Path $p -PathType Container) {
            Get-ChildItem $p -Recurse -Filter *.py -File
        } else {
            Get-Item $p
        }
    }
    $files = @($files | Where-Object { $_.FullName -notmatch '\\__pycache__\\' })
    foreach ($ex in $spec.Exclude) {
        $prefix = (Join-Path $backend $ex) + '\'
        $files = @($files | Where-Object {
            -not $_.FullName.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)
        })
    }
    $files | ForEach-Object { '.\' + $_.FullName.Substring($backend.Length + 1) }
}

function Invoke-Pyreverse([string]$fmt, [string]$name, [string[]]$files) {
    $out = "docs\codemap\$fmt\$name"
    New-Item -ItemType Directory -Force $out | Out-Null
    & pyreverse -o $fmt -d $out -p $name --source-roots . @PyreverseArgs @files
    if ($LASTEXITCODE -ne 0) { throw "pyreverse failed: module=$name format=$fmt" }
}

# Resolve the module names to process
$names = if ($Module.Count -gt 0) { $Module } else { @($modules.Keys) }
foreach ($n in $names) {
    if (-not $modules.Contains($n)) {
        throw "Unknown module '$n'. Valid modules: $($modules.Keys -join ', ')"
    }
}

# Warn when the source tree has uncommitted changes (the recorded commit would not match)
$allPaths = @($names | ForEach-Object { $modules[$_].Paths } | Select-Object -Unique)
$dirty = git status --porcelain -- @allPaths
if ($dirty) {
    Write-Warning 'Uncommitted changes under the source paths: the commit recorded in README will not exactly match these diagrams.'
}

$hasDot = [bool](Get-Command dot -ErrorAction SilentlyContinue)

foreach ($name in $names) {
    $files = @(Get-SourceFiles $modules[$name])
    if ($files.Count -eq 0) { throw "No .py files found for module '$name'" }
    if (($files -join ' ').Length -gt 30000) {
        throw "Module '$name' has too many files for one command line; split it into smaller modules in the table."
    }
    Write-Host "== $name ($($files.Count) files)"

    foreach ($fmt in 'dot', 'mmd') {
        if ($Format -contains $fmt) { Invoke-Pyreverse $fmt $name $files }
    }

    if ($Format -contains 'svg') {
        if (-not $hasDot) {
            Write-Warning 'Graphviz dot not found; skipping svg. Install: winget install Graphviz.Graphviz'
        } else {
            $svgDir = "docs\codemap\svg\$name"
            New-Item -ItemType Directory -Force $svgDir | Out-Null
            foreach ($kind in 'classes', 'packages') {
                $src = "docs\codemap\dot\$name\${kind}_$name.dot"
                if (Test-Path $src) {
                    & dot -Tsvg $src -o "$svgDir\${kind}_$name.svg"
                    if ($LASTEXITCODE -ne 0) { throw "dot failed: $src" }
                } else {
                    Write-Warning "Missing $src (generate dot first)"
                }
            }
        }
    }
}

# Rows to paste into the README "generation info" table
$branch = (git branch --show-current)
$sha = (git rev-parse --short HEAD)
$date = Get-Date -Format 'yyyy-MM-dd'
$verOutput = & pyreverse --version 2>&1
if ($LASTEXITCODE -ne 0) { throw 'pyreverse --version failed' }
$ver = @($verOutput | Where-Object { $_ -match '^pylint\s+\S+' } | Select-Object -First 1)
if ($ver.Count -ne 1) { throw "Could not parse pylint version from pyreverse --version: $($verOutput -join ' | ')" }
$ver = $ver[0].Trim()
$latest = -join ([char]0x6700, [char]0x65B0)   # the word "latest" in Chinese
Write-Host ''
Write-Host 'Paste into the README generation-info table:'
foreach ($name in $names) {
    Write-Host ('| {0} | `{1}` | `{2}` | `{3}` | `{4}` | {5} |' -f $name, $branch, $sha, $date, $ver, $latest)
}
