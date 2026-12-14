---
title: "Syncd - 开源自动化部署工具"
author: "民工哥技术之路"
date: 2019-01-25
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488441&idx=2&sn=1c6dd976d77b6c21f634bb2888ba5676&chksm=e91b76a5de6cffb3cab0731cb6d6978e8be0cac576b422499b8718aa859c27a77c753e7f885a#rd
tags: [wechat]
---
> 官网:https://gitee.com/dreamans/syncd/issues

syncd是一款开源的代码部署工具，它具有简单、高效、易用等特点，可以提高团队的工作效率.

目前只支持类Linux系统.

- Go语言开发，编译简单、运行高效
- Web界面访问，交互友好
- 灵活的角色权限配置
- 支持Git仓库
- 分支、tag上线
- 部署hook支持
- 完善的上线工作流
- 邮件通知机制

Git

Syncd服务通过git-ssh(或password)方式从仓库中拉取指定tag(分支)代码.

运行配置好的构建脚本, 编译成可上线的软件包

在这一环节中，可运行单元测试 (例如 `go test` `php phpunit`, 下载依赖 (如 `go: glide install` `php: composer install`), 编译软件包 (如 `js: npm build` `go: go build xx.go` `java: javac xx.java` `c: cc xx.c`) 等.

分发

通过 `scp` 命令分发软件包到各机房生产服务器的临时目录, 远程执行 pre-deploy 配置的命令, 执行完毕后解压缩软件包到目标目录，然后执行 `post-deploy` 命令

分发上线过程是串行执行，并且任意步骤执行失败整个上线单会终止上线并将状态置为上线失败，需要点击 再次上线 重试.

> 将来会支持同一集群服务器并行执行, 集群之间串行发布的特性

SSH信任

生产服务器与部署服务器之间通过ssh-key建立信任

配置方法请参考 `秘钥配置` 章节

安装

准备工作

- **Go**

推荐Go1.10以上版本, 用来编译源代码

- **Git**

请保持部署Syncd服务器的git版本为最新(>=2.20)

- **Nginx**

Web服务依赖Nginx

- **MySQL**

系统依赖Mysql存储持久化数据, 推荐版本 `Mysql 5.7`

- **Linux + Bash**

系统会使用到 `git`, `ssh`, `scp` 等命令，所以目前只推荐在Linux上使用, 并且需要提前安装或更新这些命令道最新版本

- **秘钥配置**

由于部署服务器(Syncd服务所在的服务器)与生产服务器(代码部署目标机)之间通过ssh协议通信，所以需要将部署机的公钥 (一般在这里: `~/.ssh/id_rsa.pub`)加入到生产机的信任列表中(一般在这里 `~/.ssh/authorized_keys`)

可使用 `ssh-copy-id` 命令添加，或手动拷贝. 拷贝后不要忘记进行测试连通性 `ssh {生产机用户名}@{生产机地址}`

最后建议将以下配置加入到部署服务器ssh配置`/etc/ssh/ssh_config`中，关闭公钥摘要的显示提示，防止后台脚本运行失败

```
Host *
    StrictHostKeyChecking no
```

请注意: ssh目录权限需按此设置，否则会出现无法免密登录的情况

```
~/.ssh  0700
~/.ssh/authorized_keys 0600
```

### 安装

- **二进制包安装**

二进制包下载地址：https://github.com/dreamans/syncd/releases

> **源码编译安装**

> ```

> curl https://raw.githubusercontent.com/dreamans/syncd/master/install.sh |bash

> ```

当前路径中若生成 `syncd-deploy` 或者 `syncd-deploy-xxx` 目录则表明安装成功

> 生成的 `syncd-deploy` 目录可拷贝或移动到你想要的地方，但不要试图将此目录拷贝到其他服务器上运行，会造成不可预料的结果.

- **数据库依赖**

你需要将 `github.com/dreamans/syncd/syncd.sql` 数据表结构和数据导入到MySQL数据库中

- **修改配置文件**

修改 `syncd-deploy/etc/syncd.ini` 中相关配置信息, 具体配置描述可参考注释

- **启动服务**

```
cd syncd-deploy

➜  syncd-deploy ./bin/syncd -c ./etc/syncd.ini
                                          __
   _____   __  __   ____     _____   ____/ /
  / ___/  / / / /  / __ \   / ___/  / __  /
 (__  )  / /_/ /  / / / /  / /__   / /_/ /
/____/   \__, /  /_/ /_/   \___/   \__,_/
        /____/

Service:              syncd
Version:              1.0.0
Config Loaded:        ./etc/syncd.ini
Log:                  stdout
Database:             127.0.0.1
Mail Enable:          0
HTTP Service:         :8868
Start Running...
```

- **添加Nginx配置**

```
upstream syncdServer {
    server 127.0.0.1:8868 weight=1;
}
server {
    listen       80;
    server_name  deploy.syncd.cc; # 此处替换成你的真实域名
    access_log   logs/deploy.syncd.cc.log;

    location / {
        try_files $uri $uri/ /index.html;
        root /path/syncd-deploy/public; # 此处/path请替换成真实路径
        index index.html index.htm;
    }

    location ^~ /api/ {
        proxy_pass          http://syncdServer;
        proxy_set_header    X-Forwarded-Host $host:$server_port;
        proxy_set_header    X-Real-IP     $remote_addr;
        proxy_set_header    Origin        $host:$server_port;
        proxy_set_header    Referer       $host:$server_port;
    }
}
```

重启nginx服务

### 修改hosts

若域名未解析，可修改hosts进行临时解析

```
sudo vim /etc/hosts
127.0.0.1  deploy.syncd.cc;
```

### 安装完成

打开浏览器，访问 `http://deploy.syncd.cc`

初始账号:

```
用户名: syncd
邮箱: syncd@syncd.cc
密码: syncd.cc
```

!!!登录后请尽快修改密码

## 使用

### 系统使用流程图

![](007-Syncd - 开源自动化部署工具/img_003.png)

### 使用截图

|  |  |  |
| --- | --- | --- |
| ![](007-Syncd - 开源自动化部署工具/img_004.png) | ![](007-Syncd - 开源自动化部署工具/img_005.png) | ![](007-Syncd - 开源自动化部署工具/img_006.png) |
| ![](007-Syncd - 开源自动化部署工具/img_007.png) | ![](007-Syncd - 开源自动化部署工具/img_008.png) | ![](007-Syncd - 开源自动化部署工具/img_009.png) |
| ![](007-Syncd - 开源自动化部署工具/img_010.png) |  |  |

## 帮助

遇到问题请提 issue：https://gitee.com/dreamans/syncd/issues

LICENSE

本项目采用 MIT 开源授权许可证，完整的授权说明已放置在 LICENSE 文件中

**- MORE | 往期精彩文章 -**

- [最烂密码、神级密码和逆天改命密码，我给跪了..](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488433&idx=1&sn=855504217bd4d3702844afe6088b4f44&chksm=e91b76adde6cffbbfc491d47cc96a88ca68cdd234e6dec1f44e1bba53c8a819dbb427940557f&scene=21#wechat_redirect)
- [IOS 微信7.0.3版本发布，打造小程序桌面系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488433&idx=2&sn=48e07ab00eef80dbb9390c4c26a185fd&chksm=e91b76adde6cffbbc64351a812c733b74f21647e12279ff3df5364e8842167f8fd760b1b67e3&scene=21#wechat_redirect)
- [王者99个月年终奖VS程序员锁死服务器公司倒闭亏600万](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488403&idx=1&sn=310b9290df40f7f87b2e5e41526187ca&chksm=e91b768fde6cff995a2e472a5a024aa8aca3b255e34e1367e48fa487a55150ebe19478330584&scene=21#wechat_redirect)
- [shell一出手，分析服务器日志不用愁！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488384&idx=1&sn=6480c2027312e6f52e4769c8df3e1134&chksm=e91b769cde6cff8adfa5d815efe6321fba0cee153ac4af142e51549c886f645f716cca00e39f&scene=21#wechat_redirect)
- [运维工程师打怪升级之路V1.0版本发布](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488383&idx=1&sn=ce2a2273cd62d35a697ab43719d6c5af&chksm=e91b7663de6cff75f7fc9cc0e45e27f118a5f4d3545f0b16f657b19ef27bdae5cb1fcd62a4f3&scene=21#wechat_redirect)
- [1047行 MySQL 详细学习笔记（值得学习）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488305&idx=1&sn=f1aa296869c4ef0941f1336c7f19e26f&chksm=e91b762dde6cff3b784e43b0c7382ad97c7b02cfc92f5c1be2d2391d9ef8fca168ba17d1273a&scene=21#wechat_redirect)
- [Linux工程师一定要知道的六类好习惯和23个教训](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488289&idx=1&sn=6a7d547059f3f6f660697243a1db475e&chksm=e91b763dde6cff2bd18e05fef7de8e728e94fa6c9d9aa498526fa873fb33b92c2ce96978421e&scene=21#wechat_redirect)
- [与努力同样重要的是，学会做好这6点！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488286&idx=1&sn=8b582d3425123591a1c9ffe8686d0d12&chksm=e91b7602de6cff146062cfcd805a04aa092e46ece221d72c2cbdb119cc1ffb7858221fd4ca28&scene=21#wechat_redirect)

**如果你喜欢本文**
