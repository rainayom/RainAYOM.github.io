---
title: "一款可以通过 Web 访问的 Linux 终端神器！部署简单，界面友好（已开源）"
author: "民工哥技术之路"
date: 2023-06-06
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247540283&idx=1&sn=96b93dba1c5bd00866f6778357c04096&chksm=e9183b27de6fb23177156f44d5e2e3b473a91c3dc1037805854ec5c1f68872eadb3426b1f4bb#rd
tags: [wechat]
---
终端是程序员的必备工具之一，好工具是提高工作效率的必备神器！民工哥在此之前也介绍过不少的常用工具，以及它的使用与配置，大家可以点击文章上方的 Tools 专栏查阅。

## 简介

rtty  一款可以在任何地方都能通过 Web 访问您的设备的终端神器！

rtty 由客户端和服务端组成。客户端采用纯C实现，服务端采用 GO 语言实现，前端界面采用 vue 实现。使用 rtty 可以在任何地方通过 Web 访问您的设备的终端，通过 设备ID 来区分您的不同的设备。rtty 非常适合远程维护 Linux设备。

## 特性

- 客户端 C 语言实现，非常小，适合嵌入式 Linux
- 不支持 SSL：rtty(32K) + libev(56K)
- 支持 SSL：+ libmbedtls(88K) + libmbedcrypto(241K) + libmbedx509(48k)
- 远程批量执行命令
- 支持SSL: openssl、mbedtls、CyaSSl(wolfssl)
- SSL 双向认证(mTLS)
- 非常方便的上传和下载文件
- 根据 设备ID 访问不同的设备
- 支持 HTTP 代理 访问您的设备的 Web
- 基于 Xterm.js 的全功能终端
- 部署简单，使用方便

## 部署服务端

###### 安装依赖

Ubuntu, Debian

```
sudo apt install -y libev-dev libssl-dev  
```

ArchLinux

```
sudo pacman -S --noconfirm libev openssl      
```

Centos

```
yum install -y libev-devel openssl-devel
```

###### 克隆 rtty 代码

```
git clone --recursive https://github.com/zhaojh329/rtty.git
```

###### 编译

```
cd rtty && mkdir build && cd build  
cmake .. && make install
```

###### 将下面的参数替换为您自己的参数

```
sudo rtty -I 'My-device-ID' -h 'your-server' -p 5912 -a -v -d 'My Device Description'
```

###### 生成一个 token

```
$ rttys token  
Please set a password:******  
Your token is: 34762d07637276694b938d23f10d7164
```

###### 使用 token

```
$rttys -t 34762d07637276694b938d23f10d7164
```

###### 命令行选项

```
Usage: rtty [option]
    -I, --id=string          Set an ID for the device(Maximum 63 bytes, valid
                             character:letter, number, underline and short line)
    -h, --host=string        Server's host or ipaddr(Default is localhost)
    -p, --port=number        Server port(Default is 5912)
    -d, --description=string Add a description to the device(Maximum 126 bytes)
    -a                       Auto reconnect to the server
    -s                       SSL on
    -C, --cacert             CA certificate to verify peer against
    -x, --insecure           Allow insecure server connections when using SSL
    -c, --cert               Certificate file to use"
    -k, --key                Private key file to use"
    -D                       Run in the background
    -t, --token=string       Authorization token
    -f username              Skip a second login authentication. See man login(1) about the details
    -R                       Receive file
    -S file                  Send file
    -v, --verbose            verbose
    -V, --version            Show version
    --help                   Show usage
```

###### 通过浏览器访问

使用 Web 浏览器访问您的服务器：http://your-server-host:5913，然后点击连接按钮。

或者直接连接设备，无需 Web 登录(需要在服务端配置设备白名单)

```
http://your-server-host:5913/connect/devid1
http://your-server-host:5913/connect/devid2
```

#### 使用操作

###### 从本地传输文件到远程设备

```
rtty -R
```

###### 从远程设备传输文件到本地

```
rtty -S test.txt
```

- 开源地址：https://github.com/zhaojh329/rtty
- 中文使用文档：https://github.com/zhaojh329/rtty/blob/master/README_ZH.md

## 界面演示
