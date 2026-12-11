---
title: "每天学一个 Linux 命令（43）：dmesg"
author: "民工哥技术之路"
date: 2021-02-23
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508393&idx=3&sn=78bab0f942a6fb0c5697bee6a33794f1&chksm=e918c4b5de6f4da3ac087b1c5cb9ca3885fed6811d9b6b79fefc32160bb19dce00b61ff1d828#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（42）：unzip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508148&idx=3&sn=1c48f0711d935072a31a55bd22ad0fee&chksm=e918c5a8de6f4cbe59709c5987d515d3a10f3ababe7ab35429e63f79ac78be61f68a2fa2322b&scene=21#wechat_redirect)

## 命令简介

dmesg 命令用于显示系统开机信息，可用于诊断系统故障。

内核会将系统开机信息存储在ring buffer中，可以使用dmesg命令来查看，开机信息保存在/var/log/dmesg文件中。

## 命令语法

```
dmesg [options]
```

## 选项说明

```
-c  #显示信息后，清除ring buffer中的内容
-s<缓冲区大小>  #默认值为8196，刚好等于ring buffer的大小
-n  #设置记录信息的层级
-D  #禁用打印消息到控制台
-E  #启用打印消息到控制台
-h  #打印帮助文本并退出
-k  #打印内核消息
-n  #设置将消息记录到控制台的级别
-r  #打印原始消息缓冲区
-s  #使用多少大小的缓冲区来查询内核环缓冲区。 默认情况下为16392
-T  #打印人类可读时间戳
-t  #不打印内核的时间戳
-u  #打印用户空间消息
-V  #输出版本信息并退出
-x  #将设施和级别（优先级）编号解码为可读的前缀
```

## 应用举例

查看前20行开机信息

```
[root@centos7 ~]# dmesg | head -n 20
[    0.000000] Initializing cgroup subsys cpuset
[    0.000000] Initializing cgroup subsys cpu
[    0.000000] Initializing cgroup subsys cpuacct
[    0.000000] Linux version 3.10.0-1127.18.2.el7.x86_64 (mockbuild@kbuilder.bsys.centos.org) (gcc version 4.8.5 20150623 (Red Hat 4.8.5-39) (GCC) ) #1 SMP Sun Jul 26 15:27:06 UTC 2020
[    0.000000] Command line: BOOT_IMAGE=/vmlinuz-3.10.0-1127.18.2.el7.x86_64 root=/dev/mapper/centos-root ro crashkernel=auto spectre_v2=retpoline rd.lvm.lv=centos/root rd.lvm.lv=centos/swap rhgb quiet LANG=en_US.UTF-8
[    0.000000] Disabled fast string operations
[    0.000000] e820: BIOS-provided physical RAM map:
[    0.000000] BIOS-e820: [mem 0x0000000000000000-0x000000000009ebff] usable
[    0.000000] BIOS-e820: [mem 0x000000000009ec00-0x000000000009ffff] reserved
[    0.000000] BIOS-e820: [mem 0x00000000000dc000-0x00000000000fffff] reserved
[    0.000000] BIOS-e820: [mem 0x0000000000100000-0x000000003fedffff] usable
[    0.000000] BIOS-e820: [mem 0x000000003fee0000-0x000000003fefefff] ACPI data
[    0.000000] BIOS-e820: [mem 0x000000003feff000-0x000000003fefffff] ACPI NVS
[    0.000000] BIOS-e820: [mem 0x000000003ff00000-0x000000003fffffff] usable
[    0.000000] BIOS-e820: [mem 0x00000000f0000000-0x00000000f7ffffff] reserved
[    0.000000] BIOS-e820: [mem 0x00000000fec00000-0x00000000fec0ffff] reserved
[    0.000000] BIOS-e820: [mem 0x00000000fee00000-0x00000000fee00fff] reserved
[    0.000000] BIOS-e820: [mem 0x00000000fffe0000-0x00000000ffffffff] reserved
[    0.000000] NX (Execute Disable) protection: active
[    0.000000] SMBIOS 2.4 present.
```

查看与内存相关的开机信息

```
[root@centos7 ~]# dmesg | grep -i memory
[    0.000000] Base memory trampoline at [ffff9102c0098000] 98000 size 24576
[    0.000000] crashkernel=auto resulted in zero bytes of reserved memory.
[    0.000000] Early memory node ranges
[    0.000000] PM: Registered nosave memory: [mem 0x0009e000-0x0009efff]
[    0.000000] PM: Registered nosave memory: [mem 0x0009f000-0x0009ffff]
[    0.000000] PM: Registered nosave memory: [mem 0x000a0000-0x000dbfff]
[    0.000000] PM: Registered nosave memory: [mem 0x000dc000-0x000fffff]
[    0.000000] PM: Registered nosave memory: [mem 0x3fee0000-0x3fefefff]
[    0.000000] PM: Registered nosave memory: [mem 0x3feff000-0x3fefffff]
[    0.000000] Memory: 972140k/1048576k available (7784k kernel code, 524k absent, 75912k reserved, 5958k data, 1980k init)
[    0.000000] please try 'cgroup_disable=memory' option if you don't want memory cgroups
[    0.755288] Initializing cgroup subsys memory
[    1.619645] x86/mm: Memory block size: 128MB
[    3.669071] Freeing initrd memory: 20628k freed
[    3.933907] Non-volatile memory driver v1.3
[    3.935079] crash memory driver: version 1.1
[    4.000261] Freeing unused kernel memory: 1980k freed
[    4.001692] Freeing unused kernel memory: 396k freed
[    4.003171] Freeing unused kernel memory: 540k freed
[    5.956205] [drm] Max dedicated hypervisor surface memory is 0 kiB
[    5.956206] [drm] Maximum display memory size is 32768 kiB
[    5.968934] [TTM] Zone  kernel: Available graphics memory: 497842 kiB
```

查看与磁盘相关的开机信息

```
[root@centos7 ~]# dmesg | grep -i disk
[    0.000000] RAMDISK: [mem 0x357a7000-0x36bcbfff]
[    3.738914] VFS: Disk quotas dquot_6.5.2
[    4.013333] systemd[1]: Running in initial RAM disk.
[    6.295432] sd 0:0:0:0: [sda] Attached SCSI disk
[root@centos7 ~]# dmesg | grep -i sda
[    6.291698] sd 0:0:0:0: [sda] 41943040 512-byte logical blocks: (21.4 GB/20.0 GiB)
[    6.291830] sd 0:0:0:0: [sda] Write Protect is off
[    6.291831] sd 0:0:0:0: [sda] Mode Sense: 61 00 00 00
[    6.292032] sd 0:0:0:0: [sda] Cache data unavailable
[    6.292033] sd 0:0:0:0: [sda] Assuming drive cache: write through
[    6.294046]  sda: sda1 sda2
[    6.295432] sd 0:0:0:0: [sda] Attached SCSI disk
[   15.843965] XFS (sda1): Mounting V5 Filesystem
[   16.778908] XFS (sda1): Starting recovery (logdev: internal)
[   16.801659] XFS (sda1): Ending recovery (logdev: internal)
```

[每天学一个 Linux 命令（39）：tar](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507900&idx=2&sn=968de5395cc1524af561db8a300725a9&chksm=e918baa0de6f33b638378a9bb6b1eea78fb1033b4e97ae7082a65bf01fe161ff094d70e6e247&scene=21#wechat_redirect)

[每天学一个 Linux 命令（40）：gzip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=2&sn=a76e5216155c9d43b26073f1ae5acc6b&chksm=e918bacbde6f33dde93462e2d0db0d2d2be9df8308cbc5f7cf978d85205652bd2dc6f620308a&scene=21#wechat_redirect)

[每天学一个 Linux 命令（41）：zip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=3&sn=7db862ea6cc6bb84560c31588ea2bc1a&chksm=e918c56ade6f4c7c689300dcd039f67c2274a12e2c7dd9d230a35cbb85136e0f321e841ed014&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[再见了，收费的 Navicat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=1&sn=19020fa5c68494383a14b2f08cd5f273&chksm=e918c56ade6f4c7c5781b0725ae8be8fecb2fed82ece41e17b679f0f304fd27275b17f08e0ed&scene=21#wechat_redirect)

[入职腾讯第九年，我辞职了！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507927&idx=1&sn=8a8f23ee362263c2125486b9a5ff9f77&chksm=e918bacbde6f33ddd8cd8a2fad15509acf1b05370561b03bad9d1cebad10cbd07816cd7873b1&scene=21#wechat_redirect)

[8000 亿元！你贡献了多少？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507889&idx=1&sn=e9fdb7b4c440b24315a3f818ecd1b533&chksm=e918baadde6f33bbc0df4cb78ec6241bf52b3efa0b123df0a59347f26b5cb89d3b80e8f1970a&scene=21#wechat_redirect)

[公务员 or 996 ？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507877&idx=1&sn=511fefba71c176c497b62cf43c231fcf&chksm=e918bab9de6f33aff7ff9d1bbcabb2f4ceff7c413f3272cc7c3896c6a2961f4a206228ed21c6&scene=21#wechat_redirect)

[采用 jenkins pipeline 实现自动构建并部署至 k8s](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508148&idx=2&sn=2ac39b210daa1a5c348cefc82aaddecc&chksm=e918c5a8de6f4cbe312a64cfa171d1f0ebbb3d7fde9c0ea8b52f2933ec66b92bc7d853b3808c&scene=21#wechat_redirect)

[搞懂 ELK 并不是一件特别难的事](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508086&idx=2&sn=ece0982f917d9c1c066bd9cd561a049f&chksm=e918c56ade6f4c7c957ce5e3791b8ec7107fefeaff554c6c1168fb2c1fbefdd2f8d683546bf3&scene=21#wechat_redirect)

[超详细！kafka 入门最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507677&idx=2&sn=213a27d76ff4d83e7ba80431d7b80b60&chksm=e918bbc1de6f32d7067d76179212371f6040805c78809e911a6486c72f936a75d54cb492d4d2&scene=21#wechat_redirect)

[一个比 Nginx 功能更强大的 Web 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=1&sn=c5f038c39039648af74c4ebb9aeab33b&chksm=e918bb47de6f3251f3db2071941cff9cb9bca0c834df9d752cba76678ed0d5cc91d8014a2e92&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
