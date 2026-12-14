---
title: "弃用 Notepad++，事实证明它更牛逼！"
author: "民工哥技术之路"
date: 2022-05-26
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530364&idx=1&sn=923386fe4cf997cd79425055e8e7f155&chksm=e9181260de6f9b76db2c317bdd53084d349c6e8f233f31548a3e988a7c0cab5016d7ba35121b#rd
tags: [wechat]
---
提到文本编辑工具，大家肯定第一时间想到的是 Notepad++ 。

Notepad++ 是一种流行的源代码编辑器，也是 Windows 用户的可靠记事本替代品。它是一个功能强大的实用程序，可在不占用大量存储空间的情况下提供最佳性能。

不幸的是，它不适用于 Linux 用户。可以安装一个非官方的 Snap 包，但考虑到它依赖于嵌入式版本的 Wine，它可能并不令人满意。

作为文本编辑工具，有比 Notepad++ 更好的替代工具吗？之前，民工哥就介绍过：[弃用Notepad++，还有 5 款更牛逼的选择！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247501702&idx=1&sn=03aa3c9e1d04abe46422cdaa92316ee7&chksm=e918a29ade6f2b8c76355b29d695c658740915f92db749b4c76da7cfc1e80e784550db78f369&scene=21#wechat_redirect)

不过今天，再给大家推荐一款它的替代工具：Notepad Next

## Notepad Next: 开源 Notepad++ 替代方案

Notepad Next 是 Linux 上 Notepad++ 用户的替代品，它是一个跨平台的应用程序，不仅支持 Linux，还适用于 Windows 和 MacOS。

Notepad Next 是一个 C++ 应用程序使用 Qt5 工具包作为其用户界面。与 Notepadqq（另一个类似 Notepad++ 的编辑器）相比，这个应用程序看起来与 Notepad++ 几乎相同。

![](140-弃用 Notepad++，事实证明它更牛逼！/img_002.png)

Notepad Next 旨在模仿 Notepad++ 提供的功能和用户界面。但不应期望提供相同级别的产品，因为 Notepad Next 仍在积极开发中（截至目前为 0.5 版）并且需要一些改进。话虽如此，Notepad Next 在大多数情况下都是可用且稳定的。

![](140-弃用 Notepad++，事实证明它更牛逼！/img_003.png)

## Notepad Next 特点

Notepad Next 是一个功能丰富的源代码编辑器，您也可以使用它来替换您的默认文本编辑器。

一些关键功能包括：

- 文件夹作为工作区。
- 支持多种语言，如 C++、YAML、XML、LaTeX、PHP、Python、R、Rust 等。
- 调整以禁用/启用部分 UI。
- 支持录制宏，运行它，保存录制的宏。
- 文件中的查找和替换功能。
- 线操作。
- 编辑检查器以获取有关文档的详细信息。
- 缩进指南。
- 撤消/重做按钮。
- 放大/缩小。
- Lua 控制台。
- EOL 操作。
- 能够转换大写 ↔ 小写。跨平台

![](140-弃用 Notepad++，事实证明它更牛逼！/img_004.png)

## Linux 上安装 Notepad Next

Notepad Next 以 Flatpak 和 AppImage 的形式提供给 Linux 用户。下载 Notepad Next：https://github.com/dail8859/NotepadNext/releases

对于 Linux 只需获取 .AppImage包，添加可执行权限并运行即可启动应用程序。

我尝试了 Flatpak 应用程序在 Ubuntu 20.04 LTS 上对其进行了简单的测试，它运行良好。

```
flatpak install https:/ /dl.flathub.org/repo/appstream/com.github.dail8859.NotepadNext.flatpakref
```

![](140-弃用 Notepad++，事实证明它更牛逼！/img_005.png)

![](140-弃用 Notepad++，事实证明它更牛逼！/img_006.png)

[一个小工具就能帮我清理 30GB 微信文件，也太好用了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530309&idx=1&sn=d79a63709e4df2b5f416f23defc28181&chksm=e9181259de6f9b4fad90747476abc8b16f67829af617de895f4238e14ab5d6a49fb386a0f6c9&scene=21#wechat_redirect)

[重镑！虚拟机巨头 VMware 将被收购](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530293&idx=1&sn=14c9cddea5d0f0dadec64fca4bd554de&chksm=e9181229de6f9b3f481fa1bd17005d68cd54b13afc1c5e68195a2d2631d77fbcf47dac62599b&scene=21#wechat_redirect)

[Windows 的 Linux 子系统引入最新版本的 Ubuntu](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530275&idx=1&sn=bc68d6614a27f10d2a0cf51b64f8ce7d&chksm=e918123fde6f9b29f5af218895f3aee4c51c43deb47996c64dc2dc97bf5e3652168df6a11731&scene=21#wechat_redirect)

[IDEA 公司再发新神器！超越 VS Code  骚操作](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530274&idx=1&sn=9cd3ad578bb98762c00467070023aff5&chksm=e918123ede6f9b28050407d11f47754a335a0bb00a089d8506f162b3e37f3750f2b82346dd72&scene=21#wechat_redirect)

[遭弃用的 Docker Desktop 放大招！宣布支持 Linux](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530244&idx=1&sn=7765452085c68ff4950fbe37f0558305&chksm=e9181218de6f9b0ea021887913d646dd6d0f41d82f3163bcb2df393d84283d668e724111a1f7&scene=21#wechat_redirect)

[公司使用了 6 年的项目部署方案！打包+Shell脚本部署详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530233&idx=1&sn=49e000105963fc9d022d6dcbe6ca5dd7&chksm=e91813e5de6f9af364ac03f1b5ecdedae009ed919ccc8adefac23ad0f6cef57a158207e52d24&scene=21#wechat_redirect)

[如何保证 Controller 的并发安全?](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247530362&idx=2&sn=2b9708b99c2cfa5b70430e3100a9aa0e&chksm=e9181266de6f9b70c397b4f22ed05088d4daa69491162b46f1dd30df1de0e871d002221465d5&scene=21#wechat_redirect)

![](140-弃用 Notepad++，事实证明它更牛逼！/img_007.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
