---
title: "1分钟搞定 Nginx 版本的平滑升级与回滚"
author: "民工哥技术之路"
date: 2019-03-04
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488666&idx=1&sn=91c77bddd39679e395ba05ee4eed1d65&chksm=e91b7186de6cf8906151518fed5c9f01df850b4677fe0974a210869d71f75372e6c76ae4732a#rd
tags: [wechat]
---
Nginx无论是对于运维、开发、还是测试来说，都是日常工作需要掌握的一个知识点，之前也写过不少关于Nginx相关的文章：

[Nginx服务介绍与安装](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484404&idx=1&sn=d433c269d5d86a20cb5272781fd416a6&chksm=e91b66e8de6ceffecc5d4ee184753fae17247766ae026ab37014de219dbb5f5dca56e0672cc8&scene=21#wechat_redirect)

[Nginx服务配置文件介绍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484408&idx=1&sn=986c1179a4b8e9eac1879808aab2d009&chksm=e91b66e4de6ceff2f6db77c004fc0882d3e0a41ee30b0f63f4f7fdfb8958d7dc045fa1297d01&scene=21#wechat_redirect)

[Nginx配置虚拟主机](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484416&idx=1&sn=1aa885e40e3c1d05033ec8f9ffb60681&chksm=e91b611cde6ce80a8216b7b3177f58c2fc1a7e0a9624778aa5571b711229936692d0e29925fc&scene=21#wechat_redirect)

[Nginx反向代理负载均衡配置](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484430&idx=1&sn=a81bb9b328eedc96fb0c60c40b32c68f&chksm=e91b6112de6ce80466be1de37c8502cca822fcf0dadeee5a8d2a7e470465d85f971e011454b1&scene=21#wechat_redirect)

[Nginx+Tomcat多实例及负载均衡配置](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484510&idx=1&sn=7f0a5693082ee4f1f4243d044d41aa0d&chksm=e91b6142de6ce854349f720a877526f13d77d4128a51892d97f5141910ee780fc60d8beba68b&scene=21#wechat_redirect)

[HTTP服务器Nginx服务介绍续](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484533&idx=1&sn=4cd5c59e02903b405e05752056a03310&chksm=e91b6169de6ce87f48f78e9ac641ada9d59d63c2fd2878ba25a57acfa5613de72e068233bcd2&scene=21#wechat_redirect)

[Nginx优化配置详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484627&idx=1&sn=8626a39ab0a9dc7d2a7bf26db7fd1ce8&chksm=e91b61cfde6ce8d924fd82809f5faeb334d50d371a4912dd0e1619c4d297937623e4cc09159e&scene=21#wechat_redirect)

[Nginx+keepalived高可用配置实战](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247485067&idx=1&sn=d5585b021802dfa47fb9cd8e01ddfb1d&chksm=e91b6397de6cea81179917290cde1ff505291cee65f08d78f6a48fee90425db7e19b025fa683&scene=21#wechat_redirect)

[Apache VS Nginx，你选对了吗？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247485944&idx=1&sn=53e78b00c35e07f3394377e5a2d7444e&chksm=e91b6ce4de6ce5f29a7a38a40ebaf7f27b1984a0748bb73231d44fc8400677a2aee7e05cc756&scene=21#wechat_redirect)

[基于 Nginx 的 HTTPS 性能优化实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487854&idx=1&sn=d802df83e2e7b84b341a32e62ded4138&chksm=e91b7472de6cfd645d55aa734b85eff4ef1f2c6a7085277694fdf4faed69a541742ad3581c4a&scene=21#wechat_redirect)

[Nginx 到底可以做什么？看完这篇你就懂了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487762&idx=1&sn=4294d75003e02fbd1493376544814785&chksm=e91b740ede6cfd1864f8c21605535f0487ef14b4f876cf0d542be48b4fab99f396a65e4c16e8&scene=21#wechat_redirect)

[深度总结｜深入浅出Nginx](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247486673&idx=1&sn=732667052b3c39f5816b55a50516a4e4&chksm=e91b69cdde6ce0db8f866cefb6df71bfb1ff614c40f26aaf0b591dff4ae10529c1e2d395554a&scene=21#wechat_redirect)

[终极指南：提高Nginx服务器硬度的12个技巧](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247486476&idx=1&sn=44e306911ae9291fdbf7732f25884c18&chksm=e91b6910de6ce006feef2cfbc1764601203363a5bccbe504621a66460501081ec9e3b47baa53&scene=21#wechat_redirect)

有兴趣的可以看看上面的文章。

今天，我们来聊一聊，在企业实际生产环境中经常遇到的一个情况，升级Nginx到新的版本和如何回滚至旧版本。

**1、环境介绍**

今天准备的两个nginx版本如下：

```
[root@nginx ~]# cd /download/nginx/[root@nginx nginx]# lltotal 1952-rw-r--r-- 1 root root  981687 Oct 17  2017 nginx-1.12.2.tar.gz-rw-r--r-- 1 root root 1015384 Dec  4 09:58 nginx-1.14.2.tar.gz
```

**2、编译安装新旧版本**

编译安装nginx-1.12.2

```
[root@nginx nginx]# tar zxf nginx-1.12.2.tar.gz [root@nginx nginx]# cd nginx-1.12.2[root@nginx nginx-1.12.2]# ./configure --prefix=/usr/local/nginx-1.12.2[root@nginx nginx-1.12.2]# echo $?0[root@nginx nginx-1.12.2]# make && make install[root@nginx nginx-1.12.2]# echo $?0[root@nginx nginx-1.12.2]# ll /usr/local/nginx-1.12.2/total 0drwxr-xr-x 2 root root 333 Mar  1 09:01 confdrwxr-xr-x 2 root root  40 Mar  1 09:01 htmldrwxr-xr-x 2 root root   6 Mar  1 09:01 logsdrwxr-xr-x 2 root root  19 Mar  1 09:01 sbin
```

编译安装nginx-1.14.2

```
[root@nginx ~]# cd /download/nginx/[root@nginx nginx]# tar zxf nginx-1.14.2.tar.gz [root@nginx nginx]# cd nginx-1.14.2[root@nginx nginx-1.14.2]# ./configure --prefix=/usr/local/nginx-1.14.2[root@nginx nginx-1.14.2]# echo $?0[root@nginx nginx-1.14.2]# make && make install[root@nginx nginx-1.14.2]# echo $?0[root@nginx nginx-1.14.2]# ls -l /usr/local/nginx-1.14.2/total 0drwxr-xr-x 2 root root 333 Mar  1 09:03 confdrwxr-xr-x 2 root root  40 Mar  1 09:03 htmldrwxr-xr-x 2 root root   6 Mar  1 09:03 logsdrwxr-xr-x 2 root root  19 Mar  1 09:03 sbin
```

到这里，两个版本的nginx软件已经部署完成。

**3、启动旧版本nginx**

```
[root@nginx ~]# /usr/local/nginx-1.12.2/sbin/nginx -tnginx: the configuration file /usr/local/nginx-1.12.2/conf/nginx.conf syntax is oknginx: configuration file /usr/local/nginx-1.12.2/conf/nginx.conf test is successful[root@nginx ~]# /usr/local/nginx-1.12.2/sbin/nginx[root@nginx ~]# ps -ef|grep nginxroot       6324      1  0 09:06 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxnobody     6325   6324  0 09:06 ?        00:00:00 nginx: worker processroot       6327   1244  0 09:06 pts/0    00:00:00 grep --color=auto nginx[root@nginx ~]# lsof -i :80COMMAND  PID   USER   FD   TYPE DEVICE SIZE/OFF NODE NAMEnginx   6324   root    6u  IPv4  26324      0t0  TCP *:http (LISTEN)nginx   6325 nobody    6u  IPv4  26324      0t0  TCP *:http (LISTEN)
```

**4、升级到新版本**

版本升级其实就是针对二进制文件的升级，过程如下：

```
[root@nginx ~]# /usr/local/nginx-1.12.2/sbin/nginx -vnginx version: nginx/1.12.2[root@nginx ~]# cd /usr/local/nginx-1.12.2/sbin/[root@nginx sbin]# mv nginx nginx-1.12.2#首先备份原来的旧版本nginx二进制文件[root@nginx sbin]# cp /usr/local/nginx-1.14.2/sbin/nginx ./#拷贝新版本的二进制文件到当前目录
```

接下来进行平滑升级操作

```
[root@nginx ~]# ps -ef|grep nginxroot       6324      1  0 09:06 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxnobody     6325   6324  0 09:06 ?        00:00:00 nginx: worker processroot       6338   1244  0 09:11 pts/0    00:00:00 grep --color=auto nginx[root@nginx ~]# kill -USR2 6324[root@nginx ~]# ps -ef|grep nginxroot       6324      1  0 09:06 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxnobody     6325   6324  0 09:06 ?        00:00:00 nginx: worker processroot       6340   6324  0 09:12 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxnobody     6341   6340  0 09:12 ?        00:00:00 nginx: worker processroot       6343   1244  0 09:12 pts/0    00:00:00 grep --color=auto nginx
```

这时新的master进程已经正常开启，但老的work进程也存在，所以我们使用下面的命令，将老的work进程发出平滑停止的信号，如下：

```
[root@nginx ~]# kill -WINCH 6324[root@nginx ~]# ps -ef|grep nginxroot       6324      1  0 09:06 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxroot       6340   6324  0 09:12 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxnobody     6341   6340  0 09:12 ?        00:00:00 nginx: worker processroot       6346   1244  0 09:14 pts/0    00:00:00 grep --color=auto nginx
```

此时，老的work进程已经停止，接下来我们测试是否能正常访问：

![](085-1分钟搞定 Nginx 版本的平滑升级与回滚/img_002.png)

可以正常访问，其实这一平滑升级的动作，对访问用户来说是完全感知不到，所以nginx热部署就已经完成了。

```
[root@nginx ~]# /usr/local/nginx-1.12.2/sbin/nginx -vnginx version: nginx/1.14.2
```

查看版本也是最新的版本，升级完成。

**注：如果在版本升级完成后，没有任何问题，需要关闭老的master进程的话，可以使用下面的命令：**

```
kill -QUIT old_master_PID
```

**5、版本回滚**

对于升级来说，最难的不是升级，而是回滚，因为在实际生产环境回滚的机率是存在，比如：新版本由于某些未知bug导致与现有应用不兼容、或出现运行不稳定的情况等等。

所以，对运维工程师来说，故障回滚是重点。

在上面的结果中，我们也能看到老的master进程是一直存在，在没有手工关闭前，它是不会自已关闭的，这种设计是有好处的，好处就是为了升级新版本后，如果出现问题能及时快速的回滚到上一个稳定版本。

```
[root@nginx ~]# ps -ef|grep nginxroot       6324      1  0 09:06 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxroot       6340   6324  0 09:12 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxnobody     6341   6340  0 09:12 ?        00:00:00 nginx: worker processroot       6350   1244  0 09:23 pts/0    00:00:00 grep --color=auto nginx[root@nginx ~]# cd /usr/local/nginx-1.12.2/sbin/[root@nginx sbin]# mv nginx nginx-1.14.2[root@nginx sbin]# mv nginx-1.12.2 nginx[root@nginx sbin]# kill -USR1 6324[root@nginx sbin]# ps -ef|grep nginxroot       6324      1  0 09:06 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxroot       6340   6324  0 09:12 ?        00:00:00 nginx: master process /usr/local/nginx-1.12.2/sbin/nginxnobody     6341   6340  0 09:12 ?        00:00:00 nginx: worker processroot       6355   1244  0 09:24 pts/0    00:00:00 grep --color=auto nginx[root@nginx sbin]# ./nginx -vnginx version: nginx/1.12.2
```

从上面的结果发现，已经平滑的回滚的上一个版本，接下来测试是否能正常访问：

![](085-1分钟搞定 Nginx 版本的平滑升级与回滚/img_002.png)

一样可以正常访问，所以，这个回滚的操作对用户来说也是不可感知的。

**好拉，今天的生产小技巧就分享到这里，如果你觉得这篇文章对你有所帮助或参考与借鉴，请将此文章转发分享出去，你的转发就是对我最大的支持！！**

**- MORE | 往期精彩文章 -**

- [有面了100+没找到工作，我一条搞定！哈哈...](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488663&idx=1&sn=3302897b35e1ffe53733b3991f680c7b&chksm=e91b718bde6cf89d967645d3595720cf98d55f1d2bc544e72573f20bdd051fc68b613c871ff3&scene=21#wechat_redirect)
- [掌握 MySQL 这 19 个骚操作，效率提高3倍](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488662&idx=1&sn=38a616484ef292d92ce9cd9fab55bdc5&chksm=e91b718ade6cf89c30b55905bcbc92dde71202706950fdf6e097972cf59772a6a27f3f08fc38&scene=21#wechat_redirect)
- [漫画科普 | 5G到底是个什么玩意儿？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488649&idx=1&sn=00557c0618ed67f6211d6bfcf2f93d4e&chksm=e91b7195de6cf883f5de8129906775cc6e156d4c64330ce9f32ea434d56ba169045745d93916&scene=21#wechat_redirect)
- [支付宝被黑客攻击了...](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488646&idx=1&sn=31b4a5c3c3ff662940b68f6bba7df04e&chksm=e91b719ade6cf88cfd72107a2480ba0cb4cc10c7ae9b9dcf4687a82e1175da17de9ea6ed1f46&scene=21#wechat_redirect)
- [干货｜一次MySQL两千万数据大表优化过程！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488643&idx=1&sn=a3a0e3fe4acf0b1889358d7a04d51495&chksm=e91b719fde6cf8890b5d4c6ef54e90cb78615d48eb3bd79ef8c729fc81912ef419befe8e1133&scene=21#wechat_redirect)

**如果你喜欢本文**
