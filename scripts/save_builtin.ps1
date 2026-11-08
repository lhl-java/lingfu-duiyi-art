param(
    [Parameter(Mandatory=$true)][string]$Source,
    [Parameter(Mandatory=$true)][string]$Target,
    [Parameter(Mandatory=$true)][string]$Prompt,
    [Parameter(Mandatory=$true)][string]$CallId,
    [string[]]$References = @(),
    [switch]$Transparent
)
$ErrorActionPreference = 'Stop'
$projectRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$targetPath = [System.IO.Path]::GetFullPath((Join-Path $projectRoot $Target))
if (-not $targetPath.StartsWith($projectRoot + [System.IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) { throw 'Target escapes project' }
$nativeFile = Get-Item -LiteralPath $Source
if (Test-Path -LiteralPath $targetPath) {
    if ((Get-FileHash -LiteralPath $targetPath).Hash -ne (Get-FileHash -LiteralPath $Source).Hash) { throw 'Version path already contains a different image' }
} else {
    New-Item -ItemType Directory -Path (Split-Path -Parent $targetPath) -Force | Out-Null
    Copy-Item -LiteralPath $Source -Destination $targetPath
}
$createdEastern = [System.TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([DateTimeOffset]::new($nativeFile.CreationTimeUtc), 'Eastern Standard Time').ToString('o')
$recordArgs = @('-X','utf8','-B',(Join-Path $PSScriptRoot 'record_image.py'),$Target,'--prompt',$Prompt,'--source-path',$nativeFile.FullName,'--call-id',$CallId,'--generated-at',$createdEastern)
if ($Transparent) { $recordArgs += '--transparent' }
foreach ($ref in $References) { $recordArgs += @('--reference',$ref) }
Push-Location -LiteralPath $projectRoot
try {
    & 'C:\Users\luyua\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' @recordArgs
    if ($LASTEXITCODE -ne 0) { throw 'Generation record failed' }
} finally {
    Pop-Location
}
