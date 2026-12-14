---
title: "谷歌翻译彻底凉了？手把手教你复活！"
author: "民工哥技术之路"
date: 2022-11-08
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534109&idx=1&sn=4f648465a416a97002a1536ac7f65e88&chksm=e9182301de6faa17c11106d180ad54261df147466e41db3e4601646b599976b10e9c752e13bb#rd
tags: [wechat]
---
谷歌翻译突然宣布退出中国，这就给许多用户习惯了在浏览器中使用右键菜单然后选择“翻译成中文”的网页翻译操作带来了不便，因为现在已经无法直接的获得翻译结果了，返回的只能是错误提示。怎么办？

接下来就跟着民工哥一起来修复一下这个谷歌翻译网页功能，让你可以继续使用谷歌翻译。

## 恢复过程

虽然谷歌不再提供 translate.google.cn 网页版的服务了，但谷歌翻译的 API 服务还在。

只需要通过 hosts 重定向至国内服务器，即可恢复使用。

###### Ping 工具

首先是使用拨测工具，比如 https://ping.chinaz.com，ping 一下 translate.google.cn 的 IP。

注意在 Ping 的时候，要选择国内服务器，如图：

![](assets/img_002.png)

一段时间等待后，网站就会列出国内的所有可用 IP。

###### 选择 IP

但这个时候，我们不要看“`响应时间最小`” 的 IP，因为那个“`监测点`”的响应时间。

我们应该选择“`物理距离最近`”的 IP。

![](assets/img_003.png)

物理最近这个不用解释了吧，比如我在合肥，那上海肯定是物理最近的了。

###### 确定最快 IP

这个过程就得自己去筛选了，可以在上面的结果中选择几个 IP 进行判断。比如：

- 203.208.41.66 中国上海谷歌云 10ms
- 180.163.151.162 中国上海电信 8ms

![](assets/img_004.png)

结果一目了然，不用多解释。

###### 修改 Hosts 文件

将得到的 IP，以 180.163.151.162 translate.googleapis.com 的形式加入到 hosts 里。

注意 是 translate.googleapis.com，因为这是谷歌翻译的 API 地址。

###### 手动修改 Hosts

- Windows 系统：C:\Windows\System32\drivers\etc\hosts
- Mac 系统：/etc/hosts
- Linux 系统：/etc/hosts
- Android 系统：/system/etc/hosts
- iOS 系统：/etc/hosts

加入 hosts 保存后，重启一下浏览器，即会生效。

![](assets/img_005.png)

如果遇到提示没有修改权限，只需要按下图步骤所示，设置一下权限即可。

![](assets/img_006.png)

注意：如果遇到 IP 不可用可以重新更换一个。

![](assets/img_007.png)

![](assets/img_008.png)

[Win7、CentOS 停服！国产操作系统替代方案来了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534103&idx=1&sn=106ade410141088874d4948d0c2ceae0&chksm=e918230bde6faa1dd0003be549bff2db7002b7a3056f892205af6bf576a1eaffcdfc0d095c6b&scene=21#wechat_redirect)

[连全局负载均衡、CDN这些基础理论都不懂？你算啥运维人](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534018&idx=1&sn=b8a03a08c93d0f1d2411cd74aceb3f4b&chksm=e91820dede6fa9c841d1e91a464a2a3edca9539f9bee7aff9e77574eed87dd9232015406cd0f&scene=21#wechat_redirect)

[这么好用的 Windows 新功能！竟然被微软屏蔽了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534002&idx=1&sn=d54cd40c5076f47a93e6923713625137&chksm=e91820aede6fa9b826583ce15391af5805a827bc7392859b3079829e7908396b72e41f67cf11&scene=21#wechat_redirect)

[CentOS 8 停服！官方却悄悄推出 CentOS 9](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533986&idx=1&sn=c4fcc19d234e74651e475f80e3f94693&chksm=e91820bede6fa9a8ec5a099c5e029dadb190418ce841f4caca552371ae4e2ff277c094092132&scene=21#wechat_redirect)

[这款开源的 Git 后悔药！用起来真香。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533962&idx=1&sn=34e6530abab04a4d07d2b83234cc41d7&chksm=e9182096de6fa9804bc3e9c0c9d51e7fa36670e409de8a938e60bc4dd9c379f264c83b127aa7&scene=21#wechat_redirect)

[说实话，Jenkins 真得牛逼！只是你不会用而已~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533961&idx=1&sn=d85aaa4e8595188d5dfced7fbc83e939&chksm=e9182095de6fa9831a7349dc975651c1114eb02c12b23c4feb703175a6a60c368165d32dd4bc&scene=21#wechat_redirect)

![](assets/img_009.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
