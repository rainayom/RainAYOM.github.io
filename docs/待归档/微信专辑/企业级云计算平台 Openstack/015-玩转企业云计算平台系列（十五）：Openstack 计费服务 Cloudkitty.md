---
title: "玩转企业云计算平台系列（十五）：Openstack 计费服务 Cloudkitty"
author: "民工哥技术之路"
date: 2024-01-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548332&idx=4&sn=80f4a6a64332eeb26c41a26b1feb6b05&chksm=e91858b0de6fd1a63b280d0bf12a112d40e28d8aa0412e9216dad543a11c70e3596684131711#rd
tags: [wechat]
---
前面介绍了OpenStack [**Keystone**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547643&idx=2&sn=9aa65650b5157b556d2ec71f7f4d415c&chksm=e9185fe7de6fd6f15589f5130893b9c41e89aa957724670a670fe5c67fa10836d09cb9f3bb6b&scene=21#wechat_redirect) 、[**Glance**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547682&idx=2&sn=62037003d749de0eae416d12bd966022&chksm=e9185e3ede6fd7285920ea5918de823eec0b04ac025f0b5fa4e920647e400b5dab2a032a2125&scene=21#wechat_redirect)、[**Nova**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547740&idx=2&sn=03e69aed20d191b25999933b67aa8dab&chksm=e9185e40de6fd756ad52a9d055414458c4ecf40092bf96517d50d9d8f57dd5912e77ca257b3c&scene=21#wechat_redirect) 、[**Neutron**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247547993&idx=2&sn=14f3777b7601d58eed2c869c771ed72b&chksm=e9185945de6fd05371983b99a8f9135bd590512fa319e01371c079764166ab9a49c4aa102b9b&scene=21#wechat_redirect)、[**Horizon**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548092&idx=2&sn=5e0335bfa6f9c5e5e559a5a3f8108c79&chksm=e91859a0de6fd0b6e837d87ddd3f3a83df275bf31f9c2ec6ed2a9c24e819f4bb695e954748fe&scene=21#wechat_redirect) 、[**Cinder**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548135&idx=2&sn=2ba41a36727189b43a3828f09b8b5b32&chksm=e91859fbde6fd0eda1b0e30a816e4325aa941bf90be8b90e36ec3dfc3db44068d22dd7066514&scene=21#wechat_redirect) 、[**Swift**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548159&idx=2&sn=5c41a02ceaab2c9ca174bfc9eab07fca&chksm=e91859e3de6fd0f5bce36680357c7d83b6015914e3525badb3d71b0ca207055bbfe5d9dfd822&scene=21#wechat_redirect) 、[**基础组件使用**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548232&idx=2&sn=3fcf5b850efce6bb4aeba57e05f41c2f&chksm=e9185854de6fd142ba0e29e5836fe562d1fe19314634c55ac47bd12377d561b32f6fb0efe575&scene=21#wechat_redirect)、[**Heat**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548254&idx=2&sn=f130daa3358aede3c6e24155d3e33f55&chksm=e9185842de6fd154c73cbc7677c6247731690210e925e0b8ae7c2511796629b57af8d42cf021&scene=21#wechat_redirect)、[**Manila**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548255&idx=2&sn=519d68e6f82643ce0f217c1b2656d4e3&chksm=e9185843de6fd1550cf019b2ad190a1efcd6e91d3c2732f10629f5c3c21ebc2ad20906b6e90f&scene=21#wechat_redirect)、**Zun**、**Barbican** 等相关的知识点，今天我将详细的为大家介绍 Openstack 计费服务 Cloudkitty 相关知识，希望大家能够从中收获多多！如有帮助，请点在看、转发分享朋友圈支持一波！！！

## Cloudkitty 服务介绍

OpenStack 计费服务（CloudKitty）是一个用于云计算资源计费和成本管理的工具。

假设你去一家自助餐厅吃饭，餐厅提供了各种不同的食物和饮料选择。你可以根据自己的需求选择不同的食物和饮料，然后在结账时按照你所选择的食物和饮料的种类和数量付费。

OpenStack 就是这家自助餐厅，它提供了各种云计算资源，比如虚拟机、存储和网络等。你可以根据自己的需求选择使用这些资源。

而计费服务（CloudKitty）就像是这家自助餐厅的收银台。它会记录你使用的资源种类和数量，并根据预定的计费规则计算出相应的费用。这些计费规则可以根据不同的资源类型和使用方式进行定制，以确保计费的准确性。当你使用完资源后，计费服务会生成一份详细的费用报告，告诉你每个资源的使用情况和相应的费用。这样，你就可以清楚地知道自己使用了哪些资源以及需要支付多少费用。

## CloudKitty 架构

CloudKitty 可以分为四大部分：

- Data retrieval (API) 数据检索
- Data collection (cloudkitty-processor) 数据收集
- Data rating 数据评级
- Data storage 数据存储

这些部分由两个进程处理：数据检索部分由进程cloudkitty-api处理，其他部分由 cloudkitty-processor 处理。![](015-玩转企业云计算平台系列（十五）：Openstack 计费服务 Cloudkitty/img_001.png)更多关于云计算服务 Openstack 系列的学习文章，请参阅：[企业云计算平台 Openstack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)，本系列持续更新中。

## 安装准备

在安装计费服务之前，你必须创建数据库、服务凭证和 API 端点

#### 创建数据库

①连接数据库

```
[root@controller ~]# mysql -uroot -p000000
```

②创建cloudkitty数据库

```
MariaDB [(none)]> CREATE DATABASE cloudkitty;
```

③授权

```
MariaDB [(none)]> GRANT ALL PRIVILEGES ON cloudkitty.* TO 'cloudkitty'@'localhost' IDENTIFIED BY '000000';
MariaDB [(none)]> GRANT ALL PRIVILEGES ON cloudkitty.* TO 'cloudkitty'@'%' IDENTIFIED BY '000000';
```

#### 加载admin user 环境变量

```
[root@controller ~]# source admin-openrc.sh 
```

#### 创建服务凭证

①创建`cloudkitty`用户

```
[root@controller ~]# openstack user create  --domain default  --password 000000 cloudkitty
+---------------------+----------------------------------+
| Field               | Value                            |
+---------------------+----------------------------------+
| domain_id           | default                          |
| enabled             | True                             |
| id                  | cc3f9652fe0a4d1c9dccbf5e8895fe4d |
| name                | cloudkitty                       |
| options             | {}                               |
| password_expires_at | None                             |
+---------------------+----------------------------------+
```

②admin为用户添加角色cloudkitty

```
[root@controller ~]# openstack role add --project service --user cloudkitty admin
```

③创建cloudkitty服务实体

```
[root@controller ~]# openstack service create rating --name cloudkitty --description "OpenStack Rating Service"
+-------------+----------------------------------+
| Field       | Value                            |
+-------------+----------------------------------+
| description | OpenStack Rating Service         |
| enabled     | True                             |
| id          | 9ca3f04eed7a4adea7078dac141c2007 |
| name        | cloudkitty                       |
| type        | rating                           |
+-------------+----------------------------------+
```

#### 创建计费服务的API端点

```
[root@controller ~]# openstack endpoint create rating --region RegionOne public http://localhost:8889
+--------------+----------------------------------+
| Field        | Value                            |
+--------------+----------------------------------+
| enabled      | True                             |
| id           | a7ff561d0cb243d78c0e88da764263b9 |
| interface    | public                           |
| region       | RegionOne                        |
| region_id    | RegionOne                        |
| service_id   | 9ca3f04eed7a4adea7078dac141c2007 |
| service_name | cloudkitty                       |
| service_type | rating                           |
| url          | http://localhost:8889            |
+--------------+----------------------------------+

[root@controller ~]# openstack endpoint create rating --region RegionOne admin http://localhost:8889
+--------------+----------------------------------+
| Field        | Value                            |
+--------------+----------------------------------+
| enabled      | True                             |
| id           | 51adf8bf193142be8f91f5b62fb3c03c |
| interface    | admin                            |
| region       | RegionOne                        |
| region_id    | RegionOne                        |
| service_id   | 9ca3f04eed7a4adea7078dac141c2007 |
| service_name | cloudkitty                       |
| service_type | rating                           |
| url          | http://localhost:8889            |
+--------------+----------------------------------+

[root@controller ~]# openstack endpoint create rating --region RegionOne internal http://localhost:8889
+--------------+----------------------------------+
| Field        | Value                            |
+--------------+----------------------------------+
| enabled      | True                             |
| id           | 96611c2b428442578151859473d12e06 |
| interface    | internal                         |
| region       | RegionOne                        |
| region_id    | RegionOne                        |
| service_id   | 9ca3f04eed7a4adea7078dac141c2007 |
| service_name | cloudkitty                       |
| service_type | rating                           |
| url          | http://localhost:8889            |
+--------------+----------------------------------+
```

## 安装和配置Cloudkitty组件

#### 安装软件

```
[root@controller ~]# yum install openstack-cloudkitty-api openstack-cloudkitty-processor openstack-cloudkitty-ui  -y
```

#### 配置文件

编辑`/etc/cloudkitty/cloudkitty.conf`

①在`[DEFAULT]`部分

```
[DEFAULT]
verbose = true
debug = false
log_dir = /var/log/cloudkitty
transport_url = rabbit://openstack:000000@controller
auth_strategy = keystone
```

②在`[keystone_authtoken] [ks_auth]`部分

```
[keystone_authtoken]
auth_section = ks_auth

[ks_auth]
www_authenticate_uri = http://controller:5000
auth_type = password
auth_protocol = http
auth_url = http://controller:5000/v3
identity_uri = http://controller:5000/
username = cloudkitty
password = 000000
project_name = service
user_domain_name = default
project_domain_name = default
region_name = RegionOne
```

③在`[database]`部分

```
[database]
connection = mysql+pymysql://cloudkitty:000000@controller/cloudkitty
```

④在`[storage]`部分

```
[storage]
version = 2
backend = influxdb
```

⑤在`[storage_influxdb]`部分

```
[storage_influxdb]
username = cloudkitty
password = 000000
database = cloudkitty
host = controller
```

⑥在`[fetcher]`部分

```
[fetcher]
backend = gnocchi
```

⑦在`[fetcher_gnocchi]`部分

```
[fetcher_gnocchi]
auth_section = ks_auth
region_name = RegionOne
```

⑧在`[collect]`部分

```
[collect]
collector = gnocchi
```

⑨在`[collector_gnocchi]`部分

```
[collector_gnocchi]
auth_section = ks_auth
region_name = RegionOne
```

#### influxdb安装配置

```
#下载软件
[root@controller ~]# yum install -y wget
[root@controller ~]# wget https://dl.influxdata.com/influxdb/releases/influxdb-1.8.0.x86_64.rpm
[root@controller ~]# yum localinstall influxdb-1.8.0.x86_64.rpm -y

#重启influxdb服务
root@controller ~]# systemctl restart influxdb.service && systemctl enable influxdb.service

#创建influxdb数据库和user
[root@controller ~]# influx -execute "create database cloudkitty"
[root@controller ~]# influx -execute "create user cloudkitty with password '000000' with all privileges"
```

#### 运行数据库同步脚本和初始数据库

```
[root@controller ~]# cloudkitty-dbsync upgrade
[root@controller ~]# cloudkitty-storage-init
```

#### 修改服务文件

```
[root@controller ~]# vim /usr/lib/systemd/system/cloudkitty-api.service
[Service]
....
ExecStart=/usr/bin/cloudkitty-api --port 8889 -- --logfile /var/log/cloudkitty/api.log --config-file /etc/cloudkitty/cloudkitty.conf
```

#### 软链接

```
[root@controller ~]# ln -sf /usr/lib/python2.7/site-packages/cloudkittydashboard/enabled/_[0-9]*.py /usr/share/openstack-dashboard/openstack_dashboard/enabled/

# 将 CloudKitty 仪表盘的配置文件链接到 OpenStack Dashboard 中
# 使得可以在 OpenStack Dashboard 中访问和使用 CloudKitty 仪表盘的功能
```

#### 重启HTTPD

```
[root@controller ~]# systemctl restart httpd
```

#### 完成安装

```
[root@controller ~]# systemctl enable cloudkitty-api cloudkitty-processor && systemctl restart cloudkitty-api cloudkitty-processor
```

更多关于云计算服务 Openstack 系列的学习文章，请参阅：[企业云计算平台 Openstack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)，本系列持续更新中。

## 验证

#### 列出可用模块

```
[root@controller ~]# cloudkitty module list
+-----------+---------+----------+
| Module    | Enabled | Priority |
+-----------+---------+----------+
| noop      | True    |        1 |
| hashmap   | True    |        1 |
| pyscripts | False   |        1 |
+-----------+---------+----------+
```

#### 启用 hashmap 评分模块

```
[root@controller ~]# cloudkitty module enable hashmap
+---------+---------+----------+
| Module  | Enabled | Priority |
+---------+---------+----------+
| hashmap | True    |        1 |
+---------+---------+----------+
```

#### 禁用 pyscripts 评级模块

```
[root@controller ~]# cloudkitty module disable pyscripts
+-----------+---------+----------+
| Module    | Enabled | Priority |
+-----------+---------+----------+
| pyscripts | False   |        1 |
+-----------+---------+----------+
```

#### 设置优先级

###### 将 hashmap 评分模块优先级设置为 100

```
[root@controller ~]# cloudkitty module set priority hashmap 100
+---------+---------+----------+
| Module  | Enabled | Priority |
+---------+---------+----------+
| hashmap | True    |      100 |
+---------+---------+----------+
```

## 案例

- 创建 volume_thresholds 组，创建服务匹配规则 volume.size，并设置每 GB 的价格为 0.01。
- 在组 volume_thresholds 中创建阈值，设置若超过 50GB 的阈值，应用 2%的折扣（0.98）。

#### 创建hashmap service

```
[root@controller ~]# openstack rating  hashmap service create volume.size 
+-------------+--------------------------------------+
| Name        | Service ID                           |
+-------------+--------------------------------------+
| volume.size | 0f91430f-e017-46ca-985f-b741fe73fd62 |
+-------------+--------------------------------------+
```

#### 创建hashmap service group

```
[root@controller ~]# openstack rating hashmap group create  volume_thresholds
+-------------------+--------------------------------------+
| Name              | Group ID                             |
+-------------------+--------------------------------------+
| volume_thresholds | 28c2699d-f8a9-4771-beeb-0c6c8f7d3352 |
+-------------------+--------------------------------------+
```

#### 创建volume单价

```
[root@controller ~]# openstack rating hashmap mapping create -s 0f91430f-e017-46ca-985f-b741fe73fd62 -g 28c2699d-f8a9-4771-beeb-0c6c8f7d3352 -t flat 0.01
+--------------------------------------+-------+------------+------+----------+--------------------------------------+--------------------------------------+------------+
| Mapping ID                           | Value | Cost       | Type | Field ID | Service ID                           | Group ID                             | Project ID |
+--------------------------------------+-------+------------+------+----------+--------------------------------------+--------------------------------------+------------+
| 8976be2d-3a55-4c89-87a9-b63614d6a4e4 | None  | 0.01000000 | flat | None     | 0f91430f-e017-46ca-985f-b741fe73fd62 | 28c2699d-f8a9-4771-beeb-0c6c8f7d3352 | None       |
+--------------------------------------+-------+------------+------+----------+--------------------------------------+--------------------------------------+------------+
```

#### 创建service rule

```
[root@controller ~]# openstack rating hashmap threshold create -s 0f91430f-e017-46ca-985f-b741fe73fd62 -g 28c2699d-f8a9-4771-beeb-0c6c8f7d3352 -t rate 50 0.98
+--------------------------------------+-------------+------------+------+----------+--------------------------------------+--------------------------------------+------------+
| Threshold ID                         | Level       | Cost       | Type | Field ID | Service ID                           | Group ID                             | Project ID |
+--------------------------------------+-------------+------------+------+----------+--------------------------------------+--------------------------------------+------------+
| b054d060-4db1-4983-b0e3-7fa7bc6cb90b | 50.00000000 | 0.98000000 | rate | None     | 0f91430f-e017-46ca-985f-b741fe73fd62 | 28c2699d-f8a9-4771-beeb-0c6c8f7d3352 | None       |
+--------------------------------------+-------------+------------+------+----------+--------------------------------------+--------------------------------------+------------+
```

更多关于云计算服务 Openstack 系列的学习文章，请参阅：[企业云计算平台 Openstack](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3110612136701231107#wechat_redirect)，本系列持续更新中。

> *链接：https://blog.csdn.net/qq_52089863/article**/details/131507272*

![](015-玩转企业云计算平台系列（十五）：Openstack 计费服务 Cloudkitty/img_002.jpeg)

[面试这样说，HR喜欢听！成功率提高50%](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247548254&idx=1&sn=f8b7eaa94c344ff036e5ffdc1f31c298&chksm=e9185842de6fd15452a632f218b3e93f454dcd13e783c9168e1c4d4b1d50b0d80c03b6d4bcbc&scene=21#wechat_redirect)！
