# Heroes of Might & Magic III HD Edition - Korean patch 1.0
# This file only starts the installer. Everything else is in setup.cs (readable source, compiled here with the C# compiler that Windows already has).
# No modules, no runtimes, nothing else is installed.
$ErrorActionPreference = 'Stop'
$ver = '1.0'
$hash = @{ 'setup.cs' = 'C309EBB929FD30A3E312C9AD2C6DEF033BF696B326EC207795707F3A995329A5'; 'data.bin' = '503443C80D61E1AC0DA8ABDAAB31E7B6A37CC96E94227217CA2A1048F99D6B00' }
$url = "https://github.com/moonhosang/kor-Heroes-3-HD/raw/main/Heroes3HD_Korean_Patch_v$ver.zip"
function Get-Sha($p) { $s = [Security.Cryptography.SHA256]::Create(); $f = [IO.File]::OpenRead($p); try { [BitConverter]::ToString($s.ComputeHash($f)).Replace('-', '') } finally { $f.Close() } }
$dir = $PSScriptRoot
if (-not $dir -or -not (Test-Path -LiteralPath (Join-Path $dir 'setup.cs'))) {
    $dir = Join-Path ([IO.Path]::GetTempPath()) "h3ko-$ver"
    [void][IO.Directory]::CreateDirectory($dir)
    try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]3072 } catch { }
    $ok = Test-Path -LiteralPath (Join-Path $dir 'install.ps1')
    foreach ($n in $hash.Keys) { $p = Join-Path $dir $n; if (-not (Test-Path -LiteralPath $p) -or (Get-Sha $p) -ne $hash[$n]) { $ok = $false } }
    if (-not $ok) {
        Write-Host "Downloading Korean patch $ver (about 30 MB) ..."
        $zip = Join-Path $dir 'patch.zip'
        try {
            $w = New-Object Net.WebClient
            try { $w.Proxy.Credentials = [Net.CredentialCache]::DefaultCredentials } catch { }
            $w.DownloadFile($url, $zip)
            # ZipFile is part of .NET 4.5, which comes with Windows 8
            Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
            $z = [IO.Compression.ZipFile]::OpenRead($zip)
            try { foreach ($e in $z.Entries) { if ('setup.cs', 'data.bin', 'install.ps1' -contains $e.Name) { [IO.Compression.ZipFileExtensions]::ExtractToFile($e, (Join-Path $dir $e.Name), $true) } } } finally { $z.Dispose() }
            [IO.File]::Delete($zip)
        }
        catch { Write-Host "Download failed: $($_.Exception.Message)" -ForegroundColor Red; Write-Host "Get the zip file from https://github.com/moonhosang/kor-Heroes-3-HD and run the .cmd file in it."; return }
    }
}
foreach ($n in $hash.Keys) { if ((Get-Sha (Join-Path $dir $n)) -ne $hash[$n]) { Write-Host "$n is damaged. Please download it again." -ForegroundColor Red; return } }
# PowerShell 6+ has no Windows Forms by default, so hand over to the one built into Windows
if ($PSVersionTable.PSVersion.Major -gt 5) { & "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File (Join-Path $dir 'install.ps1') @args; return }
if (-not ('H3Ko.Setup' -as [type])) {
    $src = [IO.File]::ReadAllText((Join-Path $dir 'setup.cs'), [Text.Encoding]::UTF8)
    Add-Type -TypeDefinition $src -ReferencedAssemblies System.Windows.Forms, System.Drawing
}
$rc = [H3Ko.Setup]::Run($dir, [string[]]$args)
if ($args.Count) { exit $rc }
