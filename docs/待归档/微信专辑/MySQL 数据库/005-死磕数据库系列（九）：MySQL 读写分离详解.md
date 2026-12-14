---
title: "死磕数据库系列（九）：MySQL 读写分离详解"
author: "民工哥技术之路"
date: 2023-02-17
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535829&idx=2&sn=e090a46138897d9de8e1c427cab154ff&chksm=e91829c9de6fa0df3bbf229b54a665e619108cc08b8010fa9fdac9138459ad3c4476c8f23859#rd
tags: [wechat]
---
上一期我们学习了：[死磕数据库系列（八）：**MySQL 主从同步详解**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535792&idx=2&sn=4775463b0e647e30b95affe7bc6e9ab0&chksm=e91829acde6fa0ba5136ba37e7b815397f1d2b629bec509ad22f4966900680049cc14ce09fef&scene=21#wechat_redirect) ，当业务量到达一定程度时，数据库的负载压力就会随之越来越明显，这个时候我们就面临如何解决这个问题的困境。我们发现其实数据库大部分的负载压力源于读，而不是写，所以，读写分离技术就随之出现。

但是，有一些技术同学可能对于“读写分离”了解不多，认为数据库的负载问题都可以使用“读写分离”来解决。![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_002.png)这其实是一个非常大的误区，我们要用“读写分离”，首先应该明白“读写分离”是用来解决什么样的问题的，而不是仅仅会用这个技术。

## 读写分离概述

###### 读写分离的基本原理

基本的原理是让主数据库处理事务性增、删、改操作（INSERT、DELETE、UPDATE），而从数据库处理 SELECT 查询操作。数据库复制被用来把事务性操作导致的变更同步到集群中的从数据库。

###### 为什么要读写分离

- 面对越来越大的访问压力，单台的服务器性能成为瓶颈，需要分担负载。
- 因为数据库的“写”（写10000条数据可能要3分钟）操作是比较耗时的。
- 但是数据库的“读”（读10000条数据可能只要5秒钟）。
- 所以读写分离，解决的是，数据库的写入，影响了查询的效率。

###### 什么时候要读写分离

数据库不一定要读写分离，如果程序使用数据库较多时，而更新少，查询多的情况下会考虑使用。利用数据库主从同步，再通过读写分离可以分担数据库压力，提高性能。

###### MySQL读写分离的基础

实现方式主要基于 mysql 的主从复制，通过路由的方式使应用对数据库的写请求只在master上进行，读请求在slave上进行。

## 实现读写分离的原理与方案

###### 1、基于 MySQL proxy 代理的方式

在应用和数据库之间增加代理层，代理层接收应用对数据库的请求，根据不同请求类型转发到不同的实例，在实现读写分离的同时可以实现负载均衡。

- 实现原理![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_003.png)
- 开源方案

MySQL的代理最常见的是mysql-proxy、cobar、mycat、Atlas等。这种方式对于应用来说，MySQL Proxy是完全透明的，应用则只需要连接到MySQL Proxy的监听端口即可。当然，这样proxy机器可能成为单点失效，但完全可以使用多个proxy机器做为冗余，在应用服务器的连接池配置中配置到多 个proxy的连接参数即可。

- mysql-proxy是一个轻量的中间代理，是官方提供的mysql中间件产品可以实现负载平衡，读写分离，failover等，依靠内部一个lua脚本实现读写语句的判断。项目地址：https://github.com/mysql/mysql-proxy ，该项目已经六七年没有维护了，官方也不建议应用于生成环境。
- cobar是阿里提供的一个中间件，已经停止更新。项目地址：httphttps://github.com/alibaba/cobar
- mycat的前身就是cobar，活跃度比较高，完全使用java语言开发。项目地址：https://github.com/MyCATApache/Mycat-Server，该项目当前已经有8.3k的点赞量。
- moeba（变形虫）是阿里工程师陈思儒基于java开发的一款数据库读写分离的项目(读写分离只是它的一个小功能)，与MySQL官方的MySQL Proxy相比，作者强调的是amoeba配置的方便（基于XML的配置文件，用SQLJEP语法书写规则，比基于lua脚本的MySQL Proxy简单）。下载地址：https://sourceforge.net/projects/amoeba/。
- Atlas奇虎360的一个开源中间代理，是在mysql官方mysql-proxy 0.8.2的基础上进行了优化，增加一些新的功能特性。项目地址: https://github.com/Qihoo360/Atlas，该项目当前已经有4.4k的点赞量。

###### 基于应用内路由的方式

基于应用内路由的方式即为在应用程序中实现，针对不同的请求类型去不同的实例执行sql。

- 实现原理

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_004.png)

- 实现方案

基于spring的aop实现: 用aop来拦截spring项目的dao层方法，根据方法名称就可以判断要执行的sql类型(即是read还是write类型)，进而动态切换主从数据源。类似项目有：

多数据源切换：https://gitee.com/baomidou/dynamic-datasource-spring-boot-starter

###### 基于 mysql-connector-java 的 jdbc 驱动方式

- 实现原理

使用mysql驱动`Connector/J`的可以实现读写分离。即在jdbc的url中配置为如下的形示：

```
jdbc:mysql:replication://master,slave1,slave2,slave3/test
```

- 实现方案

java程序通过在连接MySQL的jdbc中配置主库与从库等地址，jdbc会自动将读请求发送给从库，将写请求发送给主库，此外，mysql的jdbc驱动还能够实现多个从库的负载均衡。

- 关于mysql的jdbc说明官方文档地址https://dev.mysql.com/doc/connector-j/8.0/en/connector-j-reference-jdbc-url-format.html
- 关于mysql的读写分离文档地址：https://dev.mysql.com/doc/connector-j/8.0/en/connector-j-source-replica-replication-connection.html

###### 基于sharding-jdbc的方式

sharding-sphere是强大的读写分离、分表分库中间件，sharding-jdbc是sharding-sphere的核心模块。

- 实现原理

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_005.png)

- 实现方案

sharding-jdbc 可以与springboot集成。官方网址：https://shardingsphere.apache.org/

```
<dependency>
    <groupId>org.apache.shardingsphere</groupId>
    <artifactId>sharding-jdbc-spring-boot-starter</artifactId>
    <version>4.0.1</version>
</dependency>
```

###### 总结

以上四种方案各有优缺点，基于MySQL proxy代理的方式对于应用来说相对简单，但是在项目稳定性、事务支持性等方面还存在问题；而基于应用内路由的方式固然灵活度比较高，但是也增加了应用逻辑的复杂度；基于mysql-connector-java的jdbc驱动和sharding-jdbc的方式在使用上相对简单，但限制了需要使用java开发。

## 读写分离实战操作（主从复制基础上）

###### 安装 Java 环境

amobea 服务器IP为192.168.169.202（在主从复制的基础上进行读写分离）

```
因为 Amoeba 基于是 jdk1.5 开发的，所以官方推荐使用 jdk1.5 或 1.6 版本，
高版本不建议使用。
 
将jdk-6u14-linux-x64.bin 和 amoeba-mysql-binary-2.2.0.tar.gz.0 
上传到/opt目录下。
 
cd /opt/
cp jdk-6u14-linux-x64.bin /usr/local/
 
cd /usr/local/
chmod +x jdk-6u14-linux-x64.bin 
./jdk-6u14-linux-x64.bin
按空格到最后一行，按yes，按回车。
 
mv jdk1.6.0_14/ /usr/local/jdk1.6
 
vim /etc/profile
export JAVA_HOME=/usr/local/jdk1.6
export CLASSPATH=$CLASSPATH:$JAVA_HOME/lib:$JAVA_HOME/jre/lib
export PATH=$JAVA_HOME/lib:$JAVA_HOME/jre/bin/:$PATH:$HOME/bin
export AMOEBA_HOME=/usr/local/amoeba
export PATH=$PATH:$AMOEBA_HOME/bin
#在末尾加入
 
source /etc/profile
java -version
 
##安装 Amoeba软件##
mkdir /usr/local/amoeba
tar zxvf /opt/amoeba-mysql-binary-2.2.0.tar.gz -C /usr/local/amoeba/
chmod -R 755 /usr/local/amoeba/
/usr/local/amoeba/bin/amoeba
//如显示amoeba start|stop 说明安装成功
```

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_006.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_007.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_008.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_009.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_010.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_011.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_012.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_013.png)

###### 配置 Amoeba读写分离，两个 Slave 读负载均衡

在Master、Slave1、Slave2 的mysql上开放权限给 Amoeba 访问。

```
grant all on *.* to test@'192.168.169.%' identified by '123456';
```

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_014.png)

###### amoeba服务器配置amoeba服务

```
cd /usr/local/amoeba/conf/
 
cp amoeba.xml amoeba.xml.bak
 
vim amoeba.xml                  
#修改amoeba配置文件
 
30修改
<property name="user">amoeba</property>
 
32修改
<property name="password">123456</property>
 
115修改
<property name="defaultPool">master</property>
 
117去掉注释–
<property name="writePool">master</property>
<property name="readPool">slaves</property>
```

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_015.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_016.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_017.png)

###### 修改数据库配置文件

```
cp dbServers.xml dbServers.xml.bak
 
vim dbServers.xml               
#修改数据库配置文件
 
23注释掉
作用：默认进入test库 以防mysql中没有test库时，会报错
<!-- mysql schema 
<property name="schema">test</property>
-->
 
26修改
<!-- mysql user -->
<property name="user">test</property>
 
28-30去掉注释
<property name="password">123456</property>
 
45修改，设置主服务器的名Master
<dbServer name="master"  parent="abstractServer">
 
48修改，设置主服务器的地址
<property name="ipAddress">192.168.223.10</property>
 
52修改，设置从服务器的名slave1
<dbServer name="slave1"  parent="abstractServer">
 
55修改，设置从服务器1的地址
<property name="ipAddress">192.168.223.9</property>
 
58复制上面6行粘贴，设置从服务器2的名slave2和地址
<dbServer name="slave2"  parent="abstractServer">
<property name="ipAddress">192.168.223.11</property>
 
65修改
<dbServer name="slaves" virtual="true">
 
71修改
<property name="poolNames">slave1,slave2</property>
 
/usr/local/amoeba/bin/amoeba start&         
#启动Amoeba软件，按ctrl+c 返回
 
netstat -anpt | grep java             
#查看8066端口是否开启，默认端口为TCP 8066
```

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_018.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_019.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_020.png)

## 测试读写分离

在客户端（192.168.169.200）服务器上进行测试：

使用yum快速安装MySQL虚拟客户端

```
yum install -y mariadb mariadb-server mysql -u amoeba -p123456 -h 192.168.169.201 -P8066   
```

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_021.png)

通过amoeba服务器代理访问mysql ，在通过客户端连接mysql后写入的数据只有主服务会记录，然后同步给从服务器![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_022.png)

###### 主服务器上

```
create database zzz; use zzz;create table ceshi (id int(10),name varchar(10),address varchar(10));
```

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_023.png)

###### 关闭两个从服务器同步

```
stop slave;         #关闭同步 use zzz;
```

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_024.png)

###### 在两个从服务器分别加数据

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_025.png)

###### 在主服务器加数据

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_026.png)

###### 查看客户端服务器

```
use zzz;
select * from test;   
客户端会分别向slave1和slave2读取数据，显示的只有在
两个从服务器上添加的数据，没有在主服务器上添加的数据
 
insert into test values('4','zb','four');   
只有主服务器上有此数据
```

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_027.png)

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_028.png)![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_029.png)

之后在两个从服务器上执行 start slave; 即可实现同步在主服务器和客户机上添加的数据

```
start slave；
```

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_030.png)

更多关于MySQL读写分离实践的操作与配置，请参考以下往期推送的文章：

- [Mysql+Mycat实现数据库主从同步与读写分离](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247485333&idx=1&sn=71a60b1deb210100623b6fe120ab867b&chksm=e91b6289de6ceb9fa70aa0ba50b15420e0b4f6e93aed956882801150d81b98d73ca9234f1268&scene=21#wechat_redirect)
- [Sharding-Jdbc 实现读写分离](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247518693&idx=2&sn=3f9ea1e6ceaee5313b36aacf53bbb3c3&chksm=e918ecf9de6f65ef7d8b007e28599d3d3c56b9e19a4f937fc97847908372a8dea7ed36c28ec7&scene=21#wechat_redirect)
- [SpringBoot 实现 MySQL 读写分离技术](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247517155&idx=2&sn=59d80eadd3feb13cd893244c8dc99be9&chksm=e918e6ffde6f6fe9a8f617073526062bf655e4a79f8de0ad90570208af2f2e3c35fb8e210be3&scene=21#wechat_redirect)
- [ProxySQL+Mysql实现数据库读写分离实战](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247486048&idx=1&sn=1d49836fa45e87374d5cfead117b5d73&chksm=e91b6f7cde6ce66a47bb1873a7f21861e971ae45815bd79f32daf198417cdf33247a3fbee47a&scene=21#wechat_redirect)

> 参考链接如下： *https://blog.csdn.net/weixin_44842613/**article/details/116604132**https://blog.csdn.net/FateZRK/article/**details/125526077*

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_031.png)

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_032.png)

[你还在用 Xshell？试试这款跨平台 SSH 终端工具吧！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535792&idx=1&sn=8c1a03e91eb58b89522b7f5da4b9afce&chksm=e91829acde6fa0ba282c977c427ca1b3f5aaceb1a1537b7f2305cdbc171052575b1e5fea109d&scene=21#wechat_redirect)

[最牛逼的监控系统，不接受反驳！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535746&idx=1&sn=35f41b949c51fe7273ae9af428c73749&chksm=e918299ede6fa08879adbf181da4e7b1a96d94e39da57b8111e11f83528886f7f1581f63bc2e&scene=21#wechat_redirect)

[98家央企及下属409家上市企业全名单（ 2023版）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535736&idx=1&sn=943bf578022b3adb2b661252cb6c5ed5&chksm=e9182964de6fa072753e9ae9aa5baf64cb142c4e64e29a0598303f7d98232a61f49fe75b344d&scene=21#wechat_redirect)

[干掉 VPN ！下一代内核级虚拟网络组网神器横空出世](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535696&idx=1&sn=39b634c094fcbd029d2ebedd14bf199a&chksm=e918294cde6fa05a76288f563d374eb24e5bcf7267c14b644f4e4e7d1ec6d19c3a400c7ab909&scene=21#wechat_redirect)

[开工第一天！就把 Zabbix 换成了 Prometheus](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535644&idx=1&sn=6fbf22cffb49ac46d80fce99b1e6a2c7&chksm=e9182900de6fa016cd37d5b44b2c5d40a3d27f3fac765343a54e99ad1dece341fbf594ea40f4&scene=21#wechat_redirect)

[Linux 6.0 生命周期结束！再见！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535609&idx=1&sn=e9610016684046dd5bbcd12781dd8a33&chksm=e9182ee5de6fa7f3bd9153358763801dcaac341526c978c99328d50e43460876939327e5b80f&scene=21#wechat_redirect)

[死磕数据库系列（八）：MySQL 主从同步详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535792&idx=2&sn=4775463b0e647e30b95affe7bc6e9ab0&chksm=e91829acde6fa0ba5136ba37e7b815397f1d2b629bec509ad22f4966900680049cc14ce09fef&scene=21#wechat_redirect)

![](005-死磕数据库系列（九）：MySQL 读写分离详解/img_033.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
