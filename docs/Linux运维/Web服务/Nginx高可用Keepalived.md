---
tags:
  - nginx
  - keepalived
  - 高可用
---

# Nginx 高可用 Keepalived

单台 Nginx 挂了整站就挂，所以接入层要两台 + 一个漂移的 VIP。Keepalived 用 VRRP 心跳判断主机死活，主机挂了备机接管 VIP，客户端无感知。

> 本篇整理自课堂笔记，命令均可在 CentOS 7 / openEuler 24.03 上直接执行；实验拓扑沿用 `web01 10.0.0.7`、`web02 10.0.0.8`、`lb01/lb02`、`db01`、`nfs` 这一套地址。

| 主机 | 地址 | 角色 |
| --- | --- | --- |
| lb01 | 10.0.0.5 | MASTER |
| lb02 | 10.0.0.6 | BACKUP |
| VIP | 10.0.0.3 | 对外统一入口 |

本篇还包含两个生产必备：脑裂检测脚本、Nginx 挂了自动让出 VIP 的脚本。

## 高可用配置

![image-20260830185108797](../../images/nginx/)

### 高可用概述

1.什么是高可用

```bash
一般是指2台机器启动着完全相同的业务系统，当有一台机器down机了，另外一台服务器就能快速的接管，对于访问的用户是无感知的。
```

2.高可用通常使用什么软件？

```bash
硬件通常使用 F5软件通常使用 keepalived
云服务器的负载均衡自动备份，自动高可用。
```

3.keepalived是如何实现高可用的？

```bash
keepalived软件是基于VRRP协议实现的，VRRP虚拟路由冗余协议，主要用于解决单点故障问题
```

4.VRRP是如何诞生的，原理又是什么？

```bash
虚拟链路冗余协议。通常做法是给路由器增加一台备用点，但是问题是，如果我们的主网关master故障了，用户是需要手动指向backup的，如果用户过多修改起来会非常麻烦。
# master 向 backup 发送报文 证明主还活着
# backup 监听 master 发送过来的报文，如果在一定时间内没有接收到，就判断master挂了，backup会接管自己为主
# master 和 backup 都会设置同一个VIP虚拟ip地址。客户端的ARP缓存中，VIP对应的原来旧的MASTER的MAC。那么就无法发送数据
# Backup 接管 VIP 后，会发送免费 ARP（GARP）广播，告诉局域网内的设备：VIP 现在对应新的 MAC 地址。
# VIP + MASTER/BACKUP + VRRP心跳 + 故障检测 + VIP接管 + 免费ARP
```

![image-20260830190603597.png](../../images/nginx/image-20260830190603597.png)

5.路由器实现：vrrp出现故障自动转移

```bash
    如何才能做到出现故障自动转移，此时VRRP就出现了，我们的VRRP其实是通过软件或者硬件的形式在Master和Backup外面增加一个虚拟的MAC地址（VMAC）与虚拟IP地址（VIP），那么在这种情况下，PC请求VIP的时候，无论是Master处理还是Backup处理，PC仅会在ARP缓存表中记录VMAC与VIP的信息。
```

![image-20260912164132042](../../images/nginx/)

6.高可用keepalived核心概念

```bash
1、如何确定谁是主节点谁是备节点（选举投票，优先级）
2、如果Master故障，Backup自动接管，那么Maste恢复后会夺权吗（抢占试、非抢占式）
3、如果两台服务器都认为自己是Master会出现什么问题（脑裂）如果主配置开启了防火墙，那么会拦主发送的信息，那么备用的收不到信息，会以为挂掉，那么备用会配置上虚拟ip，主的虚拟ip也不会删除，这样导致脑裂。
```

![image-20260912165449600](../../images/nginx/)

### 高可用配置

1.配置环境

| 作用  | IP       | 角色   |
| ----- | -------- | ------ |
| node1 | 10.0.0.5 | Master |
| node2 | 10.0.0.6 | Backup |
| VIP   | 10.0.0.3 | 虚拟   |

准备环境：lb02

```bash
1.修改
ip地址: 10.0.0.6 172.16.1.6
主机名: lb02
打快照

2.安装nginx
scp 10.0.0.5:/etc/yum.repos.d/nginx.repo  /etc/yum.repos.d/
yum -y install nginx

3.lb01拷贝配置文件到lb02
scp 10.0.0.5:/etc/nginx/conf.d/lb.conf /etc/nginx/conf.d/
scp 10.0.0.5:/etc/nginx/proxy /etc/nginx/

4.启动nginx
systemctl start nginx
systemctl enable nginx


5.hosts解析
```

**lb01部署：**

1.部署keepalived

```Bash
yum -y install keepalived
```

2.配置

```bash
cat  /etc/keepalived/keepalived.conf
global_defs {
    router_id lb01
}

vrrp_instance VI_1 {
    state MASTER
    interface ens33
    virtual_router_id 50
    priority 150
    advert_int 1
    authentication {
        auth_type PASS
        auth_pass 1111
    }
    virtual_ipaddress {
        10.0.0.3
    }
}


global_defs { 			# 全局配置
    router_id lb01		# 身份表示 用主机名
}

vrrp_instance VI_1 {
    state MASTER			# 角色 master
    interface ens33			# vip 绑定哪个网卡 ens33
    virtual_router_id 50	# 小组 50号 id号
    priority 150			# 优先级 票数 150票
    advert_int 1			# 发送心跳检测的时间间隔 1秒
    authentication {		# 认证
        auth_type PASS		# 密码认证
        auth_pass 1111		# 111
    }
    virtual_ipaddress {     # vip
        10.0.0.3			# 10.0.3 地址
    }
}
```

3.启动

```bash
systemctl start keepalived
systemctl enable keepalived
```

**lb02部署：**

1.安装keepalived

```bash
yum -y install keepalived
```

2.配置

```bash
cat /etc/keepalived/keepalived.conf
global_defs {
    router_id lb02			# 修改身份
}

vrrp_instance VI_1 {
    state BACKUP			# 角色修改
    interface ens33
    virtual_router_id 50
    priority 100			# 优先级 票数
    advert_int 1
    authentication {
        auth_type PASS
        auth_pass 1111
    }
    virtual_ipaddress {
        10.0.0.3
    }
}
```

3.启动keepalived

```Bash
systemctl start keepalived
systemctl enable keepalived
```

4.验证keepalived

```Bash
# 停止主lb01的keepalived，看会不会转移VIP到lb02上
systemctl stop keepalived

# 已经转移到了lb02中
ip a | grep 10.0.0.3
    inet 10.0.0.3/32 scope global ens33
```

#### 抢占式(默认)

1.关闭lb01的keepalived

```bash
systemctl stop keepalived

# lb02接收不到lb01发送来的信息，会认为lb01挂掉了，那么VIP就会漂移到lb02中，正常会丢一个包
ip a | grep 10.0.0.3
    inet 10.0.0.3/32 scope global ens33
```

2.重新启动lb01的keepalived

```Bash
# 主Master启动keeplived的可以发现VIP已经抢占回来了
ip a | grep 10.0.0.3
    inet 10.0.0.3/32 scope global ens33
```

#### 非抢占式

作用：当主活了成为备份服务器，不会抢占VIP(两台服务器配置相同)

```bash
1.两个节点的state都必须配置为BACKUP
2.两个节点都必须加上配置 nopreempt(弄破本特)
3.其中一个节点的优先级必须要高于另外一个节点的优先级。
4.两台服务器都角色状态启用nopreempt后，必须修改角色状态统一为BACKUP，唯一的区分就是优先级。
```

1.lb01和lb02配置

```Bash
# lb01主服务器配置
cat /etc/keepalived/keepalived.conf
global_defs {
    router_id lb01
}

vrrp_instance VI_1 {
    state BACKUP                        # 修改角色都是BACKUP
    interface ens33
    virtual_router_id 50
    priority 150                        # 权重 需要一个为150 一个为 100，为了第一次启动的时候可以选出哪个是主。
    advert_int 1
    nopreempt                          # 加上这个单词表示 非抢占
    authentication {
        auth_type PASS
        auth_pass 1111
    }
    virtual_ipaddress {
        10.0.0.3
    }
}
systemctl restart keepalived


# lb02备用服务器配置
cat /etc/keepalived/keepalived.conf
global_defs {
    router_id lb02
}

vrrp_instance VI_1 {
    state BACKUP                        # 都需要修改成BACKUP
    interface ens33
    virtual_router_id 50
    priority 100                         # 100的票数 优先级
    advert_int 1
    nopreempt                           # 非抢占
    authentication {
        auth_type PASS
        auth_pass 1111
    }
    virtual_ipaddress {
        10.0.0.3
    }
}
systemctl restart keepalived
```

2.测试非抢占式

```Bash
# 将lb01的keepalived停掉
systemctl stop keepalived

# lb2接管VIP
ip addr | grep 10.0.0.3
    inet 10.0.0.3/32 scope global eth0

# 将lb01的keepalived启动，可以发现VIP还是在lb02中
ip a | grep 10.0.0.3
    inet 10.0.0.3/32 scope global ens33
```

抢占式和非抢占式什么时候配置

```bash
抢占式：两台服务器配置不同
非抢占式：两台服务器配置相同
```

### 高可用脑裂

```bash
由于某些原因（如网络抖动、交换机拥堵），两台Keepalived高可用服务器在指定时间内无法检测到对方的心跳，双方都认为对方已宕机，于是同时抢占了同一个VIP及服务资源，而此时两台服务器实际上都还活着。
1.服务器网线松动等网络故障
2.服务器硬件故障发生损坏现象而崩溃
3.主备都开启firewalld防火墙

解决方法: 杀死其中一个,然后查找原因。脑裂后不会分别向lb01和lb02分别发包，会固定一台主机进行请求
```

模拟脑裂：

```Bash
# 在lb02中开启防火墙
systemctl start firewalld

# lb01有VIP
ip a | grep 10.0.0.3
    inet 10.0.0.3/32 scope global ens33

# lb02有VIP
ip a | grep 10.0.0.3
    inet 10.0.0.3/32 scope global ens33

#案例1：把lb01开启防火墙，那么会劫持掉信息，lb02收不到信息，会认为lb01死掉，则lb02会配置VIP，lb01也会VIP
#案例2：如果在网络延迟或者网路慢的情况下，lb02没有收到lb01的信息，会自认为lb01挂掉，那么lb02也会配置上VIP，形成脑裂
```

解决脑裂问题：

1.lb02和lb01做免秘钥

```Bash
ssh-keygen
ssh-copy-id 10.0.0.5

# 测试是否可以远程执行命令
ssh 10.0.0.5 "ip a|grep 10.0.0.3|wc -l"
```

2.脚本

```Bash
# 写一个脚本检查脑裂,判断两台服务器都存在10.0.0.3,将备用服务器keepalived停掉
cat check_vip.sh
#!/bin/bash

#1.检查lb01 VIP是否存在
lb01=`ssh 10.0.0.5 "ip a|grep 10.0.0.3|wc -l" `

#2.检查lb02 VIP是否存在
lb02=`ip a|grep 10.0.0.3|wc -l`

#3.判断两台服务器都存在VIP 杀死备用服务器keepalived
if [ $lb01 = 1 -a $lb02 = 1  ];then
   systemctl stop keepalived
fi

# 给权限
chmod +x check_vip.sh

#加入定时任务
vim /etc/crontab
*/5 * * * * root sh /root/check_vip.sh
```

### Nginx宕机杀死keepalived

```bash
# Nginx默认监听在所有的IP地址上，VIP会飘到一台节点上，相当于那台nginx多了VIP这么一个网卡，所以可以访问到nginx所在机器
# 但是如果nginx宕机，会导致用户请求失败，但是keepalived没有挂掉不会进行切换，所以需要编写一个脚本检测Nginx的存活状态，如果不存活则kill掉keepalived
1.keepalived挂了VIP会漂移
2.IP地址不通VIP会漂移
3.nginx负载均衡挂掉不会漂移,影响业务
```

1.写监控Nginx脚本

```Bash
cat check_ngx.sh
#!/bin/bash
#获取nginx当前端口号并统计行
Ngx=`netstat -tnulp|grep 80|wc -l`

#判断Nginx是否存在
if [ $Ngx = 0 ];then
   # 如果过滤不到nginx 则重启nginx
   systemctl restart nginx
   sleep 3

   #继续统计nginx端口
   Ngx=`netstat -tnulp|grep 80|wc -l`
   [ $Ngx = 0 ] && systemctl stop keepalived
fi

#给脚本x执行权限
chmod +x check_ngx.sh
```

2.keepalived调用脚本

```Bash
cat /etc/keepalived/keepalived.conf
global_defs {
    router_id lb01
}

# 每5秒执行一次脚本，脚本执行内容不能超过5秒，否则会中断再次重新执行脚本
vrrp_script check_web {
    script "/root/check_ngx.sh"
    interval 5
}

vrrp_instance VI_1 {
    state MASTER
    interface ens33
    virtual_router_id 50
    priority 150
    advert_int 1
    authentication {
        auth_type PASS
        auth_pass 1111
    }
    virtual_ipaddress {
        10.0.0.3
    }
    track_script {
        check_web
    }
}

systemctl restart keepalived

# 注意: 在Master的keepalived中调用脚本，抢占式，仅需在master配置即可。（注意，如果配置为非抢占式，那么需要两台服务器都使用该脚本）
```
