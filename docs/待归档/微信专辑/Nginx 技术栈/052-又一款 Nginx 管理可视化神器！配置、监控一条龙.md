---
title: "又一款 Nginx 管理可视化神器！配置、监控一条龙"
author: "民工哥技术之路"
date: 2021-03-03
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=1&sn=0e6d0e99b0902a39da7fb083cb885fb0&chksm=e918c104de6f481284122ebfb704aeef803df4391f8b395b0ef730fe0de4c60f48bf8db2d060#rd
tags: [wechat]
---
## 方案

目前已实现前两条:[配置管理](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247495416&idx=1&sn=bada1264baa5cc387cc2790fb87d5fc3&chksm=e9188be4de6f02f2a79586c60d1071132b8b70a83ab268808cb08139efc21b142790195383f5&scene=21#wechat_redirect)，和[性能监控](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507251&idx=2&sn=82bbf6075d50f9b5172dc61d950af762&chksm=e918b82fde6f31393185eb26a5f8fd03ef5f4d9a4aeb894c79c52923ceafccc611cf927b8310&scene=21#wechat_redirect)。日志分析监控这块还需要另找方案实现！

目前方案直接套用github大神开发的[nginx](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247494790&idx=2&sn=acc3075a8b5e59824baf31a2b81b560b&chksm=e918899ade6f008cf7abb6864dbf8ca3c3e94e54c66115272a36f2df390c44ce0538ad4de1a1&scene=21#wechat_redirect)-gui

github地址：https://github.com/onlyGuo/nginx-gui

这个东西真的要吹一波，太好用了

而且源码公开，解决了我这种java出身的linux菜鸟的一大难题！

界面截图：

![](052-又一款 Nginx 管理可视化神器！配置、监控一条龙/img_002.png)

![](052-又一款 Nginx 管理可视化神器！配置、监控一条龙/img_003.png)

![](052-又一款 Nginx 管理可视化神器！配置、监控一条龙/img_004.png)

## 折腾

### 下载和配置

首先到作者github说明页面，下载对应系统版本的安装包，需要注意的是linux版本有一段描述不可忽视。

![](052-又一款 Nginx 管理可视化神器！配置、监控一条龙/img_005.png)

### 配置步骤如下：

下载并解压 [Nginx](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247500849&idx=1&sn=0e34b19f81f1519ef4f0743a55b3c08f&chksm=e918a12dde6f283b218d4fd67a1e3523d4b0fe973907d2821226ad1890dde55ab5426eb03120&scene=21#wechat_redirect)-GUI-For-Linux-1.0.zip

修改配置文件

```
文件位置：conf/conf.properties

# nginx 安装路径
nginx.path = /usr/local/Cellar/nginx/1.15.12
# nginx 配置文件全路径
nginx.config = /Users/gsk/dev/apps/nginx-1.15.12/conf/nginx.conf
# 
account.admin = admin
```

重命名(此步骤仅linux版本需要)

根据原作者的描述，针对linux 64位版本。

```
需要将 lib/bin/ 下的 java_vms 文件
重命名为 java_vms_nginx_gui
```

## 在服务器上运行

前面的步骤都完成以后，直接打包发布到服务器

```
# 赋权
sudo chmod -R 777 nginx-gui/

# 后台启动
nohup bash /root/web/nginx-gui/startup.sh > logs/nginx-gui.out &
```

访问默认端口 8889 默认账号密码都是admin

![](052-又一款 Nginx 管理可视化神器！配置、监控一条龙/img_006.png)

> *来源：https://leanote.zzzmh.cn/blog/post/5cc7f63616199b068300001c*
