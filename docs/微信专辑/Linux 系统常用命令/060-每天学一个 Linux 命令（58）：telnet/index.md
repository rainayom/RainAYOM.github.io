---
title: "每天学一个 Linux 命令（58）：telnet"
author: "民工哥技术之路"
date: 2021-03-10
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509555&idx=3&sn=c0512e0c6fb4112b9808f6409611d67b&chksm=e918c32fde6f4a398a87e4dbc5705e219690b7680ee60d50139e782d76731d4aabc276fd8d76#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（57）：cal](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509451&idx=3&sn=fb99c293c139e292396547dfb9e1cf89&chksm=e918c0d7de6f49c1850c0c77b72b870ca213d101d327bb973ac2e387e40210589b076a94a542&scene=21#wechat_redirect)

## 命令简介

telnet 命令用于使用 TELNET 协议与另一个主机进行交互通信。可以对另一主机进行远程登录、管理操作，同样也可以通过telnet来确认远程主机的某个端口是否开放？也是日常网络故障排错的重要一部分。

## 语法格式

```
telnet [OPTIONS] [host [port]
[host]远程主机 #指定要登录进行管理的远程主机；
[port]端口    #指定TELNET协议使用的端口号。
```

## 选项说明

```
-4  #强制IPv4地址解析
-6  #强制进行IPv6地址解析
-a  #尝试自动登录远端主机系统
-b<主机别名>  #使用指定远端主机名称
-c  #不读取用户专属目录里的.telnetrc文件
-d  #启动排错模式
-e<脱离字符>  #设置脱离字符
-E  #滤除脱离字符
-K  #不自动登录远端主机
-l<用户名称>  #指定要登录远端主机的用户名称
-L  #允许输出8位字符资料
-n<记录文件>  #指定文件记录相关信息
-x  #假设主机有支持数据加密的功能就用它
-X<认证形态>  #关闭指定的认证形态
```

## telnet 服务配置

telnet 服务配置如下：

```
#通常参数配置，如下：
service telnet
{
    disable = no #启用
    flags = REUSE #socket可重用
    socket_type = stream #连接方式为TCP
    wait = no #为每个请求启动一个进程
    user = root #启动服务的用户为root
    server = /usr/sbin/in.telnetd #要激活的进程
    log_on_failure += USERID #登录失败时记录登录用户名
}
 
#配置允许登录的客户端列表
only_from = 10.0.0.2 #只允许10.0.0.2登录
 
#配置禁止登录的客户端列表
no_access = 10.0.0.{2,3,4}  #禁止10.08.0.2、10.0.0.3、10.0.0.4登录
 
#设置开放时段
access_times = 9:00-12:00 13:00-17:00 # 每天只有这两个时段开放服务

#配置用户只从某个地址登录telnet服务
bind = 10.0.0.2
```

## 应用举例

尝试打开与远程主机 baidu.com 的连接

```
[root@centos7 ~]# telnet www.baidu.com
Trying 36.152.44.96...
```

尝试使用登录名 mingongge 在端口 9999 上打开到远程主机 mingongget.com 的连接。如果连接成功，将会提示输入 mingongge 的密码

```
[root@centos7 ~]# telnet -l mingongge mingongge.com 9999
Trying 104.164.133.141...
```

查看某个端口是否开放

```
[root@centos7 ~]# telnet 127.0.0.1 22
Trying 127.0.0.1...
Connected to 127.0.0.1.
Escape character is '^]'.
SSH-2.0-OpenSSH_7.4
#出现上述信息则说明22端口已开放

#出现如下提示则说明相应的端口没有开放
[root@centos7 ~]# telnet 127.0.0.1 80
Trying 127.0.0.1...
telnet: connect to address 127.0.0.1: Connection refused
[root@centos7 ~]# telnet 127.0.0.1 9999
Trying 127.0.0.1...
telnet: connect to address 127.0.0.1: Connection refused
```

[每天学一个 Linux 命令（54）：w](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509344&idx=3&sn=c856c696fb93766338746cde65e5e241&chksm=e918c07cde6f496a4b5658b40b54608001c1e1079c41ef0c53e6338df0d40a1f8ae80bbf4149&scene=21#wechat_redirect)

[每天学一个 Linux 命令（55）：id](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509386&idx=3&sn=2ba765d6bb2c99f48d19ffaeb9db4406&chksm=e918c096de6f498046f8b542e6dcb0571b50f27ef2b0ae1f9d644fb82b54f95aac0f7979ceea&scene=21#wechat_redirect)

[每天学一个 Linux 命令（56）：su/sudo](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509442&idx=3&sn=b356c2a3d76c7eba7f1211d43ad8faa6&chksm=e918c0dede6f49c869b7cac255007c236c5aeaab37eb440b4306cb0f82aca313d5159b9b10d8&scene=21#wechat_redirect)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[请务必收藏！Nginx 五大常见应用场景](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509451&idx=1&sn=31082f7c17d04ff42002d988a30885e0&chksm=e918c0d7de6f49c107db26408a6199e7606e2ce746f5b949149b7f689eb2b086d318d99915b9&scene=21#wechat_redirect)

[Windows 10 要成绝唱了！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509386&idx=1&sn=6a0d61bee8e02a341a7820982709a840&chksm=e918c096de6f49805034fa10801fd57874fde7d8cec1fd686215193ebf4234b27c0bf4bec175&scene=21#wechat_redirect)

[Systemd 进程管理工具实战教程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509451&idx=2&sn=865a3d6098eb8b1a0bf8866c2aa6b79f&chksm=e918c0d7de6f49c1459fbfcef5599d3f27681fe9d61b52786b885aced0f160d1afad9cb15b9d&scene=21#wechat_redirect)

[华为：鸿蒙绝不是安卓换皮！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509344&idx=1&sn=481e462aee375c0322ca073a5d497b44&chksm=e918c07cde6f496ab2f46abdd84307d82f277671b32c8314d17ac5b34189a992eed76c0e1360&scene=21#wechat_redirect)

[Docker 服务终端 UI 管理工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509225&idx=2&sn=df58e5a088f56e0db6c09720317da9e3&chksm=e918c1f5de6f48e3d72df38b1f1972b99e8acf2bc860bc4f06fc7946faf8c65559e3837231d1&scene=21#wechat_redirect)

[CentOS 搭建 Vsftpd 服务，一次性成功，收藏了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509120&idx=1&sn=74972358142775c0fee4c18b2692ad9e&chksm=e918c19cde6f488af62da32d41840a085df58647c4caf7feb46c5338c6c133613eca4ac391ea&scene=21#wechat_redirect)

[又一款 Nginx 管理可视化神器！配置、监控一条龙](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060&scene=21#wechat_redirect)

[手把手教你搭建 RocketMQ 高可用集群！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509442&idx=2&sn=4a430116b70f9eb63eed7e5495a011f5&chksm=e918c0dede6f49c88a74265dce45006a95aaf079720a885e285a182a8f98003b7cde3b2ffa76&scene=21#wechat_redirect)

[互联网公司理想的技术架构！看完我收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509344&idx=2&sn=df2090cf50537fc39deb66a01276d102&chksm=e918c07cde6f496aebd53475a4b4f668fa020f414bad1b0e5a92447127fe6617e3705307d659&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
