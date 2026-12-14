---
title: "这工具太强悍了！两行命令快速创建各类虚拟机"
author: "民工哥技术之路"
date: 2022-07-22
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531784&idx=1&sn=7b30651ea14cf330b6d031c5fbb1f763&chksm=e9181814de6f9102cd79db8a207900fa9993588baf3a6c2f1ea050b88f1cbe0ded0c8fbdbbe7#rd
tags: [wechat]
---
在这之前，我们可以通过 VirtualBox、VMware 和其他一些应用程序，来创建虚拟机。

今天再给大家介绍一款工具，它可以简单、快速创建、启动虚拟机。

## Quickemu 介绍

![](assets/img_002.png)

Quickemu 是重新打包 QEMU 的命令行软件，使用户能够快速创建和运行优化的 Linux、BSD、macOS 和 Windows 桌面虚拟机。目前，它**仅适用于 Linux 用户**。

## Quickemu 功能特性

- 搜索操作系统并下载它们以创建虚拟机。
- 管理你现有的虚拟机。
- 当你建立一个虚拟机时，创建默认配置。
- 提供黑暗模式。
- 开箱即用地创建 Windows 和 macOS 虚拟机。
- 支持各种 Linux 发行版，包括 elementaryOS、ZorinOS、Ubuntu 等。
- 支持 FreeBSD 和 OpenBSD。
- 支持 EFI 和传统的 BIOS。
- 不需要提升权限就能工作。
- 默认情况下，宿主机/访客机共享剪贴板。
- 可以选择镜像压缩方法。
- 能够禁用输入。
- 能够切换虚拟机中宿主机/访客机的可用 USB 设备。
- 包括对 SPICE 连接 的支持。
- 网络端口转发。
- Samba 文件共享。
- VirGL 加速。
- 智能卡直通。

## 安装 Quickemu

Ubuntu & Debian

```
$ sudo apt-add-repository ppa:flexiondotorg/quickemu
$ sudo apt update
$ sudo apt install quickemu
```

其它 Linux 发行版本

```
$ git clone --depth=1 https://github.com/wimpysworld/quickemu 
$ cd quickemu
```

Arch Linux及其发行版的用户可以从 AUR 获取 Quickemu。

```
Usage
  quickemu --vm ubuntu.conf

You can also pass optional parameters
  --braille               : Enable braille support. Requires SDL.
  --delete-disk           : Delete the disk image and EFI variables
  --delete-vm             : Delete the entire VM and it's configuration
  --display               : Select display backend. 'sdl' (default), 'gtk', 'none', or 'spice'
  --fullscreen            : Starts VM in full screen mode (Ctl+Alt+f to exit)
  --ignore-msrs-always    : Configure KVM to always ignore unhandled machine-specific registers
  --screen <screen>       : Use specified screen to determine the window size.
  --shortcut              : Create a desktop shortcut
  --snapshot apply <tag>  : Apply/restore a snapshot.
  --snapshot create <tag> : Create a snapshot.
  --snapshot delete <tag> : Delete a snapshot.
  --snapshot info         : Show disk/snapshot info.
  --status-quo            : Do not commit any changes to disk/snapshot.
  --version               : Print version
```

Quickemu 会在创建过程中自动计算分配给 VM 的最合适的 RAM 和 CPU 内核数。如果您想进行自定义调整，可以通过`.conf文件`中的自定义配置选项来实现。

```
quickget ubuntu-mate 21.10
quickemu --vm ubuntu-mate-21.10-.conf
```

![](assets/img_003.png)

## 安装 Quickgui

如果你不喜欢使用命令行，还可以使用 Quickgui 图形方式使用Quickemu 来创建你的虚拟机。

```
$ sudo add-apt-repository ppa:yannick-mauray/quickgui 
$ sudo apt update 
$ sudo apt install quickgui
```

其它版本可以使用下面的命令安装

下载地址：https://github.com/quickemu-project/quickgui/releases

```
xz quickgui-a.b.c-d.tar.xz
tar xvf quickgui-a.b.c-d.tar  /app/quickgui

update-alternatives --install /usr/local/bin/quickgui quickgui /app/quickgui 50
```

![](assets/img_004.png)在列表中选择操作系统，如果没有还可以使用搜索功能。![](assets/img_005.png)然后点击下载即可。

## 总结

Quickemu 是一个可以快速创建和管理多个虚拟机，而不需要进行任何配置。有兴趣的可以下载去体验一波。

![](assets/img_006.png)

![](assets/img_007.png)

[芭比Q了！大批程序员被劝退。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531783&idx=1&sn=cda56f2cf84e2b7827f24c0463365b82&chksm=e918181bde6f910d1d02fcbc6524b94841d9a14521f6cdd188dd81b396203356844e4db6ede8&scene=21#wechat_redirect)

[公司新来一同事，把Typora玩得炉火纯青！太强悍了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531782&idx=1&sn=25d79b17ff1b9cbcc6fe84156f3641c4&chksm=e918181ade6f910ca185e9a21aad79c302567ec3b6020486f6f6a5072d3d16f8fd7ff8f94160&scene=21#wechat_redirect)

[突破！首款国产（完全自主研发）科学计算软件发布](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531776&idx=1&sn=7804d486c1565797781e4386387bc0be&chksm=e918181cde6f910a46458cb1b6d4b73d16d11d001750328aaf23d5a6e852c2baadce8160ba2b&scene=21#wechat_redirect)

[PostgreSQL正式超越MySQL，这家伙也太强了吧](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531745&idx=1&sn=05fb833680e9507e5dfdf8fff8230b87&chksm=e91819fdde6f90eb6986f02b7c35e1ebbb7e5551837e3a6e030bf6671c6cb413cb8da5068c74&scene=21#wechat_redirect)

[再见 Win1](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531744&idx=1&sn=3e9c546b51cab3f3961c5c335ed94235&chksm=e91819fcde6f90ea07044b7893fdbb502152a6cd749708b7389ab02dc0c7b1e6556e70448a78&scene=21#wechat_redirect)[1 ！下一代操作系统来了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531744&idx=1&sn=3e9c546b51cab3f3961c5c335ed94235&chksm=e91819fcde6f90ea07044b7893fdbb502152a6cd749708b7389ab02dc0c7b1e6556e70448a78&scene=21#wechat_redirect)

[又一全新操作系统震撼发布！可用于PC和Mac](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531732&idx=1&sn=38ef8881536fe8315abd01e871d35064&chksm=e91819c8de6f90decce97fb6169e7d9d49449928bbe92b45c0946d02eaa80ed07ea5caf0e72c&scene=21#wechat_redirect)

[你的MySQL服务器还好吗？全球超360万台暴露了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531687&idx=1&sn=71317ce6430b9e8614e472b80e2ec1bf&chksm=e91819bbde6f90ad1bfd207f31b58737a6060e042c0a3a07d639c64c7a3f16135b692d114dd8&scene=21#wechat_redirect)

![](assets/img_008.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
