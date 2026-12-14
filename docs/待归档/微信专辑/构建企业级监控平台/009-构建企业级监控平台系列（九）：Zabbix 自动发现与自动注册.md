---
title: "构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册"
author: "民工哥技术之路"
date: 2023-10-12
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544871&idx=2&sn=c13dc95bf11375fe8df8bbf06119c61a&chksm=e918553bde6fdc2d55161efa8e4b94fb3fe97a4acb73c5f095945495d68541ac113446d248f7#rd
tags: [wechat]
---
Zabbix 设置**自动添加主机两种方法**：**自动注册、自动发现**。

## Zabbix 自动发现

#### 自动发现概述

Zabbix 是一个广泛使用的监控系统，它支持多种自动发现方式，其中之一就是通过自动发现功能发现被监控对象。自动发现功能能够提高监控系统的效率，因为它能够自动发现并添加新的主机或服务，使得管理员无需手动添加监控对象。

#### 自动发现的应用场景

自动发现功能适用于那些需要频繁添加新主机或新服务的场景，比如云端环境、容器化环境、动态扩展的集群等。

举个例子，当一个新的物理机接入集群时，自动发现功能会自动检测该物理机并将其添加到监控系统中。同样地，当一个新的服务添加到集群中时，自动发现功能也会自动检测该服务并将其添加到监控系统中。

#### 自动发现规则

自动发现规则主要针对企业批量添加主机，如果使用传统办法去单个添加设备、分组、项目、图像……，这是一个任务量巨大的一个工程，由此引入自动发现规则。

自动发现规则由服务端主动发起，Zabbix Server 开启发现进程，定时扫描局域网中 IP 服务器、设备，实现自动发现主机、自动将主机添加到主机组、自动加载模板、自动创建项目（item）、自动创建图像等功能。

更多关于企业级监控平台系列的学习文章，请参阅：[构建企业级监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)，本系列持续更新中。

#### 自动发现的实现方式

Zabbix提供多种自动发现方式：

###### 基于SNMP的自动发现

SNMP（Simple Network Management Protocol，简单网络管理协议）是一种网络管理协议，它可以用于收集和管理网络设备和服务器等信息。Zabbix可以通过SNMP自动发现被监控对象，并自动添加到监控系统中。

示例:

```
UserParameter=.1.3.6.1.2.1.25.4.2,"/usr/bin/snmpwalk -v 2c -c public $1 .1.3.6.1.2.1.25.4.2" \ #SNMP自动发现硬盘
DiscoveryRuleName=SNMP Disk Discovery
Key=.1.3.6.1.2.1.25.4.2
Type=SNMPv2 agent
SNMPCommunity=public
SNMPOptions=
snmp_port=161
```

###### 基于agent的自动发现

Zabbix agent是一种用于从被监控主机收集信息并发送给监控系统的客户端程序。Zabbix可以通过agent自动发现被监控主机，并自动添加到监控系统中。

示例:

```
DiscoveryRuleName=Zabbix Agent Processes
Type=Zabbix agent
Key=proc.num
UpdateInterval=60
Delay=3600
UserParameter=proc.num,/bin/echo $(/bin/ps aux | /bin/grep -v grep | /bin/grep $1 | /usr/bin/wc -l) #自动发现Zabbix agent运行的进程数量
```

###### 基于JMX的自动发现

JMX（Java Management Extension）是用于监控Java应用程序的一种标准。Zabbix可以通过JMX自动发现Java应用程序，并自动添加到监控系统中。

示例:

```
DiscoveryRuleName=JMX Tomcat Discovery
Type=JMX
Key=JMXObjectName
JMXUrl=service:jmx:rmi:///jndi/rmi://$1:$2/jmxrmi
JMXUser=zabbix
JMXPassword=zabbix
JMXObjectName=Tomcat:name=*
JMXTimeout=30s #自动发现Tomcat应用程序
```

#### 自动发现配置注意事项

在使用自动发现功能时，需要注意以下几点：

- 1、Zabbix的自动发现规则需要事先配置好，并指定对应的操作，如添加、更新或删除监控对象等。
- 2、Zabbix的自动发现功能需要管理员有足够的权限才能被运行，因此需要管理员授予相应的权限。
- 3、自动发现功能依赖于监控系统的运行环境，因此需要管理员事先配置好监控系统的环境。

更多关于企业级监控平台系列的学习文章，请参阅：[构建企业级监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)，本系列持续更新中。

#### 配置实现自动发现

zabbix-server主动发现zabbix-agent

- step1 删除之前添加的server2设备
- step2 配置—动作—自动发现—启用![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_001.png)step3 点击Auto discovery Linux servers—添加触发条件—更新![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_002.png)step4 配置—自动发现—Local network![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_003.png)step5 修改IP范围和时间间隔—已启功—更新![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_004.png)step6 配置—主机—等待1min左右，刷新页面—server2被自动发现![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_005.png)

#### 总结

Zabbix的自动发现功能是一个非常强大的工具，它可以自动发现被监控对象并自动添加到监控系统中，提高了监控系统的效率。管理员可以根据不同的被监控对象选择不同的自动发现方式，如SNMP、agent和JMX等。在配置自动发现功能时，需要注意事先配置好自动发现规则并授权管理员对应的权限，以确保自动发现功能能够正常运行。

## Zabbix 自动注册

#### 概述

手动添加客户端非常耗时间，增加人力、时间成本。为了满足监控企业成千上万台服务器，zabbix提供了自动发现与自动注册的功能，自动批量发现局域网中的服务器，并自动添加到zabbix监控平台

自动发现（被动模式）：由服务端主动发起，Zabbix Server开启发现进程，定时扫描局域网中IP服务器、设备。实现自动将发现主机、自动将主机添加到主机组、自动加载模板、自动创建项目（item）、自动创建图像等功能。缺点：当 Agent服务器过多的时候采用自动发现，zabbix-server压力会比较大，自动添加主机进度就会非常慢。

自动注册（主动模式）：Zabbix Server 等待 Zabbix Agent主动上报。由客户端主动发起，客户端必须安装并启动Agentd，否则无法被自动注册添加至主机列表。对于使用SNMP的要采用自动发现。缺点：agent有可能找不到Server。

PS：主动还是被动是基于agent而言，不管是主动还是被动模式都是在agent端进行配置

#### 自动注册规则

Zabbix的自动注册规则主要用于Agent主动且自动向Server注册，适用于当前云环境下的监控。Zabbix-Server在收到Zabbix-Agent的注册请求时，如果没有收到IP地址的值，则使用Zabbix-Agent和Zabbix-Server建立TCP连接时使用的IP地址

#### zabbix配置自动注册

zabbix-agent主动向zabbix-server注册

- step1 添加zabbix-agent：（server3）

```
rpm -ivh zabbix-agent-4.4.1-1.el7.x86_64.rpm
```

编辑agent配置文件：

```
vim /etc/zabbix/zabbix_agentd.conf

98 Server=172.25.254.1 #zabbix被动模式要来取的ip地址（zabbix-server）
139 ServerActive=172.25.254.1 #zabbix主动模式要发送的ip地址（zabbix-server）
150 Hostname=server3 

systemctl start zabbix-agent

netstat -antlp | grep 10050
```

![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_006.png)

- step2 在zabbix-web中刷新—server3出现：

这是上一步骤自动发现的结果，删除server3
![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_007.png)

- step3 配置—自动发现—停用 ![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_008.png)
- step4 配置—动作—自动注册—创建动作 ![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_009.png)
- step5 动作—名称—触发条件—启用—添加 ![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_010.png)
- step6 动作—操作—新的 ![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_011.png)
- step7 添加主机—添加 ![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_012.png)
- step8 添加到主机群组—选择群组—添加 ![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_013.png)
- step9 与模版关联—选择模版—添加—更新 ![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_014.png)![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_015.png)![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_016.png)
- step10 配置—主机—等待1min左右，刷新页面—server3自动注册成功![](009-构建企业级监控平台系列（九）：Zabbix 自动发现与自动注册/img_017.png)以上就是今天要和大家分享的关于Zabbix 自动发现与自动注册的知识点。更多关于企业级监控平台系列的学习文章，请参阅：[构建企业级监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)，本系列持续更新中。

> *链接：https://blog.csdn.net/nigar_/article/details/104946425*
