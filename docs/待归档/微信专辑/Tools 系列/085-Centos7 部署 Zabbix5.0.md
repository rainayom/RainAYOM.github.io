---
title: "Centos7 部署 Zabbix5.0"
author: "民工哥技术之路"
date: 2021-09-03
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247521061&idx=2&sn=7af5bbf053468a9db9a2e1ec66b50a28&chksm=e918f639de6f7f2f2a2fb9e0d6b1424289ed012e7818554f4aa038121e522a008284faf6ceb8#rd
tags: [wechat]
---
## 系统简介：

zabbix是一个企业级解决方案，支持实时监控数千台服务器，虚拟机和网络设备采集百万级监控指标。[CentOS 7上搭建 Zabbix4.0，一次性成功，收藏了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247500602&idx=2&sn=79d49bee998e2f89277de87e682cb0d8&chksm=e918a626de6f2f30b9543bf61e3b0276c3d2a298d435fe32e866d70dc2801af4752a031719ec&scene=21#wechat_redirect)

## Zabbix的主要特点有

- 1.指标收集:从任何设备、系统、应用程序上进行指标采集；
- 2.问题监测:定位智能阀值；
- 3.可视化:单一界面管理平台；
- 4.告警和修复:确保及时，有效的告警
- 5.安全和认证：保护您所有层级的数据
- 6.轻松搭建部署：大批模板、开箱即用、节省您宝贵的时间
- 7.自动发现：自动监控大型动态环境
- 8.分布式监控：无限制扩展

## 名词术语

Zabbix 系统有一些自己定义的专业术语，为更好的熟悉系统名词，下面主要介绍本文以及zabbix常用的术语。

###### 主机（host）

一台你想监控的服务器、工作站、交换机等网络设备，用IP或者域名表示。

###### 主机组（host group）

多台具有某种相同角色、属性的集合。例如，所有Windows服务器放在一个叫“Windows server”的主机组中。

###### 监控项（item）

你想要监控、获取主机或者主机组的哪些数据。例如：我想要监控所有机器的CPU使用情况，则需要建一个监控项，用于获取所有服务器的CPU使用率。

###### 触发器（trigger）

由逻辑表达式组成的按照预先设置好的阀值来评估由监控项采集到的数据。触发器有两种状态，分别为“问题”和“已解决”。例如：在上述通过监控获取了CPU的使用率，例如我想超过CPU使用超过80%的就预警，则可以创建一个触发器，当监控项获取的值超过80%时就按照预设的情况报警，状态为“问题”，低于80%时认为报警解除，状态恢复为“已解决”。

###### 事件（event）

单次发生的需要注意的事情，例如上述触发器状态由问题变成了正常或者由正常变成了问题，均可以称为一个事件。事件包括触发器事件、自动发生事件、自动注册事件和内部事件4个部分。

###### 动作（action）

一个对事件做出反应的预定义的操作：例如CPU使用超过80%时，触发器状态变成了问题，即产生了一个事件，我们可以针对此事件预设一个动作（比如执行命令reboot），则系统全自动针对此事件的预设作执行命令reboot。

###### Zabbix server

Zabbix 系统实现监控的核心程序，主要功能是与被监控主机、代理机等进行交互、触发器计算、发送告警通知、收集数据并存储等。

###### Zabbix agent

一个部署在监控对象上的，能够主动监控本地资源和应用的程序；一般来讲，我们需要在所有被监控服务器上安装此程序。

## 部署实践

###### 1.关闭防火墙和selinux

运行以下命令关闭selinux

```
sed -i 's/SELINUX=enforcing/SELINUX=disabled/' /etc/selinux/config
```

运行以下命令关闭防火墙

```
systemctl disable --now firewalld
```

重启生效

```
reboot
```

###### 2 .安装zabbix rpm源

运行以下命令安装zabbix rpm源

```
rpm -Uvh https://mirrors.aliyun.com/zabbix/zabbix/5. 0 /rhel/7/x86_64/ zabbix-release-5. 0 -1.el7.noarch.rpm

sed -i 's#http://repo.zabbix.com#https://mirrors.aliyun.com/zabbix#' /etc/yum.repos.d/zabbix.repo

yum clean all
```

###### 3 .安装zabbix server和agent

运行以下命令安装zabbix server和agent

```
yum install zabbix-server-mysql zabbix-agent -y
```

###### 4 .安装zabbix前端

运行以下命令 安装Software Collections

```
yum install centos-release-scl -y
```

运行以下命令， 将[zabbix-frontend]下的 enabled 改为 1

```
vi /etc/yum.repos.d/zabbix.repo
:wq 保存
```

运行以下命令安装zabbix 前端和相关环境

```
yum install zabbix-web-mysql-scl zabbix-apache-conf-scl -y
```

###### 5 .安装mariadb数据库

运行以下命令安装数据库

```
yum install mariadb-server -y
```

运行以下命令启动数据库并配置开机启动

```
systemctl enable --now mariadb
```

运行以下命令初始化数据库

```
mysql_secure_installation
```

###### 6 .zabbix数据库配置

运行以下命令创建zabbix数据库及数据库用户

```
mysql -u root -p （输入数据库root密码进入数据库）
```

运行以下命令创建zabbix数据库

```
create database zabbix default character set utf8 COLLATE utf8_ bin ;
```

运行以下命令创建zabbix数据库用户

```
grant all privileges on zabbix.* to zabbix@localhost identified by " zabbix_pwd " ;
quit 退出
```

运行以下命令导入zabbix数据库

```
zcat /usr/share/doc/zabbix-server-mysql*/create.sql.gz | mysql -uzabbix -p zabbix
```

###### 7 .zabbix配置及前端页面安装

运行以下命令修改zabbix server配置文件里的数据库信息

```
vi /etc/zabbix/zabbix_server.conf
找到 DBPassword=password ，将数据库密码改为zabbix数据库的密码
:wq 保存
```

运行以下命令修改zabbix php配置文件里的时区

```
vi /etc/opt/rh/rh-php72/php-fpm.d/zabbix.conf

找到php_value[date.timezone]，去掉注释及前面的标点符号，改成
php_value[date.timezone] = Asia/Shanghai

:wq 保存
```

运行以下命令启动相关服务并配置开机自动启动

```
systemctl restart zabbix-server zabbix-agent httpd rh-php72-php-fpm
systemctl enable zabbix-server zabbix-agent httpd rh-php72-php-fpm
```

使用浏览器访问zabbix web页面继续安装

![](085-Centos7 部署 Zabbix5.0/img_001.png)

点击Next step开始安装

![](085-Centos7 部署 Zabbix5.0/img_002.png)

自动检查环境，所有选项都为OK则点击Next step进行下一步

![](085-Centos7 部署 Zabbix5.0/img_003.png)

配置数据库连接，port填写0为默认3306端口，配置正确的host、name、password后点击Next step进行下一步

![](085-Centos7 部署 Zabbix5.0/img_004.png)

Zabbix serber配置默认无需修改，直接点击Next step进行下一步

![](085-Centos7 部署 Zabbix5.0/img_005.png)

检查所有参数，然后点击Next step进行下一步

![](085-Centos7 部署 Zabbix5.0/img_006.png)

如下界面则zabbix安装完成，点击Finish完成安装

![](085-Centos7 部署 Zabbix5.0/img_007.png)

登录zabbix，默认用户名为Admin，密码为zabbix

![](085-Centos7 部署 Zabbix5.0/img_008.png)

![](085-Centos7 部署 Zabbix5.0/img_009.png)

配置中文语言

点击左下角User settings，选择Language为Chinese（zh_CN）

![](085-Centos7 部署 Zabbix5.0/img_010.png)

*来源：jianshu.com/p/9fadc3341873*
