param(
    [Parameter(Mandatory)]
    [string] $Install,
    [ValidateSet('Standard', 'PBR', 'Ultimate')]
    [string] $Edition = 'Standard',
    [ValidatePattern('^[-A-Za-z0-9_ ]+$')]
    [string] $ShowcaseWorld
)

$ErrorActionPreference = 'Stop'
$project = Split-Path $PSScriptRoot -Parent
$target = Get-Content -Raw -LiteralPath "$project\targets\1.21.1.json" | ConvertFrom-Json
$version = $target.minecraft_version
$game = Join-Path $project ("build\qa\client-" + $Edition.ToLowerInvariant())
$archiveName = "Everforged-64x-$Edition-$version-$($target.project_version)-preview.zip"
$archive = Join-Path $project "build\preview\$version\$($target.project_version)\$archiveName"
if (!(Test-Path -LiteralPath $archive -PathType Leaf)) {
    throw "Build the preview edition before launching."
}
$manifest = Get-Content -Raw -LiteralPath "$Install\versions\$version\$version.json" | ConvertFrom-Json
$java = Join-Path $Install "runtime\$($manifest.javaVersion.component)\windows-x64\$($manifest.javaVersion.component)\bin\javaw.exe"
$libraries = foreach ($library in $manifest.libraries) {
    if ($library.rules) {
        $allowed = $false
        foreach ($rule in $library.rules) {
            if ($rule.os.name -eq 'windows' -and $rule.os.arch -notin @('x86', 'arm64')) {
                $allowed = $rule.action -eq 'allow'
            }
        }
        if (!$allowed) { continue }
    }
    if ($library.downloads.artifact.path) {
        Join-Path "$Install\libraries" $library.downloads.artifact.path
    }
}
$classPath = @($libraries) + "$Install\versions\$version\$version.jar"
$missing = $classPath | Where-Object { !(Test-Path -LiteralPath $_ -PathType Leaf) }
if ($missing) { throw ($missing -join [Environment]::NewLine) }

New-Item -ItemType Directory -Path "$game\resourcepacks", "$game\natives" -Force | Out-Null
[IO.File]::WriteAllBytes("$game\resourcepacks\$archiveName", [IO.File]::ReadAllBytes($archive))
@(
    "resourcePacks:[`"vanilla`",`"file/$archiveName`"]"
    'incompatibleResourcePacks:[]'
    'renderDistance:8'
    'simulationDistance:5'
    'guiScale:2'
    'fullscreen:false'
    'pauseOnLostFocus:false'
    'onboardAccessibility:false'
) | Set-Content -LiteralPath "$game\options.txt" -Encoding utf8

$launch = [System.Diagnostics.ProcessStartInfo]::new($java)
$launch.WorkingDirectory = $game
$launch.UseShellExecute = $false
$launch.CreateNoWindow = $true
$arguments = @(
    '-Xmx3g', "-Duser.home=$game", "-Djava.library.path=$game\natives", "-Dorg.lwjgl.system.SharedLibraryExtractPath=$game\natives"
    '-cp', ($classPath -join ';'), $manifest.mainClass
    '--username', 'EverforgedQA', '--version', $version, '--gameDir', $game, '--assetsDir', "$Install\assets"
    '--assetIndex', $manifest.assetIndex.id, '--uuid', 'a6baced5-4584-38c6-8ab1-301dd4c1ebf7'
    '--accessToken', '0', '--userType', 'legacy', '--versionType', 'release', '--width', '1280', '--height', '720'
)
if ($ShowcaseWorld) {
    $arguments += @('--quickPlaySingleplayer', $ShowcaseWorld)
}
foreach ($argument in $arguments) { [void]$launch.ArgumentList.Add([string]$argument) }
$minecraft = [System.Diagnostics.Process]::Start($launch)
Write-Output "Minecraft $Edition QA process $($minecraft.Id). Game directory $game"
