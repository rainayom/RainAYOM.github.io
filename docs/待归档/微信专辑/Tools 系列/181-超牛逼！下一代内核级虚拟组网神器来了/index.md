---
title: "超牛逼！下一代内核级虚拟组网神器来了"
author: "民工哥技术之路"
date: 2023-02-13
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535696&idx=1&sn=39b634c094fcbd029d2ebedd14bf199a&chksm=e918294cde6fa05a76288f563d374eb24e5bcf7267c14b644f4e4e7d1ec6d19c3a400c7ab909#rd
tags: [wechat]
---
vpn 软件都那么多了，为啥还要说 WireGuard 这个家伙？![](assets/img_002.png)原因很简单，就是因为 WireGuard 被 Linux 之父 Linus称赞为“艺术品”，要知道Linus大神平常都是已喷人而著称的，能得到它的赞美，可想而知 WireGuard 有多么的优秀！！！![](assets/img_003.png)WireGuard 真正实现了极简主义，它设计精巧，核心代码仅四千多行，wireguard相对于OpenV** 来说，配置起来更加简单，运行速度也更快，嗖嗖的

话说到这里，突然想到一个极简主义的八卦，不知道各位晓不晓得号称日本第一的niu lang name Roland ，痴迷简约的它随便聊聊天都能月薪千万，真是羡慕旁人啊...，算了不聊这个还是继续说IT吧。

## 关于原理

无奈，还是得说点枯燥的

WireGuard 使用的交换密钥算法是ECDH，它是DH算法的一个变种，即协商安全信道的双方，持有一个私密的随机数，然后交换公开的随机数，通过同余算法两端独立计算出相同的密钥，从而达到不传输密钥就可以协商出相同密钥的方式，赞一个

如何理解这个算法是个令人头疼的问题，为了大家的健康，适度给个示意图意思一下就行了~

![](assets/img_004.jpeg)

## 咋使用呢

有了 Linus 大神的强烈要求，WireGuard当然被顺利的合并到Linux kernel，但可惜只有5.6以上版本的内核才能使用到它

老系统咬咬牙也能用，只要你敢升级一下内核，为了给大家演示一下，我也只能咬牙了
（CentOS7，Kernel 5.8，及同版本kernel-devel、kernel-headers ）

好了，为了契合主题，一切已简约为主，安装也正当的选择了YUM

```
$ curl -o /etc/yum.repos.d/jdoss-wireguard-epel-7.repo https://copr.fedorainfracloud.org/coprs/jdoss/wireguard/repo/epel-7/jdoss-wireguard-epel-7.repo
$ yum install -y wireguard-dkms wireguard-tools
```

服务器、客户端请自觉 各自 密钥配对：

```
$ cd /etc/wireguard
$ wg genkey | tee privatekey | wg pubkey > publickey
```

服务端就这一个配置：

```
$ vim /etc/wireguard/wg0.conf
[Interface]
PrivateKey = oJACAbXZU/mxh+b6mut5Bs0jX7kLqM0ExUKhGchptWA=
Address = 10.0.0.1/24
PostUp = iptables -A FORWARD -i wg0 -j ACCEPT; iptables -A FORWARD -o wg0 -j ACCEPT; iptables -t nat -A POSTROUTING -o ens192 -j MASQUERADE
PostDown = iptables -D FORWARD -i wg0 -j ACCEPT; iptables -D FORWARD -o wg0 -j ACCEPT; iptables -t nat -D POSTROUTING -o ens192 -j MASQUERADE
ListenPort = 12345
DNS = 8.8.8.8
MTU = 1420
[Peer]
PublicKey = ozlJP0WG4AE+jbPIfpZnYgS3Ad3ooKFXvG6ZMhS73jU=
AllowedIPs = 10.0.0.2/24
```

客户端也就这一个配置：

```
$ vim /etc/wireguard/wg0.conf
[Interface]
 PrivateKey = GPBy2mFBVI0CXJqOebpOM987GgMd2kcjofux3kANOX8=
 Address = 10.0.0.2/24
 DNS = 8.8.8.8
 MTU = 1420

[Peer]
 PublicKey = VBA5J9Cvefy9GNaJlM/dEij4mF4sPjwy1f1qcNJtlDw=
 Endpoint = 192.168.1.119:12345
 AllowedIPs = 0.0.0.0/0, ::0/0
 PersistentKeepalive = 25
```

注：

- PrivateKey 请输入自个本机的，PublicKey 请输入人家（对端）公开的
- Address 请输入同一个地址段的俩地址，说这个可能有点啰嗦了
- iptables 选好自己的网卡ens192，当然这里用Linux firewalld也可以

两边启动，完事了，你说快不快~

```
[root@server wireguard]# wg-quick up wg0  
[#] ip link add wg0 type wireguard
[#] wg setconf wg0 /dev/fd/63
Warning: AllowedIP has nonzero host part: 10.0.0.2/24
[#] ip -4 address add 10.0.0.1/24 dev wg0
[#] ip link set mtu 1420 up dev wg0
[#] mount `8.8.8.8' /etc/resolv.conf
[#] iptables -A FORWARD -i wg0 -j ACCEPT; iptables -A FORWARD -o wg0 -j ACCEPT; iptables -t nat -A POSTROUTING -o ens192 -j MASQUERADE
[root@server wireguard]# 
```

![](assets/img_005.jpeg)

Server端配置

![](assets/img_006.jpeg)

Client端配置

![](assets/img_007.jpeg)

连接状态

![](assets/img_008.jpeg)

> *来源：toutiao.com/article/7173202379393778188*

![](assets/img_009.png)

![](assets/img_010.png)

[开工第一天！就把 Zabbix 换成了 Prometheus](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535644&idx=1&sn=6fbf22cffb49ac46d80fce99b1e6a2c7&chksm=e9182900de6fa016cd37d5b44b2c5d40a3d27f3fac765343a54e99ad1dece341fbf594ea40f4&scene=21#wechat_redirect)

[Linux 6.0 生命周期结束！再见！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535609&idx=1&sn=e9610016684046dd5bbcd12781dd8a33&chksm=e9182ee5de6fa7f3bd9153358763801dcaac341526c978c99328d50e43460876939327e5b80f&scene=21#wechat_redirect)

[请立即修改密码！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535575&idx=1&sn=69417f6ce3ffcdf168df1ed60e7e2958&chksm=e9182ecbde6fa7dd28851dbb67df2496bc8c995f773481f4de4e53bc63db13e313324ca4b92b&scene=21#wechat_redirect)

[比亚迪开始追查员工学历。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535528&idx=1&sn=b8078a56767c4298e1114ebac52a7ce0&chksm=e9182eb4de6fa7a2a6aa9f4665d39e4fd9e11c59b77bb343c4c2d4c904cdee9534da790ad1df&scene=21#wechat_redirect)

[不想去互联网大厂卷？这些小而美公司不香吗？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535413&idx=1&sn=ac66c0b4b57210c6cb62a278c2dd7794&chksm=e9182e29de6fa73fc4b2977073cb4dde95dec177a59c2187333e35331861965646c7df63a046&scene=21#wechat_redirect)

[微软确认裁员1万人，遣散费约54亿元，人均获赔54万](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535379&idx=1&sn=e447ff3c2d176141a3f84a4ff8843617&chksm=e9182e0fde6fa71977865e59e9e4d4625af948d1375f0da8d7786d57690fa324c65e185b038d&scene=21#wechat_redirect)

[Nginx一网打尽：动静分离、跨域、高可用、性能优化](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535227&idx=1&sn=fc9097d3a409ae25c98b0126a663c4be&chksm=e9182f67de6fa67165342eac0a0ac4f222ed4090654c21c4f0cb41516f20a567cdc84d546b36&scene=21#wechat_redirect)

![](assets/img_011.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
