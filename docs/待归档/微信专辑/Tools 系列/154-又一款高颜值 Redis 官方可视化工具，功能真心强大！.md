---
title: "又一款高颜值 Redis 官方可视化工具，功能真心强大！"
author: "民工哥技术之路"
date: 2022-08-03
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532069&idx=1&sn=b4e2a022ceaacbe0dd5485a7d243a2b5&chksm=e9181b39de6f922fa70096087b6755ffaa253aac3cd942273ec43966f621b32722c24c417def#rd
tags: [wechat]
---
## RedisInsight 简介

RedisInsight 是一个`直观高效`的 Redis GUI 管理工具，它可以`对 Redis` 的`内存`、`连接数`、`命中率`以及`正常运行时间`进行监控，并且可以在界面上使用 CLI 和连接的 Redis 进行交互（RedisInsight 内置对 Redis 模块支持）。

官方传送门:https://docs.redis.com/latest/ri/

###### RedisInsight 提供的功能

- 唯一支持 Redis Cluster 的 GUI 工具；
- 可以基于 Browser 的界面来进行搜索键、查看和编辑数据；
- 支持基于 SSL/TLS 的连接，同时还可以在界面上进行内存分析；

## RedisInsight 安装与使用

###### 1.物理安装

1）下载 RedisInsight 软件包：

```
https://redis.com/redis-enterprise/redis-insight/#insight-form

[root@Redis ~]# ls
anaconda-ks.cfg  redisinsight-linux64-1.11.0
[root@Redis ~]# mkdir /usr/local/redisinsight
[root@Redis ~]# mv redisinsight-linux64-1.11.0 /usr/local/redisinsight/redisinsight-1.11.0
[root@Redis ~]# chmod +x /usr/local/redisinsight/redisinsight-1.11.0
```

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_002.png)

2）配置 RedisInsight 的环境变量

```
[root@Redis ~]# echo "export REDISINSIGHT_HOST=192.168.1.1" >> ~/.bash_profile
[root@Redis ~]# echo "export REDISINSIGHT_HOST_DIR=/usr/local/redisinsight/.redisinsight" >> ~/.bash_profile
[root@Redis ~]# source ~/.bash_profile
```

注解：

```
REDISINSIGHT_PORT： 配置 RedisInsight 的监听端口（default：8001）
REDISINSIGHT_HOST： 配置 RedisInsight 的 IP 地址（default：0.0.0.0）
LOG_DIR： 配置 RedisInsight 的日志存放路径（default：REDISINSIGHT_HOST_DIR）
REDISINSIGHT_HOST_DIR： 配置 RedisInsight 的数据存放路径（default：~/.redisinsight）
```

3）启动 RedisInsight 服务

```
[root@Redis ~]# nohup /usr/local/redisinsight/redisinsight-linux64-1.4.0 &  // 后台运行
[root@Redis ~]# ps aux | grep redis    //查看进程是否存在
```

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_003.png)

###### 2.Kubernetes 安装

1）创建 RedisInsight 的 yaml 文件：

```
[root@Redis ~]# vim redisinsight.yaml
apiVersion: v1
kind: Service
metadata:
  name: redisinsight-service
spec:
  type: NodePort
  ports:
  - port: 80
    targetPort: 8001
    nodePort: 31888
  selector:
    app: redisinsight
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redisinsight
  labels:
    app: redisinsight
spec:
  replicas: 1
  selector:
    matchLabels:
      app: redisinsight
  template:
    metadata:
      labels:
        app: redisinsight
    spec:
      containers:
      - name: redisinsight
        image: redislabs/redisinsight:1.7.0
        imagePullPolicy: IfNotPresent
        volumeMounts:
        - name: db
          mountPath: /db
        ports:
        - containerPort: 8001
          protocol: TCP
      volumes:
      - name: db
        emptyDir: {}
```

2）启动 RedisInsight

```
[root@Redis ~]# kubectl apply -f redisinsight.yaml
```

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_004.png)

## RedisInsight 基本使用

安装 Redis（已安装可直接跳过）

```
[root@Redis ~]# wget https://download.redis.io/releases/redis-6.2.6.tar.gz
[root@Redis ~]# tar zxf redis-6.2.6.tar.gz
[root@Redis ~]# cd redis-6.2.6
[root@Redis redis-6.2.6]# make PREFIX=/usr/local/redis install
[root@Redis redis-6.2.6]# sed -i '/^bind 127.0.0.1/s/127.0.0.1/192.168.1.1/g' redis.conf  # 修改监听 IP
[root@Redis redis-6.2.6]# sed -i '/protected-mode/s/yes/no/g' redis.conf      # 关闭保护模式
[root@Redis redis-6.2.6]# sed -i '/daemonize/s/no/yes/g' redis.conf        # 开启后台运行
[root@Redis redis-6.2.6]# sed -i '/requirepass/s/foobared/123123/g' redis.conf     # 配置密码
[root@Redis redis-6.2.6]# sed -i '/requirepass 123123/s/^#//g' redis.conf      # 将密码前的 # 删除
[root@Redis redis-6.2.6]# cp redis.conf /usr/local/redis/
[root@Redis redis-6.2.6]# /usr/local/redis/bin/redis-server /usr/local/redis/redis.conf   # 启动 Redis
```

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_005.png)

###### 1）通过配置的 IP 和端口，来访问 RedisInsight 的管理界面：

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_006.png)![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_007.png)![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_008.png)![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_009.png)

###### 2）在这里可以看到 Redis 的各种信息：

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_010.png)

###### 3）同时 RedisInsight 还可以在界面上进行操作：

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_011.png)

###### 4）还可以在界面上对 Redis 使用的`内存`进行分析：

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_012.png)

> *来源：blog.csdn.net/weixin_46902396/**article/details/120807629*

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_013.png)

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_014.png)

[劲爆！协程终于来了！线程即将是过去式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532068&idx=1&sn=80ce821cfbb7fda1305aa87f4992663c&chksm=e9181b38de6f922edb24427e7e81935a906fc0d34764c084ae8663e107b8998d48af3d017d58&scene=21#wechat_redirect)

[Oracle 暴跌，倒下了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532067&idx=1&sn=fcb88a52364cb3f5b10f562cf8b80d0f&chksm=e9181b3fde6f92296378da1aa7303f120471930331044186fa52553cca18e433a6171edfd17f&scene=21#wechat_redirect)

[简直无语，又一个知名项目收费了！已退出](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532045&idx=1&sn=def8aa48baee5fe9bd07762339ea92dd&chksm=e9181b11de6f9207ab8868b3f2a57e33483f4c3fee7d2135cb588a5e31228308bb6d776edf59&scene=21#wechat_redirect)

[字节遭遇离职潮...](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532044&idx=1&sn=10c9e49688fd177221f534cf4aa389d9&chksm=e9181b10de6f92064a1e38e7c665a9edd1c39b13a0175664a6ccfb1d53b831638a8e88de59ab&scene=21#wechat_redirect)

[监控界的最强王者，没有之一！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532043&idx=1&sn=58a73c573e62c7cbc071cb86f378e0d1&chksm=e9181b17de6f92014a9f8b41fee27b2dc1ed4b2fad11c57d4cc9c83d6ef6d95abb905574ff76&scene=21#wechat_redirect)

[换掉 UUID，更快、更安全！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531964&idx=1&sn=608711c87fc266d1641267e683c765c4&chksm=e91818a0de6f91b66434a502164885b8a2af15b15588cd74cbf2c8a7dd1fd4a512956917b7cf&scene=21#wechat_redirect)

[万字详解 Docker 镜像详细操作](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247532067&idx=2&sn=fa6144593e7c1b916fa1350e391db677&chksm=e9181b3fde6f92291bc05dd3da4a7712650f784d4665427f52a56ee9d6defd9acac1dd0bacb3&scene=21#wechat_redirect)

![](154-又一款高颜值 Redis 官方可视化工具，功能真心强大！/img_015.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
