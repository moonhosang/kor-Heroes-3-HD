# Heroes of Might & Magic III HD Edition - Korean patch @VER@
# This file only starts the installer. Everything else is in setup.cs (readable source, compiled here with the C# compiler that Windows already has).
# No modules, no runtimes, nothing else is installed.
$ErrorActionPreference = 'Stop'
$ver = '@VER@'
$hash = @{ 'setup.cs' = '@CS@'; 'data.bin' = '@DATA@' }
$url = "https://github.com/moonhosang/kor-Heroes-3-HD/releases/download/$ver"
function Get-Sha($p) { $s = [Security.Cryptography.SHA256]::Create(); $f = [IO.File]::OpenRead($p); try { [BitConverter]::ToString($s.ComputeHash($f)).Replace('-', '') } finally { $f.Close() } }
$dir = $PSScriptRoot
if (-not $dir -or -not (Test-Path -LiteralPath (Join-Path $dir 'setup.cs'))) {
    $dir = Join-Path ([IO.Path]::GetTempPath()) "h3ko-$ver"
    [void][IO.Directory]::CreateDirectory($dir)
    try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]3072 } catch { }
    foreach ($n in 'setup.cs', 'data.bin', 'install.ps1') {
        $to = Join-Path $dir $n
        if ($hash[$n] -and (Test-Path -LiteralPath $to) -and (Get-Sha $to) -eq $hash[$n]) { continue }
        Write-Host "Downloading $n ..."
        $w = New-Object Net.WebClient
        try { $w.Proxy.Credentials = [Net.CredentialCache]::DefaultCredentials } catch { }
        try { $w.DownloadFile("$url/$n", $to) }
        catch { Write-Host "Download failed: $($_.Exception.Message)" -ForegroundColor Red; Write-Host "Get the zip file from https://github.com/moonhosang/kor-Heroes-3-HD/releases and run the .cmd file in it."; return }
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
