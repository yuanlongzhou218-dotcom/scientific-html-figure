# 科研图转可编辑 HTML

让 Codex 根据科研位图或流程描述重画节点、文字和箭头。生成的 HTML 可离线打开，支持改字、换色、拖动、撤销、保存副本及导出 PNG。

## 发给 Codex 安装

复制下方内容发给 Codex。需要本机有 Node.js、npx 和 Git。生成 HTML 需要 Python 3.9 或更高版本。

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

## 手动安装


[下载仓库 ZIP](https://github.com/yuanlongzhou218-dotcom/scientific-html-figure/archive/refs/heads/main.zip)，解压后将含 SKILL.md 的文件夹改名为 scientific-html-figure，放到用户目录下的 .agents/skills/ 中。保留 agents、assets 和 scripts 子目录。在 Codex 新会话中调用。打包需要 Python 3.9 或更新版本，只使用标准库。

## 试用提示词

附上一张有权使用的流程图，发送下面这段话。

> 用 $scientific-html-figure 把这张图重建为可离线编辑的 HTML。保留原文，分别重建节点和连线。拖动节点时箭头跟随，交付前检查希腊字母和抑制线。只做本地版。

## 离线检查

在技能目录运行以下命令，再用浏览器打开生成的 example.html。

    python scripts/build.py assets/example.json example.html

脚本将对象清单打包为网页。读图和标注由助手完成，复杂插画可能需要人工校正或保留局部位图。浏览器编辑无需 Canva。选择嵌入原图时，HTML 包含完整原图，请检查后再分享。
