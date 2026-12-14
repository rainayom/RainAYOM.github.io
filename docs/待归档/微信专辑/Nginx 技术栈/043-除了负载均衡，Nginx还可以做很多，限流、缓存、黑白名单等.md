---
title: "除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等"
author: "民工哥技术之路"
date: 2019-06-05
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489421&idx=1&sn=2878d9dd5257d96f7d307a47484558d0&chksm=e91b7291de6cfb87c7291694f6bbed5c52d043ad312f800b6905cf0002ee7bb7660852b287a2#rd
tags: [wechat]
---
每天**10点**为你分享不一样的干货

来源：爱美有喜

Nginx应该是现在最火的web和反向代理服务器，没有之一。

Nginx配置生成器：[强大！Nginx 配置在线一键生成“神器”](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489371&idx=1&sn=f53d7e68964ab9178aa31dc75e43595f&chksm=e91b7247de6cfb519db17244f9a3598affe8744fb1c42661a5167349df9f80e66a80d08fa052&scene=21#wechat_redirect)

Nginx处理http请求：[深度好文：Nginx 是如何启动并处理 http 请求的？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489241&idx=2&sn=da150a3185dc030fc4798d80421d479b&chksm=e91b73c5de6cfad3ab2d2596bdac21425f4006dd6a8f9db32bba957626d7a168b86142a07430&scene=21#wechat_redirect)

Nginx的动态版本升级：[1分钟搞定 Nginx 版本的平滑升级与回滚](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488666&idx=1&sn=91c77bddd39679e395ba05ee4eed1d65&chksm=e91b7186de6cf8906151518fed5c9f01df850b4677fe0974a210869d71f75372e6c76ae4732a&scene=21#wechat_redirect)

她是一款诞生于俄罗斯的高性能web服务器，尤其在高并发情况下，相较Apache，有优异的表现。那除了负载均衡，她还有什么其他的用途呢，下面我们来看下。

![](043-除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等/img_002.jpeg)**一、静态代理**

Nginx擅长处理静态文件，是非常好的图片、文件服务器。把所有的静态资源的放到nginx上，可以使应用动静分离，性能更好。

Nginx通过反向代理可以实现服务的负载均衡，避免了服务器单节点故障，把请求按照一定的策略转发到不同的服务器上，达到负载的效果。常用的负载均衡策略有，

![](043-除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等/img_003.jpeg)

**1、轮询**

将请求按顺序轮流地分配到后端服务器上，它均衡地对待后端的每一台服务器，而不关心服务器实际的连接数和当前的系统负载。

**2、加权轮询**

不同的后端服务器可能机器的配置和当前系统的负载并不相同，因此它们的抗压能力也不相同。给配置高、负载低的机器配置更高的权重，让其处理更多的请；而配置低、负载高的机器，给其分配较低的权重，降低其系统负载，加权轮询能很好地处理这一问题，并将请求顺序且按照权重分配到后端。

**3、ip_hash（源地址哈希法）**

根据获取客户端的IP地址，通过哈希函数计算得到一个数值，用该数值对服务器列表的大小进行取模运算，得到的结果便是客户端要访问服务器的序号。采用源地址哈希法进行负载均衡，同一IP地址的客户端，当后端服务器列表不变时，它每次都会映射到同一台后端服务器进行访问。

**4、随机**

通过系统的随机算法，根据后端服务器的列表大小值来随机选取其中的一台服务器进行访问。

**5、least_conn（最小连接数法）**

由于后端服务器的配置不尽相同，对于请求的处理有快有慢，最小连接数法根据后端服务器当前的连接情况，动态地选取其中当前积压连接数最少的一台服务器来处理当前的请求，尽可能地提高后端服务的利用效率，将负责合理地分流到每一台服务器。

Nginx的限流模块，是基于漏桶算法实现的，在高并发的场景下非常实用。

![](043-除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等/img_004.jpeg)

**1、配置参数**

1）limit_req_zone定义在http块中，$binary_remote_addr 表示保存客户端IP地址的二进制形式。

2）Zone定义IP状态及URL访问频率的共享内存区域。zone=keyword标识区域的名字，以及冒号后面跟区域大小。16000个IP地址的状态信息约1MB，所以示例中区域可以存储160000个IP地址。

3）Rate定义最大请求速率。示例中速率不能超过每秒100个请求。

**2、设置限流**

burst排队大小，nodelay不限制单个请求间的时间。

1、浏览器缓存，静态资源缓存用expire。

![](043-除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等/img_005.jpeg)

2、代理层缓存

![](043-除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等/img_006.jpeg)

**1、不限流白名单**

![](043-除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等/img_007.jpeg)

**2、黑名单**

![](043-除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等/img_008.jpeg)

好了，上面就是nginx几个常用功能，静态分离、负载均衡、限流、缓存、黑白名单等，你都了解了吗？

> **原文链接：**https://m.toutiaocdn.com/i6692127248272589315

昨天的送书活动【**[不掉坑，不背锅！史上最全的服务器安全管理规范开源了（内有彩蛋）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489406&idx=1&sn=9695210f51e5f8efc7b7ab9dfc973d30&chksm=e91b7262de6cfb74107071af6e8ea53d9b7ee30d35500630a5dfc73e9a327d6610142a952fda&scene=21#wechat_redirect)**】继续进行中~~~~~~，抓紧参加吧。

公众号后台回复「**成神之路**」获取全部内容

![](043-除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等/img_009.png)

**- MORE | 往期精彩文章 -**

- [不掉坑，不背锅！史上最全的服务器安全规范](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489406&idx=1&sn=9695210f51e5f8efc7b7ab9dfc973d30&chksm=e91b7262de6cfb74107071af6e8ea53d9b7ee30d35500630a5dfc73e9a327d6610142a952fda&scene=21#wechat_redirect)
- [就在昨天，我把老板拖进WC爆zou一顿.....](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489389&idx=1&sn=206f71981ae0d0e18909140382f33bb2&chksm=e91b7271de6cfb6761891fb2199b2be3eb5f74b1c58c61de70b3e78ed15c884602e1e5b13fd5&scene=21#wechat_redirect)
- [10 个简单小技巧助你快速成为Linux高手！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489375&idx=1&sn=08f589d63e3728f69b302865cc68bb83&chksm=e91b7243de6cfb55a993aab661ec48f6bc5613ceefe7558e79e507afc4e508d948aa906d315c&scene=21#wechat_redirect)
- [强大！Nginx 配置在线一键生成“神器”](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489371&idx=1&sn=f53d7e68964ab9178aa31dc75e43595f&chksm=e91b7247de6cfb519db17244f9a3598affe8744fb1c42661a5167349df9f80e66a80d08fa052&scene=21#wechat_redirect)
- [黑客入侵 linux 常用手段，有你不知道的没？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489364&idx=1&sn=aa12b0660683d88aefe190474583879d&chksm=e91b7248de6cfb5e374518964ae33834ed9eced51a567e82a4f2f3c1b706ce5119838bf6cb62&scene=21#wechat_redirect)
- [极简教程｜20 分钟玩转Ansible系列手册！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489321&idx=1&sn=11415f26bcedd6d1b34b85a223452c0d&chksm=e91b7235de6cfb23d04d22325a4dd5661009c734b6733ea861c336b61cc8ce5ddab1c20aa312&scene=21#wechat_redirect)

**长按二维码关注****民工哥技术之路**

![](043-除了负载均衡，Nginx还可以做很多，限流、缓存、黑白名单等/img_010.png)

-------------------------------

感谢大家的阅读，下面是一个抽奖链接，点击链接进去参与抽奖吧，2019年6月9日21:59开奖，感谢大家的支持！
