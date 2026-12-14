---
title: "玩转企业云计算平台系列（十八）：Openstack 部署常见问题及解决方案"
author: "民工哥技术之路"
date: 2024-01-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548332&idx=7&sn=fe1d3aac46e84873e04c8a47968ebd75&chksm=e91858b0de6fd1a63862d149642dac05d732e60ecd5ca4ac8c9859c8d450361605e8143b9f0d#rd
tags: [wechat]
---
前面介绍了OpenStack [**Keystone**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547643&idx=2&sn=9aa65650b5157b556d2ec71f7f4d415c&chksm=e9185fe7de6fd6f15589f5130893b9c41e89aa957724670a670fe5c67fa10836d09cb9f3bb6b&scene=21#wechat_redirect) 、[**Glance**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547682&idx=2&sn=62037003d749de0eae416d12bd966022&chksm=e9185e3ede6fd7285920ea5918de823eec0b04ac025f0b5fa4e920647e400b5dab2a032a2125&scene=21#wechat_redirect)、[**Nova**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547740&idx=2&sn=03e69aed20d191b25999933b67aa8dab&chksm=e9185e40de6fd756ad52a9d055414458c4ecf40092bf96517d50d9d8f57dd5912e77ca257b3c&scene=21#wechat_redirect) 、[**Neutron**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547993&idx=2&sn=14f3777b7601d58eed2c869c771ed72b&chksm=e9185945de6fd05371983b99a8f9135bd590512fa319e01371c079764166ab9a49c4aa102b9b&scene=21#wechat_redirect)、[**Horizon**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548092&idx=2&sn=5e0335bfa6f9c5e5e559a5a3f8108c79&chksm=e91859a0de6fd0b6e837d87ddd3f3a83df275bf31f9c2ec6ed2a9c24e819f4bb695e954748fe&scene=21#wechat_redirect) 、[**Cinder**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548135&idx=2&sn=2ba41a36727189b43a3828f09b8b5b32&chksm=e91859fbde6fd0eda1b0e30a816e4325aa941bf90be8b90e36ec3dfc3db44068d22dd7066514&scene=21#wechat_redirect) 、[**Swift**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548159&idx=2&sn=5c41a02ceaab2c9ca174bfc9eab07fca&chksm=e91859e3de6fd0f5bce36680357c7d83b6015914e3525badb3d71b0ca207055bbfe5d9dfd822&scene=21#wechat_redirect) 、[**基础组件使用**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548232&idx=2&sn=3fcf5b850efce6bb4aeba57e05f41c2f&chksm=e9185854de6fd142ba0e29e5836fe562d1fe19314634c55ac47bd12377d561b32f6fb0efe575&scene=21#wechat_redirect)、[**Heat**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548254&idx=2&sn=f130daa3358aede3c6e24155d3e33f55&chksm=e9185842de6fd154c73cbc7677c6247731690210e925e0b8ae7c2511796629b57af8d42cf021&scene=21#wechat_redirect)、[**Manila**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548255&idx=2&sn=519d68e6f82643ce0f217c1b2656d4e3&chksm=e9185843de6fd1550cf019b2ad190a1efcd6e91d3c2732f10629f5c3c21ebc2ad20906b6e90f&scene=21#wechat_redirect)、**Zun**、**Barbican** 、**Cloudkitty**、**Telemetry 系统架构**、**Sahara**等相关的知识点，今天我将详细的为大家介绍 Openstack 部署常见问题解决方案相关知识，希望大家能够从中收获多多！如有帮助，请点在看、转发分享朋友圈支持一波！！！

## 常见问题

#### 安装keystone后，执行命令：openstack domain create --description “An Example Domain” example

###### 出现错误

```
Failed to discover available identity versions when contacting http://controller:5000/v3. Attempting to parse version from URL.
Unable to establish connection to http://controller:5000/v3/auth/tokens: HTTPConnectionPool(host='controller', port=5000): Max retries exceeded with url: /v3/auth/tokens (Caused by NewConnectionError('<urllib3.connection.HTTPConnection object at 0x7fa20bba02b0>: Failed to establish a new connection: [Errno -3] Temporary failure in name resolution',))
```

###### 解决方式

关闭SELinux，然后使用命令setnforce 0（或者重启系统）

#### 配置网卡时，需要注意的事项

配置网络时，需要先使用dhcp，获取虚拟机网卡ip，然后再使用static的方式，配置网卡ip。如果直接使用dhcp的方式，可能会导致该ip无法使用，无法ping通。

安装OpenStack各个组件时，使用命令：`yum install xxxx -y`

###### 出现错误

```
Error downloading packages:
  python-dogpile-cache-0.6.2-1.el7.noarch: [Errno 256] No more mirrors to try.
  python-keyring-5.7.1-1.el7.noarch: [Errno 256] No more mirrors to try.
  python-dogpile-core-0.4.1-2.el7.noarch: [Errno 256] No more mirrors to try.
  python-cmd2-0.6.8-8.el7.noarch: [Errno 256] No more mirrors to try.
```

###### 解决方式

- （1）方式1：再次执行安装命令 yum install python-openstackclient -y
- （2）方式2：yum update =》yum install python-openstackclient -y

若还是出现错误：`Error downloading packages: lttng-ust-2.10.0-1.el7.x86_64: [Errno 256] No more mirrors to try`，使用`yum clean cache、yum makecache`，然后再次进行yum update。

#### horizon登录注意事项

- 地址：http://controller/dashboard

登录填写的资料：

- domain：default
- username：admin
- password：ADMIN_PASS

#### 禁用 SELinux

否则会出现错误：the request you have made requires authentication(HTTPConnection 401)

###### 解决方式

```
[root@controller /]# vim /etc/selinux/config
SELINUX=disabled 
SELINUXTYPE=targeted
```

然后setnforce 0（或者重启系统）。更多关于云计算服务 Openstack 系列的学习文章，请参阅：[企业云计算平台 Openstack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)，本系列持续更新中。

#### VMWare挂载磁盘的注意事项

查看挂载

```
[root@controller /]# fdisk -l 
```

若新增的磁盘未挂载上，处理方式：

```
#1、查看当前有的磁盘文件：
[root@controller /]# cd /sys/class/scsi_host/ 

#2、获取当前目录下的所有文件名
[root@controller /]# ls
host0 host1 host2

#3、逐个执行上面文件中出现的文件
[root@controller /]# echo "- - -" >  /sys/class/scsi_host/host0/scan
[root@controller /]# echo "- - -" >  /sys/class/scsi_host/host1/scan
[root@controller /]# echo "- - -" >  /sys/class/scsi_host/host2/scan
```

#### 重启虚拟机后，无法使用openstack命令

###### 原因

因为使用export设置环境变量，因此该环境变量只限定于当前执行命令的终端使用。系统关机、开启新的终端均无法使用这个环境变量。

###### 解决方式

需要运行源文件命令，添加环境变量。

```
[root@controller /]# . admin-openrc
```

```
#admin-openrc文件中的内容
[root@controller /]# vim admin-openrc
export OS_PROJECT_DOMAIN_NAME=Default
export OS_USER_DOMAIN_NAME=Default
export OS_PROJECT_NAME=admin
export OS_USERNAME=admin
export OS_PASSWORD=ADMIN_PASS
export OS_AUTH_URL=http://controller:5000/v3
export OS_IDENTITY_API_VERSION=3
export OS_IMAGE_API_VERSION=2
```

#### 执行openstack volume service list，cinder-volume运行失败

###### 原因

若存储节点在操作系统磁盘上使用LVM，则需要将关联的设备添加到过滤器中。

###### 解决方式

配置存储节点时，需要挂载相应的卷。

```
#修改配置文件：/etc/lvm/lvm.conf
[root@controller /]# vim /etc/lvm/lvm.conf
devices {
...
filter = [ "a/sda/", "a/sdb/", "r/.*/"]
}
```

#### Nova无法启动

###### 原因

防火墙阻止访问5672端口

###### 解决方式

```
#查看nova-comput日志：发现端口未启用
cat /var/log/nova/nova-compute.log

#关闭防火墙
systemctl stop firewalld
systemctl disable firewalld

#重启nova服务
systemctl start libvirtd.service openstack-nova-compute.service
```

更多关于云计算服务 Openstack 系列的学习文章，请参阅：[企业云计算平台 Openstack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)，本系列持续更新中。

> *参考来源：https://blog.csdn.net/qq_37279311/article**/details/119114048*

![](018-玩转企业云计算平台系列（十八）：Openstack 部署常见问题及解决方案/img_001.jpeg)

[面试这样说，HR喜欢听！成功率提高50%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548254&idx=1&sn=f8b7eaa94c344ff036e5ffdc1f31c298&chksm=e9185842de6fd15452a632f218b3e93f454dcd13e783c9168e1c4d4b1d50b0d80c03b6d4bcbc&scene=21#wechat_redirect)！
