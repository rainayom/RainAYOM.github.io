---
title: "每天学一个 Linux 命令（12）：chown"
author: "民工哥技术之路"
date: 2021-01-02
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=3&sn=6eeb19ec8fdd889576f3a8583ff5f41d&chksm=e918b2c9de6f3bdfb35c3f97d09e132fffee68ce141728bf148c4965f2be32e1382b2df4312c#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**推荐：**[每天学一个 Linux 命令（11）：cp](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505820&idx=3&sn=81901b7399074ef67b2cfe409d6dd234&chksm=e918b280de6f3b9693be662b613cb28ccec2e6a41b7bf0795936759ad80477c3ab358f61b306&scene=21#wechat_redirect)

**Github地址：**

https://github.com/mingongge/Learn-a-Linux-command-every-day

## 命令简介

chown命令用来变更文件或目录的拥有者或所属群组，通过chown改变文件的拥有者和群组。用户可以是用户名或者用户ID；组可以是组名或者组ID；文件是以空格分开的文件列表，文件名也支持通配符。

系统管理员经常使用chown命令，去改变一个文件或目录的所属。普通用户是不能将自己所属文件或目录变成其它的拥有者。![](assets/img_002.png)

## 语法格式

```
chown [选项] [用户或组] [文件或目录]
```

- 用户：组：指定所有者和所属工作组。当省略“：组”，仅改变文件所有者；
- 文件：指定要改变所有者和工作组的文件列表。支持多个文件和目标，支持shell通配符。

Linux/Unix 文件目录所属分为三级 : 拥有者、群组、其他。

- root：系统特权用户类，既 UID = 0 的用户
- owner：所有者
- group：所属组
- other：其它人，不属于上面3类的所有其他用户

## 选项说明

```
-c或--changes           #效果类似“-v”参数，但仅回报更改的部分；
-f或--quite或—-silent    #不显示错误信息；
-h或--no-dereference    #只对符号连接的文件作修改，而不更改其他任何相关文件；
-R或--recursive         #递归处理，将指定目录下的所有文件及子目录一并处理；
-v或--version           #显示指令执行过程；
--dereference          #效果和“-h”参数相同；
--help                 #在线帮助
--reference=<参考文件或目录>   #把指定文件或目录的拥有者与所属群组全部设成和参考文件或目录的拥有者与所属群组相同；
--version    #显示版本信息。
```

## 应用实例

将目录/usr/app及其下面的所有文件、子目录的文件主改成mingongge

```
chown -R mingongge /usr/app
```

使用mingongge用户可以有权限访问文件test.txt

```
chown mingongge test.txt
```

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

![](assets/img_006.jpeg)

[刚刚！iPhone 13 型号曝光](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505852&idx=1&sn=b17fe122fa65615fc1de94a5032866ba&chksm=e918b2a0de6f3bb6ba9fb105a06cca9918f53359015e0cda7be70e642baa627652715fcbb06c&scene=21#wechat_redirect)

[没有一种坚持会被辜负！再见 2020](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505852&idx=2&sn=baa861608ff2746d678ad37618f45068&chksm=e918b2a0de6f3bb6c340e3e4eb6b64fa73f591de8fb74403e6de0a5ae0f692f72813ce527b6b&scene=21#wechat_redirect)

[重磅：微信国产系统版上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=1&sn=b1fb6ac2c2e23d204424f36c57c140f6&chksm=e918b255de6f3b43104cf40fdf52eacf92f054a39e8908010492dfc193db7a0185c5f625043d&scene=21#wechat_redirect)

[阮一峰在 GitHub 又一开源力作！抓紧下载](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=1&sn=0df930b21eef78f00eae952d4b9d2813&chksm=e918b3e7de6f3af11ee81595d5d70777da2fd431a337e01225cd8419e2377b29b4c6096eaa4b&scene=21#wechat_redirect)

[微软官宣，干掉所有密码！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=1&sn=bc169217fcb48d72cbb9acc795570c30&chksm=e918b3c3de6f3ad5bb40861d5f34f0d7fbe6591db09f39d9b170a2b1a7d79b64a40a552ba93c&scene=21#wechat_redirect)

[总结：容灾与备份区别、灾备技术、容灾体系规划](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505820&idx=2&sn=e43b8b5c6b0c17225f2a6c5de9f2e3e5&chksm=e918b280de6f3b966d61f5a0f97b433b68078fbfed2624859d50ad98efe9edfef4ecfe16945b&scene=21#wechat_redirect)

[Redis 低成本高可用方案设计](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=2&sn=40cd237449349cc7d59b166263b262a1&chksm=e918b255de6f3b43e2c57d62aaae334ab8deb79af983510e25222f0bd42c3ae62cd96a2d3082&scene=21#wechat_redirect)

[惊了！MySQL 热冷数据分离设计还能这样！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=2&sn=2b78b87f8b400952794738d9152f2462&chksm=e918b3e7de6f3af1130dc2ade083f2818db9454e7c560c45d2622920cdf4bbbf79621c016226&scene=21#wechat_redirect)

[史上最便捷搭建 Zookeeper 服务器的方法](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=2&sn=11159cc9e0142f3faafb35678540eaab&chksm=e918b3c3de6f3ad57f2b4a08bb7028c479b1ca3c02422bcd545f6e8818a1448c387cd6314165&scene=21#wechat_redirect)

![](assets/img_007.png)

![](assets/img_008.gif)
