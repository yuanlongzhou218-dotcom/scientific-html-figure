#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ "$(uname -s)" == Darwin ]] || { echo "This installer requires macOS." >&2; exit 1; }
[[ "$EUID" != 0 && -f scripts/install_zip.py ]] || { echo "Extract the entire ZIP and run as your normal user." >&2; exit 1; }

find_python() {
  local p
  for p in "$(command -v python3 || true)" "$(command -v python || true)" /opt/homebrew/bin/python3 /usr/local/bin/python3 /Library/Frameworks/Python.framework/Versions/*/bin/python3 /usr/bin/python3; do
    [[ -x "$p" ]] || continue
    if [[ "$p" == /usr/bin/python3 ]] && ! /usr/bin/xcode-select -p >/dev/null 2>&1; then continue; fi
    if "$p" -I -X utf8 -c 'import sys,json,pathlib,subprocess,tempfile,shutil,uuid; sys.exit(sys.version_info < (3,9))' 2>/dev/null; then
      python="$p"
      return 0
    fi
  done
  return 1
}

if ! find_python; then
  if ! choice=$(/usr/bin/osascript <<'DIALOG'
set question to "未检测到可用的 Python 3.9 或更高版本。生成可编辑 HTML 需要 Python。" & return & return & "是否同意从 https://www.python.org 下载 Python 3.14.11，校验后安装到这台 Mac？系统可能要求管理员批准。"
set response to display dialog question with title "科研绘图 Skill 安装提示" buttons {"取消安装", "同意并继续"} default button 1 cancel button 1 with icon caution
return button returned of response
DIALOG
  ); then
    echo "Cancelled or dialog unavailable. Python and Skill not installed." >&2
    exit 2
  fi
  [[ "$choice" == "同意并继续" ]] || exit 2
  tmp=$(/usr/bin/mktemp -d /tmp/figure.XXXXXXXX)
  pkg="$tmp/python.pkg"
  echo "No usable Python 3.9+ detected. Downloading the signed Python.org universal installer."
  /usr/bin/curl -fsSL --proto '=https' --proto-redir '=https' --retry 2 https://www.python.org/ftp/python/3.14.11/python-3.14.11-macos11.pkg -o "$pkg"
  printf '%s  %s\n' ce89b7aaf6567e80fb08ff2e99626c5779ebf40cba81bcae477060a4b7eefbf9 "$pkg" | /usr/bin/shasum -a 256 -c -
  signature=$(/usr/sbin/pkgutil --check-signature "$pkg")
  [[ "$signature" == *"Python Software Foundation"* ]] || { echo "Unexpected signer" >&2; exit 1; }
  if /usr/bin/sudo -n /usr/sbin/installer -pkg "$pkg" -target /; then
    echo "Python installed."
  else
    echo "Complete the official Python installer in the macOS window, then close it."
    /usr/bin/open -W "$pkg"
  fi
  find_python || { echo "Python unavailable after setup. Finish installation and retry." >&2; exit 1; }
fi
"$python" -I -X utf8 scripts/install_zip.py
