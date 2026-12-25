# Use Windows PowerShell 5.1 or PowerShell 7 as the current user.
$ErrorActionPreference = "Stop"
$helper = Join-Path $PSScriptRoot "scripts\install_zip.py"
if (!(Test-Path -LiteralPath $helper)) { throw "Extract the complete ZIP first." }
function Find-FigurePython {
    $paths = @()
    foreach ($name in @("python.exe","python3.exe")) {
        $paths += @(Get-Command $name -CommandType Application -All -ErrorAction SilentlyContinue | ForEach-Object { $_.Source })
    }
    foreach ($base in @("HKCU:\Software\Python\PythonCore","HKLM:\Software\Python\PythonCore")) {
        foreach ($key in @(Get-ChildItem -LiteralPath $base -ErrorAction SilentlyContinue)) {
            $reg = Get-Item -LiteralPath ($key.PSPath + "\InstallPath") -ErrorAction SilentlyContinue
            if ($reg -and $reg.GetValue("")) { $paths += Join-Path $reg.GetValue("") "python.exe" }
        }
    }
    foreach ($folder in @("$env:LOCALAPPDATA\Programs\Python","$env:ProgramFiles")) {
        $paths += @(Get-ChildItem -LiteralPath $folder -Directory -Filter "Python3*" -ErrorAction SilentlyContinue | Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName 'python.exe' })
    }
    foreach ($p in $paths) {
        if ($p -match '\\WindowsApps\\python3?\.exe$' -or !(Test-Path -LiteralPath $p -PathType Leaf)) { continue }
        $argsList = @("-I","-X","utf8","-c","import sys,json,pathlib,subprocess,tempfile,shutil,uuid; sys.exit(sys.version_info < (3,9))")
        try {
            & $p @argsList 2>$null
            if ($LASTEXITCODE -eq 0) { return $p }
        } catch { continue }
    }
}
$python = Find-FigurePython
if (!$python) {
    $arch = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
    switch ($arch) {
        "AMD64" { $suffix="-amd64"; $sha="6151191bc5710e215e92edd214056313415330105e563c8028b78054539dabae" }
        "ARM64" { $suffix="-arm64"; $sha="8cdefcf24ce2315a4c36d39a635fa89662d361abcf8a4f9409b45643d5e2742e" }
        "x86" { $suffix=""; $sha="b25337568e107d111c8129b66fb1fb2f264e45149dc4979da00c3212eb670577" }
        default { throw "Unsupported architecture: $arch" }
    }
    # Default to No. A missing desktop or a closed dialog never counts as consent.
    Add-Type -AssemblyName System.Windows.Forms
    $title = [regex]::Unescape("\u79d1\u7814\u7ed8\u56fe Skill \u5b89\u88c5\u63d0\u793a")
    $notice = [regex]::Unescape("\u672a\u68c0\u6d4b\u5230\u53ef\u7528\u7684 Python 3.9 \u6216\u66f4\u9ad8\u7248\u672c\u3002\u751f\u6210\u53ef\u7f16\u8f91 HTML \u9700\u8981 Python\u3002\n\n\u662f\u5426\u540c\u610f\u4ece https://www.python.org \u4e0b\u8f7d Python 3.14.11\uff0c\u6821\u9a8c\u540e\u5b89\u88c5\u5230\u5f53\u524d Windows \u7528\u6237\uff1f\n\n\u9009\u62e9\u5426\u5c06\u505c\u6b62\u5b89\u88c5\uff0c\u4e0d\u4e0b\u8f7d Python\u3002")
    $answer = [System.Windows.Forms.MessageBox]::Show($notice, $title, "YesNo", "Question", "Button2")
    if ($answer -ne [System.Windows.Forms.DialogResult]::Yes) {
        Write-Host "Cancelled. Python and Skill not installed."
        exit 2
    }
    $tmp = Join-Path ([IO.Path]::GetTempPath()) ("figure-" + [guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Path $tmp | Out-Null
    $file = Join-Path $tmp "python.exe"
    $url = "https://www.python.org/ftp/python/3.14.11/python-3.14.11$suffix.exe"
    Write-Host "No usable Python 3.9+ detected. Downloading $url"
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $file
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash -ne $sha) { throw "Python checksum mismatch" }
    $sig = Get-AuthenticodeSignature -LiteralPath $file
    if ($sig.Status -ne "Valid" -or $sig.SignerCertificate.Subject -notmatch "Python Software Foundation") { throw "Python signature check failed" }
    $proc = Start-Process -FilePath $file -ArgumentList "/quiet InstallAllUsers=0 Include_launcher=0 Include_test=0 PrependPath=0 AssociateFiles=0 Shortcuts=0" -Wait -PassThru -WindowStyle Hidden
    if ($proc.ExitCode -notin @(0,3010)) { throw "Python setup failed: $($proc.ExitCode)" }
    $python = Find-FigurePython
}
if (!$python) { throw "Python unavailable after installation. Restart Codex and retry." }
$launch = @("-I","-X","utf8",$helper)
& $python @launch
if ($LASTEXITCODE -ne 0) { throw "Skill installation failed" }
