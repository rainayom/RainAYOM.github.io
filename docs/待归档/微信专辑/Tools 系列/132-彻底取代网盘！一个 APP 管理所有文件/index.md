---
title: "彻底取代网盘！一个 APP 管理所有文件"
author: "民工哥技术之路"
date: 2022-05-04
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529809&idx=1&sn=8abce375e7235776622aa82c484124de&chksm=e918104dde6f995bac9ba858efc5649961aeb0d89e137f61be92fd47f07b3bd260279ef1df0e#rd
tags: [wechat]
---
限速、视频被和谐……很多小伙伴无奈选择了自建NAS，不过网盘的用户体验是传统NAS厂商无法比拟的。

而最近，群晖NAS系统DSM 7.1正式发布，Synology Drive迎来史诗级加强：在Drive 3.1中做了一个重要的改动，配合新版Drive APP Beta，实现网盘APP的功能。

以往Drive只会索引/home底下的/Drive文件夹，这就导致了位于平行位置的 /Photos，以及其他文件夹在Drive没有办法被看到，大家也就只能用相对应的套件去查看、管理其中的文件。

而在Drive 3.1中，你只需要在【Synology Drive 管理控制台】的【团队文件夹】中选择【我的文件】，再点击【转换】，即可将Drive的索引范围扩大至整个/home目录。

完成之后，你Photos中的照片、Audio Station中的音乐，也同样可以在Drive中管理和浏览。

PS:这个操作会使得Drive开始索引大量文件，需要占用系统性能一段时间，建议大家在空闲时间进行。

如何为 Drive 添加团队文件夹,使得你的Drive可以看到NAS中你有权限的所有文件呢？

默认状态下，与 /home 平行的共享文件夹，Drive中是看不到的。

就比如红圈中的那些：

但我们只需要在【Synology Drive 管理控制台】>【团队文件夹】中，选中所需要的文件夹进行【启用】并确定。

之后就能在 Drive 中看到它了

通过这个操作，Drive 就能管理NAS上几乎所有的文件了，并且你还能只选择自己常用的文件夹，避免文件夹过于繁杂。

新版Drive APP Beta在体验上靠近之前的概念版应用 Drive X，并且支持 iOS。之前倍受好评的新版界面与分类浏览都得到了保留，还新增了自定义同步任务的功能。

再配合上面提到的Drive Serve 索引范围扩大，现在，你在手机上也可以查看和管理NAS中的所有文件了。

并且新版 APP 也能实现照片备份与文件同步，完全可以覆盖手机上的大部分需求。

ps.照片备份功能会重复备份 Synology Photos 已备份的照片，建议二者选其一。如果已在使用 Photos 的照片备份，建议继续使用，不开启 Drive 的照片备份功能即可。

*来源：快科技*

[微信聊天内容可以被监听吗？？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529788&idx=1&sn=da0ce15ca0624ea379d8997766e7d186&chksm=e9181020de6f9936cc3924ad47f4e24f7337afa4a9b2dcb4b10cdeb15f9203a7a7e6601297f6&scene=21#wechat_redirect)

[呵呵，拿了北京户口！却是跌落的开始....](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529759&idx=1&sn=b838d4f6b6672a9d707fecc248b17ec7&chksm=e9181003de6f9915b7b1214b0f6862af8af9944e55cfdfa91aedc98b203c23cd70c7d45a8cb5&scene=21#wechat_redirect)

[自从上了 Prometheus 监控！睡觉踏实多了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529744&idx=1&sn=e2be29e739917cf67c85f5919a919554&chksm=e918100cde6f991a7a14addd606c25410bd522632895410e62991f8b7df423558d85c6dee749&scene=21#wechat_redirect)

[我们终于终于解封了！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529758&idx=1&sn=600c0b725016aca6ad0a87bbcd2f7ec7&chksm=e9181002de6f9914bfbfd8273dadf8b86fbe5721bf7befbedcb4c559792eb92f62ee8bf85c13&scene=21#wechat_redirect)

[突发！大疆宣布暂停俄罗斯乌克兰业务](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529696&idx=1&sn=e3dd6d491aea0bab8b3dd8d918002269&chksm=e91811fcde6f98eab866f8318c304b9c101754e84568a13d2ba5f04cb559b451a0b17f553f2b&scene=21#wechat_redirect)

[你还用命令看日志？快用 Kibana 吧，一张图胜过千万行日志](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529671&idx=1&sn=84f4d47e096ff99136245692b334dafe&chksm=e91811dbde6f98cda273b0b8635cd4256357734d061cbfba7bb17acd1a44ba2ff2677dc291c5&scene=21#wechat_redirect)

[别再手撸 Shell 脚本了！送你 35 个开箱即用的实用脚本](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247529608&idx=1&sn=92908d69c1e63e8ae914bd42213c9e20&chksm=e9181194de6f9882cad4720db539a9efa3314dc14c36eddcf26813bfe3b1401fddacb913f140&scene=21#wechat_redirect)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
