---
title: "nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击"
author: "民工哥技术之路"
date: 2018-11-10
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487475&idx=1&sn=7d77fd2491f0cca19574353275fbe41f&chksm=e91b6aefde6ce3f99c9361c4575010a75d77b28b0fda9d79cb3dd0735d19372fb1c6acbb7d57#rd
tags: [wechat]
---
据外媒报道 ，近日 nginx 被爆出存在安全问题，有可能会致使 1400 多万台服务器易遭受 DoS 攻击。而导致安全问题的漏洞存在于 HTTP/2 和 MP4 模块中。

nginx Web 服务器于 11 月 6 日 发布了新版本 ，用于修复影响 1.15.6, 1.14.1 之前版本的多个安全问题，被发现的安全问题有一种这样的情况 —— 允许潜在的攻击者触发拒绝服务 (DoS) 状态并访问敏感的信息。

“在 nginx HTTP/2 实现中发现了两个安全问题，这可能导致过多的内存消耗 (CVE-2018-16843) 和 CPU 使用率 (CVE-2018-16844)”，详见 nginx 的 安全建议 。

此外，“如果在配置文件中使用”listen” 指令的”http2″ 选项，则问题会影响使用 ngx_http_v2_module 编译的 nginx（默认情况下不编译）。”

为了利用上述两个问题，攻击者可以发送特制的 HTTP/2 请求，这将导致过多的 CPU 使用和内存使用，最终触发 DoS 状态。

所有运行未打上补丁的 nginx 服务器都容易受到 DoS 攻击。

第三个安全问题 (CVE-2018-16845) 会影响 MP4 模块，使得攻击者在恶意制作的 MP4 文件的帮助下，在 worker 进程中导致出现无限循环、崩溃或内存泄露状态。

最后一个安全问题仅影响运行使用 ngx_http_mp4_module 构建的 nginx 版本并在配置文件中启用 mp4 选项的服务器。

总的来说，HTTP/2 漏洞影响 1.9.5 和 1.15.5 之间的所有 nginx 版本，MP4 模块安全问题影响运行 nginx 1.0.7, 1.1.3 及更高版本的服务器。

为缓解这两个安全问题，服务器管理员必须将其 nginx 升级到 1.14.1 stable 或 1.15.6 主线版本。

目前，Shodan 搜索显示超过 1400 万台服务器运行未包含修复补丁的 nginx 版本（更确切地说是 14,036,690 台），仅有 6992 台服务器打上了安全补丁。

**[精心整理｜公众号文章目录大全](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247486761&idx=1&sn=113b7ed3862ae0f24fb392a5137446dc&chksm=e91b6835de6ce1232559a0e84d8149a1dbd7f425363ec8c1b3bbd38e9e32ca516a088f73c704&scene=21#wechat_redirect)**

[**史上最全、最详细的Docker学习资料**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487436&idx=1&sn=511be5d57b2714faa258216575c4474d&chksm=e91b6ad0de6ce3c64e53e0789cb3875d9336ae02b9da5ddc59f837ea4e785fac841af364c9f0&scene=21#wechat_redirect)

[**揭秘：在BAT上班是怎样的感受？**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487424&idx=1&sn=805961476026af3193ca54437a6d442d&chksm=e91b6adcde6ce3ca27f9309f67f5ee577e5b73c1ff70d74841fe1469745b55ab695d888b3653&scene=21#wechat_redirect)

[**如何构建 Redis 高可用架构？**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487423&idx=1&sn=4491ba7ce3d03c68409b8c7bbfa903fb&chksm=e91b6aa3de6ce3b5bf408ad9c6d5788b4ef7944e64b2a1d9a5f37acd48cffee616f525577871&scene=21#wechat_redirect)

[**程序员辞职的7个常用借口，你用的是哪一个?**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487404&idx=1&sn=621ee4f704a748a6b67ced3422d2f3b4&chksm=e91b6ab0de6ce3a6293335eace5b7a1703572bfe60371177779ea7411e3098ebed69bf9118d3&scene=21#wechat_redirect)

**[Zookeeper技术：分布式架构、技术详解、事务](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487397&idx=1&sn=61672a5a9db636c32e3bd3761d3a1226&chksm=e91b6ab9de6ce3af5a65bd0580248f814a048befac6e4f3783389673dbef452b580c66cfb9ca&scene=21#wechat_redirect)**

**[这十个MySQL经典错误，老司机一定遇到过！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487385&idx=1&sn=304d2b3e68aebb43eddb0e9742cf87e7&chksm=e91b6a85de6ce39306071496518d9c3f7361ce4fe46586558c024ea08270898d1834462b5d9d&scene=21#wechat_redirect)**

·end·

—写文不易，你的转发就是对我最大的支持—

我们一起愉快的玩耍吧

![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_003.png)

**目前40000+人已关注加入我们**

![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_004.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_005.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_006.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_007.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_008.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_009.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_010.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_011.png)

![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_012.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_013.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_014.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_015.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_016.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_017.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_018.png) ![](044-nginx 被爆安全问题致使 1400 多万台服务器易遭受 DoS 攻击/img_008.png)
