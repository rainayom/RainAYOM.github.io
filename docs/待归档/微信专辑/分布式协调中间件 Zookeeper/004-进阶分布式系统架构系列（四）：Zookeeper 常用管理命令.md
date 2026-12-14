---
title: "进阶分布式系统架构系列（四）：Zookeeper 常用管理命令"
author: "民工哥技术之路"
date: 2023-08-22
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247543132&idx=2&sn=aee6ac475262615dab2f4c001c1163a9&chksm=e9184c40de6fc55620b488dbce2e1a21602b3a51807b25e9e1b8b403c805653539ac7fddd528#rd
tags: [wechat]
---
## Zookeeper 常用管理命令

#### 节点操作

创建zookeeper节点语法

```
create [‐s] [‐e] [‐c] [‐t ttl] path [data] [acl]

-s #顺序节点
-e #临时节点
-c #容器节点
-t #可以给节点添加过期时间，默认禁用，需要通过系统参数启用

（-Dzookeeper.extendedTypesEnabled=true, znode.container.checkIntervalMs : (Java system property only) New in 3.5.1: The time interval in milliseconds for each check of candidate container and ttl nodes. Default is “60000”.)
```

###### 创建持久化节点

不指定参数默认创建的是持久化节点

```
[zk: localhost:2181(CONNECTED) 0] create /test data1
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_001.png)

###### 查看节点

```
[zk: localhost:2181(CONNECTED) 1] get /test
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_002.png)

###### 修改节点

```
[zk: localhost:2181(CONNECTED) 2] set /test update1
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_003.png)

###### 查看节点状态信息:

```
[zk: localhost:2181(CONNECTED) 4] stat /test
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_004.png)

###### 参数说明

```
cZxid  #创建znode的事务ID（Zxid的值）。
mZxid  #最后修改znode的事务ID。
pZxid  #最后添加或删除子节点的事务ID（子节点列表发生变化才会发生改变）。
ctime  #znode创建时间。
mtime  #znode最近修改时间。
dataVersion  #znode的当前数据版本
cversion  #znode的子节点结果集版本（一个节点的子节点增加、删除都会影响这个 版本）。
aclVersion  #表示对此znode的acl版本。
ephemeralOwner  #znode是临时znode时，表示znode所有者的 session ID。 如果 znode不是临时znode，则该字段设置为零。
dataLength   #znode数据字段的长度。
numChildren  #znode的子znode的数量。
```

###### 查看节点状态信息同时查看数据

```
[zk: localhost:2181(CONNECTED) 5] get -s /test
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_005.png)根据状态数据中的版本号有并发修改数据实现乐观锁的功能。

比如：客户端首先获取版本信息![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_005.png)/test 当前的数据版本是 1 ，这时客户端用 set 命令修改数据的时候可以把版本号带上。

```
[zk: localhost:2181(CONNECTED) 6] set -v 1 /test update2
```

如果在执行上面 set命令前，有人修改了数据，zookeeper 会递增版本号，这个时候，如果再用 以前的版本号去修改，将会导致修改失败，报如下错误。![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_006.png)

#### 创建子节点

zookeeper是以节点组织数据的，没有相对路径这么一说，所以，所有的节点一定是以 / 开头。

```
[zk: localhost:2181(CONNECTED) 9] create /test/sub0
```

###### 查看子节点信息

查看子节点信息,比如根节点下面的所有子节点， 加一个大写 R 可以查看递归子节点列表

```
ls -R /
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_007.png)

#### 创建临时节点

create 后跟一个 -e 创建临时节点 ， 临时节点不能创建子节点。

```
[zk: localhost:2181(CONNECTED) 11] create -e /ephemeral ephemeraldata
```

#### 创建序号节点

```
[zk: localhost:2181(CONNECTED) 12] create /seq_parent  #创建一个父节点
[zk: localhost:2181(CONNECTED) 13] create -s /seq_parent/    1  
[zk: localhost:2181(CONNECTED) 14] create -s /seq_parent/    2
[zk: localhost:2181(CONNECTED) 15] create -s /seq_parent/    3
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_008.png)

#### 创建临时顺序节点

```
[zk: localhost:2181(CONNECTED) 23] create /seq_ephemeral_parent
[zk: localhost:2181(CONNECTED) 24] create -s -e /seq_ephemeral_parent/
[zk: localhost:2181(CONNECTED) 25] create -s -e /seq_ephemeral_parent/
[zk: localhost:2181(CONNECTED) 26] create -s -e /seq_ephemeral_parent/
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_009.png)

#### 创建容器节点

```
[zk: localhost:2181(CONNECTED) 27] create -c /container
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_010.png)容器节点主要用来容纳子节点，如果没有给其创建子节点，容器节点表现和持久化节点一样，如果给容器节点创建了子节点，后续又把子节点清空，容器节点也会被zookeeper删除。

## Java客户端操作

导入zookeeper的依赖包和junit的测试包

```
<dependency>
    <groupId>junit</groupId>
    <artifactId>junit</artifactId>
    <version>4.12</version>
    <scope>provided</scope>
</dependency>
<dependency>
    <groupId>com.101tec</groupId>
    <artifactId>zkclient</artifactId>
    <version>0.10</version>
</dependency>
```

#### 连接zk server服务端

```
@Before
public void before() {
    //参数1  --> zk server 服务ip地址:端口号
    //参数2 -->  会话超时时间
    //参数3  --> 连接超时时间
    //参数4  --> 序列化方式
     zkClient = new ZkClient("ip:端口号", 60000 * 30, 60000, new SerializableSerializer());
 }

    private ZkClient zkClient;
   
@Test
    public void  test01(){
        System.out.println(zkClient);
    }

 @After
 public void after() {

     zkClient.close();
 }
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_011.png)打印出结果，成功连接！

#### 创建节点

```
 @Test
public void test() {
     //创建持久节点
     zkClient.create("/app2", "xue", CreateMode.PERSISTENT);
   //创建持久顺序节点
     zkClient.create("/app3","yue", CreateMode.PERSISTENT_SEQUENTIAL);
     //创建临时节点
     zkClient.create("/app4","qing", CreateMode.EPHEMERAL);
     //创建临时顺序节点
     zkClient.create("/app5","haha",CreateMode.EPHEMERAL_SEQUENTIAL);

 }
```

#### 查看某个节点信息

```
@Test
public void test2(){
    //查看某个节点数据，需要保证创建和获取的数据序列化方式相同，如果是在linux上创建的节点那么在Java上获取就会出现序列化不匹配的异常
    Object o = zkClient.readData("/app2");
    System.out.println(o);
    //查看节点状态
   Stat stat = new Stat();
      
         System.out.println(o);
    //查看节点创建时间
        System.out.println(stat.getCtime());
    //查看版本
        System.out.println(stat.getCversion());
    //查看id
        System.out.println(stat.getCzxid());

}
```

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_012.png)

#### 修改节点信息

```
zkClient.writeData("/app2","xueyueqing");
```

#### 查看当前节点所有子节点

```
@Test
public  void test4(){

    List<String> children = zkClient.getChildren("/");
    for(String c : children ){
        System.out.println(c);
    }

}
```

#### 监听

```
@Test
public  void test5() throws IOException {

  zkClient.subscribeDataChanges("/app1", new IZkDataListener() {
      //当前节点数据变化时触发
      @Override
      public void handleDataChange(String dataPath, Object o) throws Exception {
          System.out.println("当前节点路径"+dataPath);
          System.out.println("当前节点信息"+o);
      }
      //当前节点删除时触发
      @Override
      public void handleDataDeleted(String dataPath) throws Exception {
          System.out.println("当前节点路径"+dataPath);
      }
  });
     //阻塞当前监听
  System.in.read();
}
```

注意：在shell终端修改，Java是监听不了的，必须使用Java代码修改。

###### 通过Java代码进行修改

![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_013.png)![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_014.png)监听成功！并发现Java代码进行监听是永久的，不是一次性的

```
   @Test
   public  void test6() throws IOException {
//监听节点目录变化
       zkClient.subscribeChildChanges("/app1", new IZkChildListener() {
           @Override
           public void handleChildChange(String s, List<String> list) throws Exception {
               System.out.println("父节点名称:"+s);
               System.out.println("发生变化后孩子节点名称:");
           for(String child : list){
               System.out.println(child);
           }
           }
       });
       //阻塞当前监听
       System.in.read();
   }
```

在/app1目录下创建节点name![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_015.png)

监听成功！![](004-进阶分布式系统架构系列（四）：Zookeeper 常用管理命令/img_016.png)

> *来源：https://blog.csdn.net/qq_43599766/article/details**/125864910  https://blog.csdn.net/qq_52595134/article**/details/123467180*
