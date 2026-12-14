---
title: "进阶分布式系统架构系列（六）：Zookeeper 选举机制"
author: "民工哥技术之路"
date: 2023-08-24
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247543207&idx=2&sn=3cd6519c4219fb7aecde9539ed994f96&chksm=e9184cbbde6fc5ad1e1ff770b9453b17088f6943bde1982515b881c83c782791ccb51c122654#rd
tags: [wechat]
---
## Zookeeper 集群中节点的角色

在Zookeeper集群中节点的角色分为三种，分别为：Leader，Follower，Observer。

Leader服务器是Zookeeper集群工作的核心，主要作用是：

- 事务请求的唯一调度和处理者，保证集群事务处理的顺序性；
- 集群内部各个服务器的调度者

Follower服务器是Zookeeper集群的跟随者，主要作用是：

- 处理客户端的非事务请求（读的请求），转发事务请求给Leader服务器；
- 参与事务请求Proposal的投票；
- 参与Leader选举的投票。

Observer是集群中的观察者，主要作用是：

- 观察Zookeeper集群的最新状态变化并且将这些状态同步过来，对其非事务请求可以进行独立处理，对于事务请求，则会转发给Leader服务器进行处理；
- Observer不会参与任何形式的投票，包括事务请求Proposal的投票和Leader选举投票。

## 选举机制中的概念

- SID：服务器ID。用来唯一标识一台ZooKeeper集群中的机器，每台机器不能重复，和myid一致。
- ZXID：事务ID。ZXID是一个事务ID，用来标识一次服务器状态的变更。在某一时刻，集群中的每台机器的ZXID值不一定完全一致，这和 ZooKeeper服务器对于客户端“更新请求”的处理逻辑有关。
- Epoch：每个Leader任期的代号。没有Leader时同一轮投票过程中的逻辑时钟值是相同的。每投完一次票这个数据就会增加。
- LOOKING：选举中，正在寻找Leader
- FOLLOWING：随从状态，同步leader状态，参与投票
- Leader：领导者，差不多是master，在zookeeper中只有leader才有写的权限，following只有读的权限
- OBSERVING：观察者状态，不同leader状态，不参与投票

## 为什么要进行Leader选举？

首先Leader的主要作用是保证分布式数据一致性，即每个节点的存储的数据同步。

#### 核心选举原则

- Zookeeper集群中只有超过半数以上的服务器启动，集群才能正常工作；
- 在集群正常工作之前，myid小的服务器给myid大的服务器投票，直到集群正常工作，选出Leader；
- 选出Leader之后，之前的服务器状态由Looking改变为Following，以后的服务器都是Follower。
- 如果集群没有Leader（非全新选举），Epoch大的服务器当选leader；
- 如果Epoch相等，比较ZXID（事物ID），事物ID大的，当选leader；
- 如果Epoch相等，ZXID相等，则比较myId（服务器id），服务器id大的当选Leader，服务器id是不重复；

#### 选举过程中服务器的状态

- looking：寻找leader状态。当服务器处于该状态时，它会认为当前集群中没有leader，因此需要进去leader选举状态。
- leading：领导者状态。服务器角色为leader
- following：跟随者状态。服务器角色为follower。
- observing：观察者状态。服务器角色是observer。

#### 选举前提

###### Zookeeper 服务器处于 LOOKING 竞选状态

此时说明 Zookeeper 服务器集群处于群龙无首状态，另外，观察者状态不能参与竞选投票。

###### Zookeeper 集群规模至少要2台机器

集群规则为：2N + 1台，N > 0，即最少需要 3 台。因为 ZK 集群的机制是只要超过半数的节点正常，集群就能正常提供服务。只有在 ZK 节点挂得太多，只剩一半或不到一半节点能工作时，集群才会失效。

## 选举流程

![](006-进阶分布式系统架构系列（六）：Zookeeper 选举机制/img_001.png)

## 两种情况Leader选举过程

- 服务器初始化启动；
- 服务器运行期间无法和Leader保持连接，Leader节点崩溃，逻辑时钟崩溃。

针对发生Leader选举的两种情况，Zookeeper集群的选举机制有两种，下面我们详细的介绍一下针对这两种情况的选举机制。

#### 服务器初始化启动

![](006-进阶分布式系统架构系列（六）：Zookeeper 选举机制/img_002.png)Zookeeper由于其自身的性质，一般建议选取奇数节点搭建分布式服务器集群。我们以3个节点组成的服务器集群为例，说明服务器初始化时的选举过程。启动第一台安装Zookeeper的节点时，无法单独进行选举，启动第二台的时候，两节点之间进行通信，开始选举Leader。

（1）：集群中的每个Server投出一票。首先它们选自己为Leader,投票的内容为（SID,ZXID）。SID即Server的id(安装Zookeeper时配置文件中所配置的myid);ZXID即事务id(集群中每个节点的更新程度，ZXID越大代表Server对Znode的操作越新)。由于服务器初始化，每个Server上的Znode为0，所以Server1投的票为（1,0），Server2为（2,0）。两个Server将各自投票发给集群中的其他机器。

（2）：每个Server接收来自其他Server的投票。集群中的每个Server先判断投票有效性。例如：检查是不是本轮的投票，是不是来自Looking状态的服务器的投票。

（3）：对接收到的投票进行处理

首先对比ZXID，ZXID大的服务器优先选为Leader，若ZXID相同，在初始化的时候，每个Server的ZXID都为0.在这种情况下就会比较myid，myid大的选出来做Leader。

对于Server1而言，它接收到的投票为（2,0），因为自身的票为（1,0），根据上面的规则进行比较之后Server1就会选择Server2为Leader,将自己的投票更新为（2,0）。而Server2接收到的投票为Server1的（1,0）由于比自己的投票小所以Server2的投票不变，Server1和Server2将再次投票，投出的票都为（2,0）。

（4）：统计投票，每次投票之后，服务器都会统计投票信息，如果判定某个Server有过半的票数投它，那么该Server将会作为Leader。对于Server1和Server2而言，第二次投票的时候可以统计出有两台机器接收到了（2,0）的投票信息，则选出Server2为Leader。

（5）：选出Leader之后会改变服务器状态，Leader服务器的状态更新为Leading,Follower将状态修改为Following。

服务器初始化状态的选举机制到此结束。

#### 服务器运行期间的Leader选举

![](006-进阶分布式系统架构系列（六）：Zookeeper 选举机制/img_003.png)Zookeeper运行期间，如果有新的Server加入，或者非Leader的Server宕机，那么Leader将会同步数据到新的Server或者寻找其他备用Server替代宕机的Server.若Leader宕机，此时集群暂停对外服务，开始在内部选举新的Leader。假设当前集群中有Server1，Server2，Server3三台服务器，Server2为当前集群的Leader,由于意外情况Server2宕机了，便开始进入选举的状态。具体的选举过程如下：

（1）：首先变更状态，其他的非Observer服务器将自己的状态修改为Looking,然后开始进入Leader的选举；

（2）：每个Server发出一个（SID,ZXID），由于次集群已经运行过，所以每个Server上的ZXID可能不同。假设Server1的ZXID为245，Server3的为111，第一轮投票中Server1和Server3都投自己分别为（1,245），（3,122）将自己的票发送给集群中的所有机器。

（3）：每个Server接收到其他Server的投票，下来的步骤与初始化的投票处理规则相同（初始选举机制步骤（3）再次发起投票直到统计到某个Server的投票数超过半数即选举出Leader,然后执行初始化步骤（5））。

服务器运行期间的Leader选举到此结束。

## 总结

通常哪台服务器上的数据越新，那么越有可能成为Leader。因为数据越新，它的ZXID 也就越大，也就越能够保证数据的恢复。如果集群中有几个服务器有相同的ZXID，那么SID较大的那台服务器成为Leader。

> *参考文章：https://blog.csdn.net/qq_44226091/article**/details/130011193 https://blog.csdn.net/qq_42697508**/**article/details/124624711*
