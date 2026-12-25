# 科研图转可编辑 HTML

让 Codex 根据科研位图或流程描述重画节点、文字和箭头。生成的 HTML 可离线打开，支持改字、换色、拖动、撤销、保存副本及导出 PNG。

## 安装前请看

> 生成可编辑 HTML 需要 **Python 3.9 或更高版本**。ZIP 不含 Python。安装脚本先检查现有版本，满足要求就直接复用。未检测到合适版本时会弹窗，只有你明确同意后才会从 [Python 官网](https://www.python.org/downloads/release/python-31411/) 下载 Python 3.14.11。脚本校验 SHA-256 和发布者签名后才安装。取消、关闭或无法显示确认窗口时停止，不下载 Python。

Windows 按当前用户安装，不修改全局 PATH。macOS 安装到系统，可能需要在官方安装窗口确认并授权。不要在聊天中发送密码。ZIP 安装不需要 Git、Node.js、Homebrew 或 Canva 插件。

## 复制给 Codex，安装或更新 ZIP 版

~~~text
请帮我安装或更新 Codex 的科研图 Skill。先告诉我，生成可编辑 HTML 需要 Python 3.9+，已有就复用，缺少时只有我在弹窗中同意，才可从 python.org 下载并安装 Python。
请下载并解压 https://github.com/yuanlongzhou218-dotcom/scientific-html-figure/archive/refs/heads/main.zip 到新临时目录，核对脚本后，Windows 优先用 PowerShell 7 运行 .\install.ps1，macOS 用 /bin/bash install-macos.sh。若 Windows 策略禁止运行脚本且已有 Python 3.9+，可用该解释器运行 scripts/install_zip.py。不要替我点同意，不要绕过系统安全限制。取消或无法弹窗就停止。完成后核实示例通过，告诉我安装位置和如何使用。
~~~

[下载 ZIP](https://github.com/yuanlongzhou218-dotcom/scientific-html-figure/archive/refs/heads/main.zip) 后也可手动在解压目录运行对应脚本。Windows 选择“是”才会安装缺少的 Python，macOS 选择“同意并继续”。如果没有弹窗且输出安装成功，说明已有可用 Python。首次安装后新开一个 Codex 对话使用。

脚本先用内置示例验证打包，再安装至用户目录下的 `.agents/skills/scientific-html-figure`。相同版本不重复写入。替换旧目录前会将其移到 `.agents/skill-backups`，自定义改动需自行合并。遇到同名链接或未知目录则停止。ZIP 用户以后更新时重新发送上面的提示词。

## 已有 npx 环境的用户

以下方式需要 Node.js、npx、Git 和已有的 Python 3.9+。它不会自动安装 Python。建议沿用原安装方式，避免混用更新记录。

~~~text
请先检查下面的仓库是否包含 scientific-html-figure，然后仅为 Codex 全局安装这个 Skill。如果同名目录有本地修改，请先提示我备份。安装后确认能找到 SKILL.md。

npx skills add yuanlongzhou218-dotcom/scientific-html-figure --list
npx skills add yuanlongzhou218-dotcom/scientific-html-figure --global --agent codex --skill scientific-html-figure --yes --copy
~~~

安装后打开新的 Codex 会话，附上图片，再发送下方示例提示词。

### 以后只更新这个 Skill

通过上面的命令安装后，按需执行。省略技能名会扩大更新范围。

~~~sh
npx skills update scientific-html-figure --global --yes
~~~

## 试用提示词

附上一张有权使用的流程图，发送下面这段话。

> 用 $scientific-html-figure 把这张图重建为可离线编辑的 HTML。保留原文，分别重建节点和连线。拖动节点时箭头跟随，交付前检查希腊字母和抑制线。只做本地版。

## 离线检查

在技能目录运行以下命令，再用浏览器打开生成的 example.html。

    python scripts/build.py assets/example.json example.html

脚本将对象清单打包为网页。读图和标注由助手完成，复杂插画可能需要人工校正或保留局部位图。浏览器编辑无需 Canva。选择嵌入原图时，HTML 包含完整原图，请检查后再分享。
