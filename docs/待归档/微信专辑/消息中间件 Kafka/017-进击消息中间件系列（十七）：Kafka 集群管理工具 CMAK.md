---
title: "进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK"
author: "民工哥技术之路"
date: 2023-08-11
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247542728&idx=2&sn=347f0260bb44e0fc18efd1e389fb5d09&chksm=e91842d4de6fcbc25b2682f6b7e79c9975626e9648165825f7bccb2c47e04d11a768560cc85f#rd
tags: [wechat]
---
在正式介绍今天的主角之前，我们先来了解一下另一个好用的工具，prettyZoo 客户端。

## prettyZoo 客户端

kafka依赖zookeeper，我难免就需要看看zookeeper中究竟存储了kafka的哪些数据，这边介绍一款高颜值的客户端工具prettyZoo。PrettyZoo是一款基于Apache Curator 和 JavaFX 实现的 Zookeeper 图形化管理客户端，使用非常简单。

下载地址：https://github.com/vran-dev/PrettyZoo![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_001.png)界面化操作zookeeper![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_002.png)

注：kafka部署时配置文件中配置zookeeper地址的时候，可以采用如下的方式，带上目录，比如xxxx:2181/kafka或者xxxx:2181/kafka1,可以避免冲突。

```
#配置连接 Zookeeper 集群地址（在 zk 根目录下创建/kafka，方便管理）
zookeeper.connect=hadoop102:2181,hadoop103:2181,hadoop104:2181/kafka
```

为了简化开发者和服务工程师维护Kafka集群的工作，yahoo构建了一个叫做Kafka管理器的基于Web工具，叫做 Kafka Manager（已改名为 cmak）。![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_003.png)这个管理工具可以很容易地发现分布在集群中的哪些topic分布不均匀，或者是分区在整个集群分布不均匀的的情况。

## kafka-manager 简介

kafka-manager是目前最受欢迎的kafka集群管理工具，最早由雅虎开源，用户可以在Web界面执行一些简单的集群管理操作。具体支持以下内容：

- 管理多个集群
- 轻松检查群集状态（主题，消费者，偏移，代理，副本分发，分区分发）
- 运行首选副本选举
- 使用选项生成分区分配以选择要使用的代理
- 运行分区重新分配（基于生成的分配）
- 使用可选主题配置创建主题（0.8.1.1具有与0.8.2+不同的配置）
- 删除主题（仅支持0.8.2+并记住在代理配置中设置delete.topic.enable = true）
- 主题列表现在指示标记为删除的主题（仅支持0.8.2+）
- 批量生成多个主题的分区分配，并可选择要使用的代理
- 批量运行重新分配多个主题的分区
- 将分区添加到现有主题
- 更新现有主题的配置

kafka-manager 项目地址：https://github.com/yahoo/kafka-manager。更多关于消息中间件 Kafka 系列的学习文章，请参阅：[消息中间件 Kafka](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect)，本系列持续更新中。

## kafka-manager部署

#### CMAK管理工具支持的范围

- 支持 Kafka 0.8以上版本
- Java 11+
- zookeeper必须是3.5+版本。可能有些会说要求这么多，还涉及zookeeper版本，那么你可以选择Kafka-manager的旧版本，比如1.3.3.23版本。

#### 下载安装包

使用Git或者直接从Releases中下载，此处从下面的地址下载：https://github.com/yahoo/kafka-manager/releases

注意上面地址下载下来的是源码包，需要进行编译，如果不想编译，可以直接下载编译好的kafka-manager-1.3.3.7.zip

#### 解压并配置

```
[root@kafka01 ~]# unzip -o kafka-manager-1.3.3.7.zip
[root@kafka01 ~]# mv kafka-manager-1.3.3.7 /data/kafka-manager
[root@kafka01 ~]# cd /data/kafka-manager
[root@kafka01 kafka-manager]# vim conf/application.conf
·······
#kafka-manager.zkhosts="localhost:2181"        #注释这一行，添加下面一行
kafka-manager.zkhosts="192.168.10.150:2181,192.168.10.151:2181,192.168.10.152:2181"
```

#### 启动 kafka-manager

```
#启动kafka-manager
[root@kafka01 kafka-manager]# nohup bin/kafka-manager >/dev/null 2>&1 &
 
#需要注意：kafka-manager默认的端口是9000，可通过-Dhttp.port在指定端口；-Dconfig.file=conf/application.conf指定配置文件；
[root@kafka01 kafka-manager]# nohup bin/kafka-manager -Dconfig.file=conf/application.conf -Dhttp.port=9001 &
 
[root@kafka01 kafka-manager]# lsof -i:9000
COMMAND   PID USER   FD   TYPE DEVICE SIZE/OFF NODE NAME
java    54414 root  109u  IPv4 150470      0t0  TCP *:cslistener (LISTEN)
```

通过浏览器访问http://192.168.10.150:9000![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_004.png)更多关于消息中间件 Kafka 系列的学习文章，请参阅：[消息中间件 Kafka](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect)，本系列持续更新中。

## kafka-mamager测试

#### 新建 Cluster1

点击【Cluster】>【Add Cluster】打开如下添加集群的配置界面：
输入集群的名字（如Kafka-Cluster-test）和 Zookeeper 服务器地址（如localhost:2181），选择最接近的Kafka版本（如0.10.1.1）

注意：如果没有在 Kafka 中配置过 JMX_PORT，千万不要选择第一个复选框。如果选择了该复选框，Kafka-manager 可能会无法启动。
![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_005.png)

#### 相关参数详解

###### Enable JMX Polling

是否开启 JMX 轮训，该部分直接影响部分 kafka broker 和 topic 监控指标指标的获取（生效的前提是 kafka 启动时开启了 JMX_PORT。主要影响如下指标的查看：broker/topic 的combined metrics 综合指标。![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_006.png)

###### Poll consumer information

是否开启获取消费信息，直接影响能够在消费者页面和 topic 页面查看消费信息。![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_007.png)![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_008.png)

###### Enable Active OffsetCache

是否开启 offset 缓存，决定 kafka-manager 是否缓存住 topic 的相关偏移量。

###### 其它参数

![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_009.png)

其他broker的配置可以根据自己需要进行配置，默认情况下，点击【保存】时，会提示几个默认值为1的配置错误，需要配置为>=2的值。提示如下。![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_010.png)新建完成后，运行界面如下：![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_011.png)

###### 查看TOPIC 信息

![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_012.png)

###### 查看broker信息

![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_013.png)更多关于消息中间件 Kafka 系列的学习文章，请参阅：[消息中间件 Kafka](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect)，本系列持续更新中。

#### 管理 kafka-mamager

###### 新建主题

点击【Topic】>【Create】可以方便的创建并配置主题。如下显示。

由于集群只有三个节点，故replication factor最多只能设置为3![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_014.png)![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_015.png)![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_016.png)![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_017.png)针对上面Topic->Create新建主题的配置，下面根据一张图讲解![](017-进击消息中间件系列（十七）：Kafka 集群管理工具 CMAK/img_018.png)在上图一个Kafka集群中，有两个服务器，每个服务器上都有2个分区。P0,P3可能属于同一个主题，也可能是两个不同的主题。

如果设置的Partitons和Replication Factor都是2，这种情况下该主题的分步就和上图中Kafka集群显示的相同，此时P0,P3是同一个主题的两个分区。P1,P2也是同一个主题的两个分区，Server1和Server2其中一个会作为Leader进行读写操作，另一个通过复制进行同步。

如果设置的Partitons和Replication Factor都是1，这时只会根据算法在某个Server上创建一个分区，可以是P0~4中的某一个（分区都是新建的，不是先存在4个然后从中取1个）。

更多关于消息中间件 Kafka 系列的学习文章，请参阅：[消息中间件 Kafka](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3002038547455180802#wechat_redirect)，本系列持续更新中。

> *来源：https://blog.csdn.net/yizhiniu_xuyw/article/**details/109240378*
