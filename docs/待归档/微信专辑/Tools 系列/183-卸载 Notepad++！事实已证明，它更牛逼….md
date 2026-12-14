---
title: "卸载 Notepad++！事实已证明，它更牛逼…"
author: "民工哥技术之路"
date: 2023-02-17
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535829&idx=1&sn=8c48ff6491f12850cc44d4de34ab5616&chksm=e91829c9de6fa0df8f03b678976f8b9bc258284e955cc92273871eaea847046d9e8449fff8ad#rd
tags: [wechat]
---
大家知道，Notepad++ 作者经常大量发表错误言论（[上班第一件事：马上卸载这个恶心的软件！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535108&idx=1&sn=259dcdf33a9a9d50ee2c776b50667e00&chksm=e9182f18de6fa60e9f01719b6d9e7d9e25ac7cb09615934dfdfd338483e9afe5e9598d11b55e&scene=21#wechat_redirect)），且拒不认错，引发了广大程序员的强烈反对，很多人因此而弃用这款软件，纷纷改用其它文本编辑器。

所以，今天民工哥给大家介绍一款非常牛逼的编辑器：Sublime Text！

## Sublime Text 介绍

Sublime Text 是一款跨平台代码编辑器（Code Editor），从最初的 Sublime Text 1.0，到现在的 Sublime Text 3.0，Sublime Text 从一个不知名的编辑器演变到现在几乎是各平台首选的 GUI 编辑器。而这样优秀的编辑器却没有一个靠谱的中文教程，所以我试图通过本文弥补这个缺陷。

## 编辑器的选择

从初学编程到现在，我用过的编辑器有 EditPlus、UltraEdit、Notepad++、Vim、TextMate 和 Sublime Text，如果让我从中推荐，我会毫不犹豫的推荐 Vim 和 Sublime Text，原因有下面几点：

- 1.跨平台：Vim 和 Sublime Text 均为跨平台编辑器（在 Linux、OS X 和 Windows 下均可使用）。作为一个程序员，切换系统是常有的事情，为了减少重复学习，使用一个跨平台的编辑器是很有必要的。
- 2.可扩展：Vim 和 Sublime Text 都是可扩展的（Extensible），并包含大量实用插件，我们可以通过安装自己领域的插件来成倍提高工作效率。
- 3.互补：Vim 和 Sublime Text 分别是命令行环境（CLI）和图形界面环境（GUI）下的最佳选择，同时使用两者会大大提高工作效率。

## 安装

Sublime Text 官方网站 提供了 Sublime Text 各系统各版本的下载，目前Sublime Text 的最新版本是 Sublime Text 3。这里以 Windows 版本的 Sublime Text 安装为例。

注意在安装时勾选 Add to explorer context menu，这样在右键单击文件时就可以直接使用 Sublime Text 打开。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_002.png)

###### 添加 Sublime Text 到环境变量

使用 Win + R 运行 sysdm.cpl 打开 “系统属性”。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_003.jpeg)然后在 “高级” 选项卡里选择 “环境变量”，编辑 “Path”，增加 Sublime Text 的安装目录（例如 D:\Program Files\Sublime Text 3）。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_004.jpeg)接下来你就可以在命令行里面利用 subl 命令直接使用 Sublime Text 了：

```
subl file :: 使用 Sublime Text 打开 file 文件
```

###### 安装 Package Control

前文提到 Sublime Text 支持大量插件，如何找到并管理这些插件就成了一个问题，Package Control 正是为了解决这个问题而出现的，利用它我们可以很方便的浏览、安装和卸载 Sublime Text 中的插件。

进入 Package Control 的 官网，里面有详细的 安装教程。Package Control 支持 Sublime Text 2 和 3，本文只给出 3 的安装流程：

1.使用 Ctrl + ` 打开 Sublime Text 控制台。

2.将下面的代码粘贴到控制台里：

```
import urllib.request,os,hashlib; h = '7183a2d3e96f11eeadd761d777e62404' + 'e330c659d4bb41d3bdf022e94cab3cd0'; pf = 'Package Control.sublime-package'; ipp = sublime.installed_packages_path(); urllib.request.install_opener( urllib.request.build_opener( urllib.request.ProxyHandler()) ); by = urllib.request.urlopen( 'http://sublime.wbond.net/' + pf.replace(' ', '%20')).read(); dh = hashlib.sha256(by).hexdigest(); print('Error validating download (got %s instead of %s), please try manual install' % (dh, h)) if dh != h else open(os.path.join( ipp, pf), 'wb' ).write(by)
```

3.等待 Package Control 安装完成。之后使用 Ctrl + Shift + P 打开命令板，输入 PC 应出现 Package Control：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_005.jpeg)成功安装 Package Control 之后，我们就可以方便的安装使用 Sublime Text 的各种插件：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_006.jpeg)

## 概览

Sublime Text 的界面如下：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_007.png)1.标签（Tab）：无需介绍。

2.编辑区（Editing Area）：无需介绍。

3.侧栏（Side Bar）：包含当前打开的文件以及文件夹视图。

4.缩略图（Minimap）：如其名。

5.命令板（Command Palette）：Sublime Text 的操作中心，它使得我们基本可以脱离鼠标和菜单栏进行操作。

6.控制台（Console）：使用 `Ctrl + ``调出，它既是一个标准的 Python REPL，也可以直接对 Sublime Text 进行配置。

7.状态栏（Status Bar）：显示当前行号、当前语言和Tab格式等信息。

## 使用操作

Sublime Text 的编辑十分人性化——它不像 Vim 那样反人类（尽管我也用 Vim 但我还是要说 Vim 的快捷键设定绝壁连代谢产物都不如），少量的快捷键就可以完成绝大多数编辑任务。

###### 基本编辑（Basic Editing）

`↑↓←→` 就是 `↑↓←→`，不是 KJHL，（没错我就是在吐槽 Vim，尼玛设成 WSAD 也比这个强啊），粘贴剪切复制均和系统一致。

Ctrl + Enter 在当前行下面新增一行然后跳至该行；Ctrl + Shift + Enter 在当前行上面增加一行并跳至该行。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_008.png)Ctrl + ←/→ 进行逐词移动，相应的，Ctrl + Shift + ←/→ 进行逐词选择。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_009.png)Ctrl + ↑/↓ 移动当前显示区域，Ctrl + Shift + ↑/↓ 移动当前行。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_010.png)

选择（Selecting）

Sublime Text 的一大亮点是支持多重选择——同时选择多个区域，然后同时进行编辑。

Ctrl + D 选择当前光标所在的词并高亮该词所有出现的位置，再次 Ctrl + D 选择该词出现的下一个位置，在多重选词的过程中，使用 Ctrl + K 进行跳过，使用 Ctrl + U 进行回退，使用 Esc 退出多重编辑。

多重选词的一大应用场景就是重命名——从而使得代码更加整洁。尽管 Sublime Text 无法像 IDE（例如 Eclipse）那样进行自动重命名，但我们可以通过多重选词+多重编辑进行直观且便捷的重命名：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_011.jpeg)有时我们需要对一片区域的所有行进行同时编辑，Ctrl + Shift + L 可以将当前选中区域打散，然后进行同时编辑：
![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_012.gif)

![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_013.jpeg)有打散自然就有合并，Ctrl + J 可以把当前选中区域合并为一行：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_014.jpeg)

###### 查找&替换（Finding&Replacing）

Sublime Text 提供了强大的查找（和替换）功能，为了提供一个清晰的介绍，我将 Sublime Text 的查找功能分为 快速查找、标准查找 和 多文件查找 三种类型。

- 快速查找&替换

多数情况下，我们需要查找文中某个关键字出现的其它位置，这时并不需要重新将该关键字重新输入一遍然后搜索，我们只需要使用 Shift + ←/→ 或 Ctrl + D 选中关键字，然后 F3 跳到其下一个出现位置， Shift + F3 跳到其上一个出现位置，此外还可以用 Alt + F3 选中其出现的所有位置（之后可以进行多重编辑，也就是快速替换）。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_015.jpeg)

- 标准查找&替换

另一种常见的使用场景是搜索某个已知但不在当前显示区域的关键字，这时可以使用 Ctrl + F 调出搜索框进行搜索：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_016.jpeg)以及使用 Ctrl + H 进行替换：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_017.jpeg)

- 关键字查找&替换

对于普通用户来说，常规的关键字搜索就可以满足其需求：在搜索框输入关键字后 Enter 跳至关键字当前光标的下一个位置， Shift + Enter 跳至上一个位置， Alt + Enter 选中其出现的所有位置（同样的，接下来可以进行快速替换）。

Sublime Text 的查找有不同的模式：Alt + C 切换大小写敏感（Case-sensitive）模式， Alt + W 切换整字匹配（Whole matching）模式，除此之外Sublime Text还支持在选中范围内搜索（Search in selection），这个功能没有对应的快捷键，但可以通过以下配置项自动开启。

```
"auto_find_in_selection": true
```

这样之后在选中文本的状态下范围内搜索就会自动开启，配合这个功能，局部重命名（Local Renaming）变的非常方便：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_018.jpeg)使用 Ctrl + H 进行标准替换，输入替换内容后，使用 Ctrl + Shift + H 替换当前关键字， Ctrl + Alt + Enter 替换所有匹配关键字。

- 正则表达式查找&替换

正则表达式 是非常强大的文本查找&替换工具，Sublime Text中使用 Alt + R 切换正则匹配模式的开启/关闭。Sublime Text的使用Boost里的Perl正则表达式风格。

出于篇幅原因，本文不会对正则表达式进行详细介绍，Mastering Regex（中译本：精通正则表达式）对正则表达式的原理和各语言下的使用进行了详细介绍。此外网上有大量正则表达式的优秀教程（“正则表达式30分钟入门教程” 和 MSDN正则表达式教程.aspx)），以及在线测试工具（regexpal 和 regexer）。

- 多文件搜索&替换

使用 Ctrl + Shift + F 开启多文件搜索&替换（注意此快捷键和搜狗输入法的简繁切换快捷键有冲突）：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_019.jpeg)多文件搜索&替换默认在当前打开的文件和文件夹进行搜索/替换，我们也可以指定文件/文件夹进行搜索/替换。

###### 跳转（Jumping）

Sublime Text 提供了强大的跳转功能使得我们可以在不同的文件/方法/函数中无缝切换。就我的使用经验而言，目前还没有哪一款编辑器可以在这个方面超越Sublime Text。

- 跳转到文件

Ctrl + P 会列出当前打开的文件（或者是当前文件夹的文件），输入文件名然后 Enter 跳转至该文件。

需要注意的是，Sublime Text使用模糊字符串匹配（Fuzzy String Matching），这也就意味着你可以通过文件名的前缀、首字母或是某部分进行匹配：例如， EIS 、 Eclip 和 Stupid 都可以匹配 EclipseIsStupid.java 。

- 跳转到符号

尽管是一个文本编辑器，Sublime Text 能够对代码符号进行一定程度的索引。Ctrl + R 会列出当前文件中的符号（例如类名和函数名，但无法深入到变量名），输入符号名称 Enter 即可以跳转到该处。

此外，还可以使用 F12 快速跳转到当前光标所在符号的定义处（Jump to Definition）。

比较有意思的是，对于 Markdown， Ctrl + R 会列出其大纲，非常实用。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_020.jpeg)

- 跳转到某行

Ctrl + G 然后输入行号以跳转到指定行：

- 组合跳转

在 Ctrl + P 匹配到文件后，我们可以进行后续输入以跳转到更精确的位置：

1.@ 符号跳转：输入 @symbol 跳转到 symbol 符号所在的位置

2.# 关键字跳转：输入 #keyword 跳转到 keyword 所在的位置

3.: 行号跳转：输入 :12 跳转到文件的第12行。

![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_021.gif)

![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_022.jpeg)所以 Sublime Text 把 Ctrl + P 称之为 “Go To Anything”，这个功能如此好用，以至于我认为没有其它编辑器能够超越它。

###### 中文输入法的问题

从 Sublime Text 的初版（1.0）到现在（3.0 3065），中文输入法（包括日文输入法）都有一个问题：输入框不跟随。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_023.jpeg)目前官方还没有修复这个 bug，解决方法是安装 IMESupport 插件，之后重启 Sublime Text 问题就解决了。![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_024.jpeg)

###### 文件夹（Folders）

Sublime Text 支持以文件夹做为单位进行编辑，这在编辑一个文件夹下的代码时尤其有用。在 File 下 Open Folder ：![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_025.jpeg)你会发现右边多了一个侧栏，这个侧栏列出了当前打开的文件和文件夹的文件，使用 Ctrl + K, Ctrl + B 显示或隐藏侧栏，使用 Ctrl + P 快速跳转到文件夹里的文件。

## 快捷键

我把本文出现的Sublime Text按其类型整理在这里，以便查阅。

###### 通用（General）

1.↑↓←→：上下左右移动光标，注意不是不是 KJHL ！

2.Alt：调出菜单

3.Ctrl + Shift + P：调出命令板（Command Palette）

4.Ctrl + 、 ：调出控制台

###### 编辑（Editing）

1.Ctrl + Enter：在当前行下面新增一行然后跳至该行

2.Ctrl + Shift + Enter：在当前行上面增加一行并跳至该行

3.Ctrl + ←/→：进行逐词移动

4.Ctrl + Shift + ←/→进行逐词选择

5.Ctrl + ↑/↓移动当前显示区域

6.Ctrl + Shift + ↑/↓移动当前行

###### 选择（Selecting）

1.Ctrl + D：选择当前光标所在的词并高亮该词所有出现的位置，再次 Ctrl + D 选择该词出现的下一个位置，在多重选词的过程中，使用 Ctrl + K 进行跳过，使用 Ctrl + U 进行回退，使用 Esc 退出多重编辑

2.Ctrl + Shift + L：将当前选中区域打散

3.Ctrl + J：把当前选中区域合并为一行

4.Ctrl + M：在起始括号和结尾括号间切换

5.Ctrl + Shift + M：快速选择括号间的内容

6.Ctrl + Shift + J：快速选择同缩进的内容

7.Ctrl + Shift + Space：快速选择当前作用域（Scope）的内容

###### 查找&替换（Finding&Replacing）

1.F3：跳至当前关键字下一个位置

2.Shift + F3：跳到当前关键字上一个位置

3.Alt + F3：选中当前关键字出现的所有位置

4.Ctrl + F/H：进行标准查找/替换，之后：

5.Alt + C：切换大小写敏感（Case-sensitive）模式

6.Alt + W：切换整字匹配（Whole matching）模式

7.Alt + R：切换正则匹配（Regex matching）模式

8.Ctrl + Shift + H：替换当前关键字

9.Ctrl + Alt + Enter：替换所有关键字匹配

10.Ctrl + Shift + F：多文件搜索&替换

###### 跳转（Jumping）

1.Ctrl + P：跳转到指定文件，输入文件名后可以：

2.@ 符号跳转：输入 @symbol 跳转到 symbol 符号所在的位置

3.# 关键字跳转：输入 #keyword 跳转到 keyword 所在的位置

4.: 行号跳转：输入 :12 跳转到文件的第12行。

5.Ctrl + R：跳转到指定符号

6.Ctrl + G：跳转到指定行号

###### 窗口（Window）

1.Ctrl + Shift + N：创建一个新窗口

2.Ctrl + N：在当前窗口创建一个新标签

3.Ctrl + W：关闭当前标签，当窗口内没有标签时会关闭该窗口

4.Ctrl + Shift + T：恢复刚刚关闭的标签

###### 屏幕（Screen）

1.F11：切换普通全屏

2.Shift + F11：切换无干扰全屏

3.Alt + Shift + 2：进行左右分屏

4.Alt + Shift + 8：进行上下分屏

5.Alt + Shift + 5：进行上下左右分屏

6.分屏之后，使用 Ctrl + 数字键 跳转到指定屏，使用 Ctrl + Shift + 数字键 将当前屏移动到指定屏

> *原文：https://lucida.me/blog/sublime-text-complete-guide/*

![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_026.png)

![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_027.png)

[你还在用 Xshell？试试这款跨平台 SSH 终端工具吧！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535792&idx=1&sn=8c1a03e91eb58b89522b7f5da4b9afce&chksm=e91829acde6fa0ba282c977c427ca1b3f5aaceb1a1537b7f2305cdbc171052575b1e5fea109d&scene=21#wechat_redirect)

[最牛逼的监控系统，不接受反驳！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535746&idx=1&sn=35f41b949c51fe7273ae9af428c73749&chksm=e918299ede6fa08879adbf181da4e7b1a96d94e39da57b8111e11f83528886f7f1581f63bc2e&scene=21#wechat_redirect)

[98家央企及下属409家上市企业全名单（ 2023版）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535736&idx=1&sn=943bf578022b3adb2b661252cb6c5ed5&chksm=e9182964de6fa072753e9ae9aa5baf64cb142c4e64e29a0598303f7d98232a61f49fe75b344d&scene=21#wechat_redirect)

[干掉 VPN ！下一代内核级虚拟网络组网神器横空出世](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535696&idx=1&sn=39b634c094fcbd029d2ebedd14bf199a&chksm=e918294cde6fa05a76288f563d374eb24e5bcf7267c14b644f4e4e7d1ec6d19c3a400c7ab909&scene=21#wechat_redirect)

[开工第一天！就把 Zabbix 换成了 Prometheus](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535644&idx=1&sn=6fbf22cffb49ac46d80fce99b1e6a2c7&chksm=e9182900de6fa016cd37d5b44b2c5d40a3d27f3fac765343a54e99ad1dece341fbf594ea40f4&scene=21#wechat_redirect)

[Linux 6.0 生命周期结束！再见！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535609&idx=1&sn=e9610016684046dd5bbcd12781dd8a33&chksm=e9182ee5de6fa7f3bd9153358763801dcaac341526c978c99328d50e43460876939327e5b80f&scene=21#wechat_redirect)

[死磕数据库系列（八）：MySQL 主从同步详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535792&idx=2&sn=4775463b0e647e30b95affe7bc6e9ab0&chksm=e91829acde6fa0ba5136ba37e7b815397f1d2b629bec509ad22f4966900680049cc14ce09fef&scene=21#wechat_redirect)

![](183-卸载 Notepad++！事实已证明，它更牛逼…/img_028.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
