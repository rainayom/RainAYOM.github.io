---
title: "每天学一个 Linux 命令（73）：curl"
author: "民工哥技术之路"
date: 2021-03-24
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510446&idx=2&sn=07ff201c5bfdc3c93b0169ca2447e3b4&chksm=e918ccb2de6f45a44b0e1a47925f08c472c5924d85d5e118be211f043a2ebd3e29529c9ae778#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

curl 命令使用 HTTP、HTTPS、FTP、FTPS、SCP、SFTP、TFTP、DICT、TELNET、LDAP或FILE支持的协议之一，将数据传输到网络服务器或从网络服务器传输数据。它非常适合在 Shell 脚本中使用。

curl 命令提供代理支持，用户身份验证，FTP 上传，HTTP 发布，SSL 连接，cookie，文件传输恢复，metalink 和其他功能。[非常值得一看的 Curl 用法指南](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247502760&idx=2&sn=96f5850c8e33e93a6572602c573bad9a&chksm=e918aeb4de6f27a2a39ee24bb6c5c659a47bc8509493fdbff0e1b9f37b00726f154ee4877b7e&scene=21#wechat_redirect)

## 语法格式

```
curl [options] [URL...]
```

## 选项说明

```
-A  #用户代理
-b  #发送 Cookie 信息
-c  #将 Cookie 写入文件
-d  #发送 POST 请求的数据体
-e  #设置 HTTP 的标头 Referer 字段
-F  #向服务器上传文件
-G  #构造 URL 的查询字符串
-H  #添加 HTTP 请求的标头
-i  #打印服务器回应的 HTTP 标头
-I  打印服务器回应的 HEAD 标头
-k  #跳过 SSL 检测
-L  #跟随服务器的重定向
–limit-rate   #限制请求和回应的带宽
-o  #将服务器的回应保存成文件(下载文件，然后重新命名)
-O  #将服务器的回应保存成文件（下载多个文件）
-s  #不输出错误和进度信息
-S  #只输出错误信息
-u  #设置认证的用户名和密码
-v  #打印调试信息
-x  #设置请求代理
-X  #指定请求的方法
```

## 应用举例

打印版本信息

```
[root@CentOS7-1 ~]# curl --version
curl 7.29.0 (x86_64-redhat-linux-gnu) libcurl/7.29.0 NSS/3.44 zlib/1.2.7 libidn/1.28 libssh2/1.8.0
Protocols: dict file ftp ftps gopher http https imap imaps ldap ldaps pop3 pop3s rtsp scp sftp smtp smtps telnet tftp 
Features: AsynchDNS GSS-Negotiate IDN IPv6 Largefile NTLM NTLM_WB SSL libz unix-sockets 
```

下载文件

```
[root@CentOS7-1 download]# curl -O http://nginx.org/download/nginx-1.18.0.zip
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100 1671k  100 1671k    0     0   300k      0  0:00:05  0:00:05 --:--:--  414k
[root@CentOS7-1 download]# ll
total 1672
-rw-r--r-- 1 root root 1711619 Mar 13 09:29 nginx-1.18.0.zip

#将下载下来的文件重新改名成新的指定的文件名
[root@CentOS7-1 download]# curl -o $(date +%F)_download_nginx  http://nginx.org/download/nginx-1.18.0.zip
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100 1671k  100 1671k    0     0   480k      0  0:00:03  0:00:03 --:--:--  480k
[root@CentOS7-1 download]# ll
total 5016
-rw-r--r-- 1 root root 1711619 Mar 13 09:31 2021-03-13_download_nginx
-rw-r--r-- 1 root root 1711619 Mar 13 09:30 F_download_nginx
-rw-r--r-- 1 root root 1711619 Mar 13 09:29 nginx-1.18.0.zip
```

POST请求举例

```
[root@CentOS7-1 ~]# curl http://192.168.1.199
this is a www web stie
#显示全部信息
[root@CentOS7-1 ~]# curl -i http://192.168.1.199
HTTP/1.1 200 OK
Date: Wed, 10 Mar 2021 17:05:04 GMT
Server: Apache/2.4.6 (CentOS)
Last-Modified: Wed, 10 Mar 2021 17:03:20 GMT
ETag: "17-5bd31a4e35769"
Accept-Ranges: bytes
Content-Length: 23
Content-Type: text/html; charset=UTF-8

this is a www web stie
#只显示头部信息
[root@CentOS7-1 ~]# curl -l http://192.168.1.199
this is a www web stie
#显示get请求全过程解析信息
[root@CentOS7-1 ~]# curl -v http://192.168.1.199
* About to connect() to 192.168.1.199 port 80 (#0)
*   Trying 192.168.1.199...
* Connected to 192.168.1.199 (192.168.1.199) port 80 (#0)
> GET / HTTP/1.1
> User-Agent: curl/7.29.0
> Host: 192.168.1.199
> Accept: */*
> 
< HTTP/1.1 200 OK
< Date: Wed, 10 Mar 2021 17:05:16 GMT
< Server: Apache/2.4.6 (CentOS)
< Last-Modified: Wed, 10 Mar 2021 17:03:20 GMT
< ETag: "17-5bd31a4e35769"
< Accept-Ranges: bytes
< Content-Length: 23
< Content-Type: text/html; charset=UTF-8
< 
this is a www web stie
* Connection #0 to host 192.168.1.199 left intact
```

登录服务器

```
[root@CentOS7-1 ~]# curl -u mingongge:passwdPassWd  https://github.com/mingongge/
[root@CentOS7-1 ~]# curl -u mingongge  https://github.com/mingongge/
Enter host password for user 'mingongge':
```

上传文件（如上传文件到文件服务器）

```
[root@CentOS7-1 ~]# curl -T user1.png ftp://username:password@ip:port/www/web/user_download/
```

打印下载进度条

```
[root@CentOS7-1 ~]# curl -# -O http://nginx.org/download/nginx-1.18.0.zip
######################################################################## 100.0%
```

[每天学一个 Linux 命令（71）：traceroute](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510344&idx=2&sn=5e160968cac5e504cd858de1396b01ca&chksm=e918cc54de6f4542080756783030918c2a44fc47d04d8e63abe4f83ce96a3de10cdfdfac87c1&scene=21#wechat_redirect)

[每天学一个 Linux 命令（72）：tcpdump](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510418&idx=2&sn=fea17a63f12102aa0b685f03fcc232b9&chksm=e918cc8ede6f459863bd6c826ea0ecddb89a83a8e9f5d6f67d597b4c00a9c14abb257b312825&scene=21#wechat_redirect)

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[彻夜怒肝！Docker 常见疑难杂症解决方案已撸完](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=1&sn=c78499a0684f7d7ef82bfdcedd4b4150&chksm=e918c28fde6f4b993d5a3ea0600b3a06b6cca768037425dae7142833c8f4cadfbae5dd9d0fc3&scene=21#wechat_redirect)

[蚂蚁金服 CEO 突然辞职！去向很意外](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509822&idx=1&sn=d8354f065f446d3968238b26b040cfc3&chksm=e918c222de6f4b34a1ff3cf8ee02ea670c527aadcc55cd9b8dbb42b9d6c5008aa93c1a7c7a81&scene=21#wechat_redirect)

[再见 FTP/SFTP！下一代文件传输利器 Croc 来了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509626&idx=1&sn=32e67afb406550e1ef6a6d9c75ac7689&chksm=e918c366de6f4a704487565617218264b15cd4b51a46fe7bc68766cc51505d35fc627ae41d7e&scene=21#wechat_redirect)

[这 5 种常用运维监控工具都不会？你算啥运维人](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509765&idx=2&sn=f787338f71d7a43bd49159cd6ce00aa6&chksm=e918c219de6f4b0faea8357e166ac712621cc4abbb9264b087bcaa659a349cf3cbaaa05020b8&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

[MongoDB 日常运维实践总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=2&sn=f6203e80f47fddcd0a432fda96165c7d&chksm=e918cd5bde6f444da1ec7f53e63c9e97b94a01e4df2f8c8a240f40c5b2a67e0f01dd0210cee9&scene=21#wechat_redirect)

[超详细讲解！10 种常见的软件架构模式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=2&sn=a73a2b2ffd758bfb2b93c0951cae855e&chksm=e918c2e7de6f4bf192a4cd1762bef0806911cf0bef0f1cc003d7f45b8f42cf50513877b4a0b3&scene=21#wechat_redirect)

[搞懂这 9 步，DNS 访问原理就明明白白了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=2&sn=c84e80c45a4750f2c419d3f5efc2c570&chksm=e918c28fde6f4b9998414d055bb66e41cf6428dfbfe164b52af7b333011c91d7ba7a873e8595&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
