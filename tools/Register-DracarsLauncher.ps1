param(
    [string]$InstallRoot = (Join-Path $env:LOCALAPPDATA 'Programs/Dracars3MFWorkbench/managed'),
    [string]$LauncherHome = (Join-Path $env:LOCALAPPDATA 'DracarsTaskbar')
)
$ErrorActionPreference = 'Stop'
$folder = Join-Path $LauncherHome 'Dashboards'
if (!(Test-Path -LiteralPath $folder -PathType Container)) { throw 'Dracars Launcher dashboard folder is missing.' }
if (!(Test-Path -LiteralPath (Join-Path $InstallRoot 'current.json'))) { throw 'Install the managed Workbench first.' }
$entry = Join-Path $InstallRoot 'open.py'
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'open_installed_workbench.py') -Destination $entry
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut((Join-Path $folder 'Dracars 3MF Workbench.lnk'))
$link.TargetPath = (Get-Command pythonw.exe).Source
$link.Arguments = '"{0}" --root "{1}"' -f $entry, $InstallRoot
$link.WorkingDirectory = $InstallRoot
$link.Description = 'Convert and prepare 3MF projects locally'
$link.Save()
