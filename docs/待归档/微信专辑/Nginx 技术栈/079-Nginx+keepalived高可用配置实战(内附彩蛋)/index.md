---
title: "Nginx+keepalived高可用配置实战(内附彩蛋)"
author: "民工哥技术之路"
date: 2018-01-31
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247485067&idx=1&sn=d5585b021802dfa47fb9cd8e01ddfb1d&chksm=e91b6397de6cea81179917290cde1ff505291cee65f08d78f6a48fee90425db7e19b025fa683#rd
tags: [wechat]
---
**1、整体架构图如下**

**2、环境准备**

今天所配置的是keepalived+nginx 的负载均衡

下载keepalived软件

[root@LB01 tools]# wget http://www.keepalived.org/software/keepalived-1.1.17.tar.gz

注意安装前检查内核的link文件

root@LB02 tools]# ll /usr/src/

total 8

drwxr-xr-x. 2 root root 4096 Sep 23  2011 debug

drwxr-xr-x. 3 root root 4096 Oct 19 02:03 kernels

lrwxrwxrwx. 1 root root 43 Oct 19 02:05 linux -> /usr/src/kernels/2.6.32-642.6.1.el6.x86_64/

安装keepalived之前，安装几个依赖包

yum install openssl-devel -y

yum install popt* -y

然后进行编译安装keepalived,前面介绍了安装过程，这里就不演示了

./configure得出下面的结果

Keepalived configuration

Keepalived version    : 1.1.17

Compiler         : gcc

Compiler        : -g -O2

Extra Lib      : -lpopt -lssl -lcrypto

Use IPVS Framework   : Yes

IPVS sync daemon support : Yes

Use VRRP Framework    : Yes

Use LinkWatch      : No

Use Debug flags     : No

注意./configure之后的结果，没有错误就可以了

make && make install

之后规范配置、启动文件路径

/bin/cp /usr/local/etc/rc.d/init.d/keepalived /etc/init.d/

/bin/cp /usr/local/etc/sysconfig/keepalived /etc/sysconfig/

mkdir /etc/keepalived -p

/bin/cp /usr/local/etc/keepalived/keepalived.conf /etc/keepalived/

/bin/cp /usr/local/sbin/keepalived /usr/sbin/

/etc/init.d/keepalived start

注：nginx负载均衡相关配置请参考前面的文章

[**LNMP架构应用实战—Nginx反向代理负载均衡配置**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484430&idx=1&sn=a81bb9b328eedc96fb0c60c40b32c68f&chksm=e91b6112de6ce80466be1de37c8502cca822fcf0dadeee5a8d2a7e470465d85f971e011454b1&scene=21#wechat_redirect)

**3、实战配置keepalived**

[root@LB01 keepalived]# vi keepalived.conf

! Configuration File for keepalived

global_defs {

notification_email {

abc@qq.com

notification_email_from Alexandre.Cassen@firewall.loc

smtp_server 1.1.1.1

smtp_connect_timeout 30

router_id LVS_3

vrrp_instance VI_1 {

state MASTER

interface eth0

virtual_router_id 19

priority 150

advert_int 1

authentication {

auth_type PASS

auth_pass 1111

virtual_ipaddress {

192.168.1.254/24

[root@LB02 keepalived]# vi keepalived.conf

! Configuration File for keepalived

global_defs {

notification_email {

abc@qq.com

notification_email_from Alexandre.Cassen@firewall.loc

smtp_server 1.1.1.1

smtp_connect_timeout 30

router_id LVS_6

vrrp_instance VI_1 {

state BACKUP

interface eth0

virtual_router_id 19

priority 100

advert_int 1

authentication {

auth_type PASS

auth_pass 1111

virtual_ipaddress {

192.168.1.254/24

[root@LB01 keepalived]# /etc/init.d/keepalived start

Starting keepalived:    [  OK  ]

[root@LB02 keepalived]# /etc/init.d/keepalived start

Starting keepalived    [  OK  ]

[root@LB01 keepalived]# ip add|grep 192.168.1.254

inet 192.168.1.254/24 scope global secondary eth0

[root@LB02 keepalived]# ip add|grep 192.168.1.254

测试访问

表明可以正常切换

现在我们模拟keepalived主宕机，再测试

[root@LB01 conf]# /etc/init.d/keepalived stop

Stopping keepalived:   [  OK  ]

[root@LB02 ~]# ip add|grep 254

inet 192.168.1.254/24 scope global secondary eth0

**4、反向代理服务故障自动切换**

如果实际生产环境中当keeplived主的服务器nginx服务宕机，但是主又有VIP，这时就出现无法访问的现象，因此可以做如下的配置，使得这种情况可自已切换

vi check_nginx.sh

#!/bin/sh

white true

PNUM=`ps -ef|grep nginx|wc -l`

**#这里也可使用nmap 192.168.1.3 -p 80|grep open|wc -l来判断个数**

if [ $PNUM -lt 3 ];then

/etc/init.d/keepalived stop >/dec/null 2>&1

kill -9 keealived >/dec/null 2>&1

kill -9 keealived >/dec/null 2>&1

sleep 5

done

sh check_nginx.sh &

**启动个守护进程进行检查（或者加入定时任务定时执行检查），如果nginx服务出现故障，就立马停掉keepalived的服务，让它自动切换到备节点上去，这样就实现了自动切换的工作**

**粉丝福利来了**

**请看下文**

农历新年即将到来，物质生活是好了，但是我们的思想食粮也不能落后啊，这不，**民工哥这次联合——华章科技**

**华章科技成立于1995年，是机械工业出版社华章公司创立最早的子品牌，专注于为计算机、电子工程等IT领域的专业读者提供学习解决方案。**

**为各位粉丝们带来了新年的福利**

**跟老男孩学Linux****运维系列**

资深运维架构实战专家及教育培训界顶尖专家十多年的运维实战经验总结

**跟老男孩学Linux****运维：核心系统命令实战**

本书是一本较完整的、偏重实战的Linux命令图书，并非大而全而是小而精，很多命令讲解均取之于企业中解决问题的实战案例，并结合老男孩十几年的运维工作和教学工作进行了梳理。

**跟老男孩学Linux****运维：Shell****编程实战**

本书全面系统地讲解运维工作中Shell编程所需的知识点和Shell编程的各种企业级案例。实战性强，不仅讲解了Shell编程所涉及的各种核心技术点，还运用Shell编程针对整个企业网站集群架构中的多个网络服务进行了部署、优化、自动化运维及监控等环节的实践，并指导你细致掌握Shell编程的运维规范和方法。

**跟老男孩学Linux****运维：Web****集群实战**

本书系统讲解网站集群架构的框架模型以及各个节点的企业级搭建和优化。实战性强，不仅讲解了Web集群所涉及的各种技术，还针对整个集群中的每个网络服务节点给出解决方案，并指导你细致掌握Web集群的运维规范和方法。

**购书链接：https://item.jd.com/12274751.html**

**送书规则如下**

**1、长按下方小程序扫码参与抽奖送出一本（核心系统命令）**

**2、在文未写出您与运维工作相爱相杀的故事，精选留言点赞第一名送出一本（shell编程实战）**

**3、在精选留言中随机选出一名幸运读者送出一本（WEB集群实战）**

**4、获奖的小伙伴在一个工作日内在公众号后台发送****手机号+姓名+收货地址****，逾期则自动视为放弃**

**5、本次活动仅限公众号读者参加（留言越精彩越有机会被精选）**

**6、活动**截止时间2018年2月2日12:30****
