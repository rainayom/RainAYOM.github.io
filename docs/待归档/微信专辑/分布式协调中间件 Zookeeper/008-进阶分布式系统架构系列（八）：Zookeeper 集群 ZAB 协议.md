---
title: "进阶分布式系统架构系列（八）：Zookeeper 集群 ZAB 协议"
author: "民工哥技术之路"
date: 2023-08-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247543254&idx=2&sn=6f30476c18ec31d76a2e30ce30633349&chksm=e9184ccade6fc5dcf99807e92a9b677265d1cf5c7cbbdd209c0c1d5ccfea849bdb2e69b2fa6c#rd
tags: [wechat]
---
## ZAB 协议定义

ZAB 协议全称：Zookeeper Atomic Broadcast（Zookeeper 原子广播协议）。

ZAB 协议是为分布式协调服务 Zookeeper 专门设计的一种支持崩溃恢复和 原子广播协议，基于该协议，Zookeeper 实现了一种主备模式的系统架构来保持集群中各个副本之间数据一致性。

## ZAB 核心

ZAB协议的核⼼是定义了对于那些会改变Zookeeper服务器数据状态的事务请求的处理⽅式。即：

- 所有事务请求必须由⼀个全局唯⼀的服务器来协调处理，这样的服务器被称为Leader服务器，余下的服务器则称为Follower服务器， Leader服务器负责将⼀个客户端事务请求转化成⼀个事务Proposal（提议），并将该Proposal分发给集群中所有的Follower服务器，之后Leader服务器需要等待所有Follower服务器的反馈，⼀旦超过半数的Follower服务器进⾏了正确的反馈后，那么Leader就会再次向所有的Follower服务器分发Commit消息，要求其将前⼀个Proposal进⾏提交。

![](008-进阶分布式系统架构系列（八）：Zookeeper 集群 ZAB 协议/img_001.png)

## ZAB协议介绍

ZAB协议包括两种基本的模式：故障恢复和消息⼴播。

#### 故障恢复模式

当整个服务框架启动过程中，或者是Leader服务器出现⽹络中断、崩溃退出或重启等异常情况时，ZAB协议就会进⼊崩溃恢复模式，同时选举产⽣新的Leader服务器。当选举产⽣了新的Leader服务器，同时集群中已经有过半的机器与该Leader服务器完成了状态同步之后，ZAB协议就会退出恢复模式，其中，所谓的状态同步就是指数据同步，⽤来保证集群中过半的机器能够和Leader服务器的数据状态保持⼀致。

在故障恢复模式的时候，ZAB协议需要保证两个地方：

- 第一个是ZAB协议需要保证已经被leader提交的事务最终被所有的机器提交。
- 第二个是需要保证必须要丢弃掉那些只在leader上提交的事务。选举时如果选择ZXID最大的节点则可以保证这两点问题。

leader重新选举的条件是当leader宕机或发生故障，集群中少于一半的节点与当前leader保持连接。

#### 消息⼴播模式

当集群中已经有过半的Follower服务器完成了和Leader服务器的状态同步，那么整个服务框架就可以进⼊消息⼴播模式， 当⼀台同样遵守ZAB协议的服务器启动后加⼊到集群中，如果此时集群中已经存在⼀个Leader服务器在负责进⾏消息⼴播，那么加⼊的服务器就会⾃觉地进⼊数据恢复模式：找到Leader所在的服务器，并与其进⾏数据同步，然后⼀起参与到消息⼴播流程中去。

Zookeeper只允许唯⼀的⼀个Leader服务器来进⾏事务请求的处理， Leader服务器在接收到客户端的事务请求后，会⽣成对应的事务提议并发起⼀轮⼴播协议，⽽如果集群中的其他机器收到客户端的事务请求后，那么这些⾮Leader服务器会⾸先将这个事务请求转发给Leader服务器。

## 角色

#### Leader

一个ZooKeeper集群同一时间只会有一个实际工作的Leader，它会发起并维护与各Follwer及Observer间的心跳。所有的写操作必须要通过Leader完成再由Leader将写操作广播给其它服务器。

#### Follower

一个ZooKeeper集群可能同时存在多个Follower，它会响应Leader的心跳。Follower可直接处理并返回客户端的读请求，同时会将写请求转发给Leader处理，并且负责在Leader处理写请求时对请求进行投票。

#### Observer

角色与Follower类似，但是无投票权。

## leader选举规则

zxid最大表示服务器的日志是最全的，zxid相同情况下，myid最大

#### ZXID

ZXID 是 Zookeeper 集群中事务的唯一标识，保证全局有序。

ZXID 是一个 64 位整数, 高32位为周期号(epoch), 每个 Leader 被选举后都会增加 epoch 与上任 Leader 区分。低32位是 Leader 开始事务时分配的递增编号。

ZXID 中的 epoch 可以保证 Leader 崩溃重新选举后被丢弃的事务不会继续执行。

#### mid

每个ZooKeeper服务器，都需要在数据文件夹下创建一个名为myid的文件，该文件包含整个ZooKeeper集群唯一的ID（整数）。

例如，某ZooKeeper集群包含三台服务器，hostname分别为zoo1、zoo2和zoo3，其myid分别为1、2和3，则在配置文件中其ID与hostname必须一一对应，如下所示。在该配置文件中，server.后面的数据即为myid

## zk服务器状态

- Leading: 当前节点为集群 Leader，负责协调事务
- Following: 当前节点为 Follower ，Follower与Leader处于数据同步阶段
- Looking: 系统刚启动时或者Leader崩溃， 集群没有正在运行的 Leader, 正处于选举过程
- Observing: 节点跟随 Leader 保存系统最新的状态提供读服务，但不参与选举和事务投票

## 投票

#### 选票数据结构

每个服务器在进行领导选举时，会发送如下关键信息：

- logicClock 每个服务器会维护一个自增的整数，名为logicClock，它表示这是该服务器发起的第多少轮投票
- state 当前服务器的状态
- self_id 当前服务器的myid
- self_zxid 当前服务器上所保存的数据的最大zxid
- vote_id 被推举的服务器的myid
- vote_zxid 被推举的服务器上所保存的数据的最大zxid

#### 投票流程

###### 1.自增选举轮次

ZooKeeper规定所有有效的投票都必须在同一轮次中。每个服务器在开始新一轮投票时，会先对自己维护的logicClock进行自增操作。

###### 2.初始化选票

每个服务器在广播自己的选票前，会将自己的投票箱清空。该投票箱记录了所收到的选票。

例：服务器2投票给服务器3，服务器3投票给服务器1，则服务器1的投票箱为(2, 3), (3, 1), (1, 1)。票箱中只会记录每一投票者的最后一票，如投票者更新自己的选票，则其它服务器收到该新选票后会在自己票箱中更新该服务器的选票。

###### 3.发送初始化选票

每个服务器最开始都是通过广播把票投给自己。

###### 4.接收外部投票

服务器会尝试从其它服务器获取投票，并记入自己的投票箱内。如果无法获取任何外部投票，则会确认自己是否与集群中其它服务器保持着有效连接。如果是，则再次发送自己的投票；如果否，则马上与之建立连接。

###### 5.判断选举轮次

收到外部投票后，首先会根据投票信息中所包含的logicClock来进行不同处理：

- 外部投票的logicClock大于自己的logicClock。
- 外部投票的logicClock小于自己的logicClock。当前服务器直接忽略该投票，继续处理下一个投票。
- 外部投票的logickClock与自己的相等。当时进行选票PK。

###### 6.选票PK

选票PK是基于(self_id, self_zxid)与(vote_id, vote_zxid)的对比：

- 外部投票的logicClock大于自己的logicClock，则将自己的logicClock及自己的选票的logicClock变更为收到的logicClock。
- 若logicClock一致，则对比二者的vote_zxid，若外部投票的vote_zxid比较大，则将自己的票中的vote_zxid与vote_myid更新为收到的票中的vote_zxid与vote_myid并广播出去，另外将收到的票及自己更新后的票放入自己的票箱。如果票箱内已存在(self_myid, self_zxid)相同的选票，则直接覆盖。
- 若二者vote_zxid一致，则比较二者的vote_myid，若外部投票的vote_myid比较大，则将自己的票中的vote_myid更新为收到的票中的vote_myid并广播出去，另外将收到的票及自己更新后的票放入自己的票箱。

###### 7.统计选票

如果已经确定有过半服务器认可了自己的投票（可能是更新后的投票），则终止投票。否则继续接收其它服务器的投票。

###### 8.更新服务器状态

投票终止后，服务器开始更新自身状态。若过半的票投给了自己，则将自己的服务器状态更新为LEADING，否则将自己的状态更新为FOLLOWING。

## 工作模式

#### 广播模式

当集群正常运行过程中，Leader 使用广播模式保证各 Follower 节点的一致性。![](008-进阶分布式系统架构系列（八）：Zookeeper 集群 ZAB 协议/img_002.png)

- 1.Zookeeper 集群中每个节点都会存储系统数据的完整副本，可以独立处理读请求。
- 2.当 Follower 收到写请求时会将其转发给 Leader, 或者 Leader直接收到写请求；

Leader 为每个写请求分配唯一的全局有序的事务ID(Zookeeper Transaction Id, ZXID)， 并转化为事务 Proposal 提案发送到队列中（Leader为每个 Follower 服务器分配一个单独的队列），然后将需要广播的 Proposal 依次放到队列中取，并且根据 FIFO 策略进行消息发送。

- 3.Follower 从队列中收到Proposal提案后写事务日志（本地磁盘）但不提交，成功后返回 ACK 告知 Leader 可以进行提交。
- 4.Leader 收到过半 Follower 的 ACK 响应后（包括Leader自己，Leader对自己默认有一个ACK）发出 commit 请求执行提交
- 5.Follower收到commit命令后，按队列的顺序（zxid）进行提交，只有上一个事物提交完成之后才能进行下个事物的提交
- 6.Leader 收到过半 Follower 对 commit 请求的 ACK 响应后便认为事务已完成。
- 7.剩余的 Follower 则会放弃执行此次事务，进入数据同步阶段，与集群达成一致。Leader接收Follower发送过来的FOllOWERINFO（含有当前节点的Last的ZXID）然后往Follower发送NEWLEADER；

###### 同步策略

Leader根据Follower发送过来的LastZXID根据数据更新策略向Follower发送更新指令。

- SNAP ：如果Follower数据太老，Leader将发送快照SNAP指令给Follower同步数据；
- DIFF ：Leader发送从Follower.lastZXID到Leader.lastZXID议案的DIFF指令给Follower同步数据；
- TRUNC ：当Follower.lastZXID比Leader.lastZXID大时，Leader发送从Leader.lastZXID到Follower.lastZXID的TRUNC指令让Follower丢弃该段数据；

###### 恢复模式

集群启动或 Leader 崩溃时系统进入恢复模式，选举 Leader 并将集群中各节点的数据同步到最新状态。

###### 集群启动leader选举

![](008-进阶分布式系统架构系列（八）：Zookeeper 集群 ZAB 协议/img_003.png)1.初始状态下每个服务器互相广播（logicClock,mid,zxid)，初始化自身选票池（服务器A, 服务器A所选票的服务器B）。

2.接收到其他服务器投票信息进行选票PK更新选票池。

- server1接收到（1,2,0)、（1,3,0) 选票PK后选票池由（1，1）更新为（1，3）更新的票，（3，3）收到的票 。
- server2接收到（1,1,0)、（1,3,0) 选票PK后选票池由（2，2）更新为（2，3），（3，3）。
- server3接收到（1,1,0)、（1,2,0) 选票PK后选票池（3，3）不变更。

根据上述选票，三个服务器一致认为此时server3应该是Leader。因此server1和server2都进入FOLLOWING状态，而server3进入LEADING状态。之后Leader发起并维护与Follower间的心跳。

###### follower恢复选举

![](008-进阶分布式系统架构系列（八）：Zookeeper 集群 ZAB 协议/img_004.png)

1.Follower重启，或者发生网络分区后找不到Leader，会进入LOOKING状态并发起新的一轮投票。

2.识别leader

- 服务器3收到服务器1的投票后，将自己的状态LEADING以及选票返回给服务器1。
- 服务器2收到服务器1的投票后，将自己的状态FOLLOWING及选票返回给服务器1。

###### Leader重启选举

1.Leader（服务器3）宕机后，Follower（服务器1和2）发现Leader不工作了， 因此进入LOOKING状态并发起新的一轮投票，并且都将票投给自己。

2.广播更新选票，服务器1和2根据外部投票确定是否要更新自身的选票。这里有两种情况：

- 服务器1和2的zxid相同。例如在服务器3宕机前服务器1与2完全与之同步。此时选票的更新主要取决于myid的大小。
- 服务器1和2的zxid不同。在旧Leader宕机之前，其所主导的写操作，只需过半服务器确认即可，而不需所有服务器确认。换句话说，服务器1和2可能一个与旧Leader同步（即zxid与之相同）另一个不同步（即zxid比之小）。此时选票的更新主要取决于谁的zxid较大。

![](008-进阶分布式系统架构系列（八）：Zookeeper 集群 ZAB 协议/img_005.png)

如图所示：

- 服务器1的zxid为9，而服务器2的zxid为8，因此服务器2将自身选票更新为（2, 1, 9）3。
- 经过上一步选票更新后，服务器1与服务器2均将选票投给服务器1，因此服务器2成为Follower。
- 而服务器1成为新的Leader并维护与服务器2的心跳。
- 旧的Leader恢复后，进入LOOKING状态并发起新一轮领导选举，并将选票投给自己。
- 此时服务器1会将自己的LEADING状态及选票（3, 3, 9）返回给服务器3，
- 而服务器2将自己的FOLLOWING状态及选票（3, 1, 11）返回给服务器3。
- 服务器3了解到Leader为服务器1，且根据选票了解到服务器1确实得到过半服务器的选票，因此自己进入FOLLOWING状态。

###### leader commit后宕机，follower部分commit

![](008-进阶分布式系统架构系列（八）：Zookeeper 集群 ZAB 协议/img_006.png)

###### c1、c2 表示对提案P1、P2 对应的commit

## ZAB与Paxos的联系和区别

#### 联系

- 都存在⼀个类似于Leader进程的⻆⾊，由其负责协调多个Follower进程的运⾏。
- Leader进程都会等待超过半数的Follower做出正确的反馈后，才会将⼀个提议进⾏提交。
- 在ZAB协议中，每个Proposal中都包含了⼀个epoch值，⽤来代表当前的Leader周期，在Paxos算法中，同样存在这样的⼀个标识，名字为Ballot。

#### 区别

- Paxos算法中，新选举产⽣的主进程会进⾏两个阶段的⼯作，第⼀阶段称为读阶段，新的主进程和其他进程通信来收集主进程提出的提议，并将它们提交。第⼆阶段称为写阶段，当前主进程开始提出⾃⼰的提议。
- ZAB协议在Paxos基础上添加了同步阶段，此时，新的Leader会确保 存在过半的Follower已经提交了之前的Leader周期中的所有事务Proposal。这⼀同步阶段的引⼊，能够有效地保证Leader在新的周期中提出事务Proposal之前，所有的进程都已经完成了对之前所有事务Proposal的提交。
- 总的来说，ZAB协议和Paxos算法的本质区别在于，两者的设计⽬标不太⼀样，ZAB协议主要⽤于构建⼀个⾼可⽤的分布式数据主备系统，⽽Paxos算法则⽤于构建⼀个分布式的⼀致性状态机系统。

> *来源：https://blog.csdn.net/WangMapleWang/article/**details/127615691  https://blog.csdn.net/lengyingzhang**/article**/details/126290165*
