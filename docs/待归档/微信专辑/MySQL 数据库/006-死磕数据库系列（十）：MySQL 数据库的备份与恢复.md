---
title: "死磕数据库系列（十）：MySQL 数据库的备份与恢复"
author: "民工哥技术之路"
date: 2023-02-20
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535878&idx=2&sn=52ccacabf4ac56ebde4d92b5420df12f&chksm=e918281ade6fa10ca0e69e3d613558fabe1f6b175447aa9ec8b9b3ce93b17b7147f32b6c25c5#rd
tags: [wechat]
---
## 为什么需要数据库备份？

很多人，一看这标题，肯定张口就会答，这不是废话么。不备份故障了怎么办？跑路吗？数据被沙雕开发（不许喷）误删了怎么办？背锅吗？

当然，大家都知道备份的重要性与必要性。

###### 1、保证数据安全与完整

企业的数据安全应该来说是企业的命脉，一旦丢失或造成损坏，轻则损失客户与金钱，重则倒闭（已经有前例在）。

备份的目的：为了保证数据在被人为失误、操作不当、蓄意等情况下删除或损坏后，能及时、有效的进行恢复并不会很大程度上影响到业务运行。

###### 2、为业务提供不间断服务

实际生产环境对数据库的要求，首先就是具备7×24×365不间断服务的能力，这也是一定要备份数据库的其中原因之一。

## 要备份什么?

一般情况下, 我们需要备份的数据分为以下几种

- 数据
- 二进制日志, InnoDB事务日志
- 代码(存储过程、存储函数、触发器、事件调度器)
- 服务器配置文件

## 备份的类型

按照备份时数据库的运行状态，可以分为三种。

#### 冷备：停库、停服务来备份

即当数据库进行备份时, 数据库不能进行读写操作, 即数据库要下线

#### 温备：不停库、不停服务来备份，会(锁表)阻止用户的写入

即当数据库进行备份时, 数据库的读操作可以执行, 但是不能执行写操作

#### 热备（建议）：不停库、不停服务来备份，也不会(锁表)阻止用户的写入

即当数据库进行备份时, 数据库的读写操作均不是受影响

###### MySQL 中进行不同类型的备份还要考虑存储引擎是否支持

```
MyISAM
热备 ×
温备 √
冷备 √

InnoDB
热备 √
温备 √
冷备 √
```

#### 数据库的备份方式

常用的备份方式包括以下：

- 逻辑备份
- 物理备份

###### 逻辑备份

逻辑备份其实就是利用MySQL数据库自带的mysqldump命令，或者使用第三方的工具，然后把数据库里的数据以SQL语句的方式导出成文件的形式。在需要恢复数据时，通过使用相关的命令（如：source ）将备份文件里的SQL语句提取出来重新在数据库中执行一遍，从而达到恢复数据的目的。

实例如下：

```
mysqldump -A -B --single-transaction >/server/backup/mysql_$(date +%F).sql
```

一般备份时都会进行压缩处理，以节省磁盘空间，如下

```
mysqldump -A -B --single-transaction ｜gzip>/server/backup/mysql_$(date +%F).sql.gz
```

恢复操作

```
cd /server/backup/
```

上面的操作，都是针对整个数据库的备份与恢复。但是，在实际生产环境中，这种的备份与恢复方式是有缺点时。因此，一般我们会针对某个库、某个表，也就是我们所说的单库、单表进行备份，在需要恢复数据时，我们可以选择性的进行恢复，可以提高恢复效率，减少宕机时间。

###### 单库备份

```
[root@centos7 ~]# mysqldump -uroot -p test >/download/testbak_$(date +%F).sql
Enter password: 
[root@centos7 ~]# ll /download/
total 2
-rw-r--r--.  1 root root 1888 Dec 12 20:34 testbak_2022-12-12.sql
```

下面我们看看这个备份文件到底是什么内容

```
[root@centos7 ~]# egrep -v "^--|\*|^$" /download/testbak_2022-12-12.sql
DROP TABLE IF EXISTS `test`;
CREATE TABLE `test` (
  `id` int(4) NOT NULL,
  `name` char(20) NOT NULL
) ENGINE=MyISAM DEFAULT CHARSET=latin1;
LOCK TABLES `test` WRITE;
INSERT INTO `test` VALUES (1,'1'),(11,'text'),(21,'abc'),(9,'bcd'),(111,'1'),(441,'text'),(41,'abc'),(999,'bcd');
UNLOCK TABLES;
```

由上的文件内容，可以看出，这个备份实际的过程就是将创建数据库、建表、插入数据的sql语句备份出来，也可以说是将sql语句导出。

```
[root@centos7 ~]# mysqldump -uroot -p -B test >/download/testbak_$(date +%F)_b.sql
Enter password: 
[root@centos7 ~]# egrep -v "^--|^$" /download/testbak_2022-12-12_b.sql   
/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
CREATE DATABASE /*!32312 IF NOT EXISTS*/ `test` /*!40100 DEFAULT CHARACTER SET latin1 */;
USE `test`;
DROP TABLE IF EXISTS `test`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `test` (
  `id` int(4) NOT NULL,
  `name` char(20) NOT NULL
) ENGINE=MyISAM DEFAULT CHARSET=latin1;
/*!40101 SET character_set_client = @saved_cs_client */;
LOCK TABLES `test` WRITE;
/*!40000 ALTER TABLE `test` DISABLE KEYS */;
INSERT INTO `test` VALUES (1,'1'),(11,'text'),(21,'abc'),(9,'bcd'),(111,'1'),(441,'text'),(41,'abc'),(999,'bcd');
/*!40000 ALTER TABLE `test` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;
/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
```

`-B`参数的作用一目了然，就是当我们的数据库丢失时，可以直接用此备份文件进行恢复，无需再重新建库、建表，然后再进行数据恢复的操作。

###### 单表备份

分库备份是为了恢复数据库时方便操作，但是同样面临问题，如果是某个库中的某一个表有损坏，但又不有全库进行恢复，所以实际生产中常用的是分库、分表进行备份，这样数据也备份了，恢复时也好操作

```
[root@centos7 ~]# mysqldump -uroot -p -B test test >/download/test_testbak_$(date +%F).sql      
Enter password: 
[root@centos7 ~]# egrep -v "#|^$|\*" /download/test_testbak_2016-12-12.sql
-- MySQL dump 10.13  Distrib 5.5.52, for linux2.6 (x86_64)
--
-- Host: localhost    Database: test
-- ------------------------------------------------------
-- Server version       5.5.53-log
--
-- Current Database: `test`
--
USE `test`;
--
-- Table structure for table `test`
--
DROP TABLE IF EXISTS `test`;
CREATE TABLE `test` (
  `id` int(4) NOT NULL,
  `name` char(20) NOT NULL
) ENGINE=MyISAM DEFAULT CHARSET=latin1;
--
-- Dumping data for table `test`
--
LOCK TABLES `test` WRITE;
INSERT INTO `test` VALUES (1,'1'),(11,'text'),(21,'abc'),(9,'bcd'),(111,'1'),(441,'text'),(41,'abc'),(999,'bcd');
UNLOCK TABLES;
--
-- Current Database: `test`
--
USE `test`;
--
-- Table structure for table `test`
--
DROP TABLE IF EXISTS `test`;
CREATE TABLE `test` (
  `id` int(4) NOT NULL,
  `name` char(20) NOT NULL
) ENGINE=MyISAM DEFAULT CHARSET=latin1;
--
-- Dumping data for table `test`
--
LOCK TABLES `test` WRITE;
INSERT INTO `test` VALUES (1,'1'),(11,'text'),(21,'abc'),(9,'bcd'),(111,'1'),(441,'text'),(41,'abc'),(999,'bcd');
UNLOCK TABLES;
-- Dump completed on 20226-12-12 21:13:16
```

因此分表备份同分库备份一样，只需要进行多次单表备份的操作，但是有的小伙伴肯定会提出问题了，如果一个库里几千张表，几万张表，这种备份要备到猴年马月吧？？？？，数据量比较大的备份可以使用专业的备份工具，数据量不大或者表不是很多的情况，可以将备份操作写成脚本 纳入定时任务，定时执行（[MySQL 数据库定时备份的几种方式（非常全面）](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247521201&idx=2&sn=e268c0f9dfdf3243770214d2c792fe97&chksm=e918f6adde6f7fbb79598ade4265dcc38666632f1b98cbf322d6bac8f6680fc91682bfbd91ca&token=894169056&lang=zh_CN&scene=21#wechat_redirect)），只需要检查备份是否成功即可。

###### 逻辑备份的优点与使用场景

- 优点：简单，易操作，自带工具方便、可靠。
- 使用场景：数据库数据量不大的情况可以使用，数据量比较大（超过20G左右）时备份速度比较慢，一定程度上还会影响数据库本身的性能。

###### 物理备份

物理备份就是利用命令（如cp、tar、scp等）直接将数据库的存储数据文件复制一份或多份，分别存放在其它目录，以达到备份的效果。

这种备份方式，由于在备份时数据库还会存在数据写入的情况，一定程度上会造成数据丢失的可能性。在进行数据恢复时，需要注意新安装的数据的目录路径、版本、配置等与原数据要保持高度一致，否则同样也会有问题。

所以，这种物理备份方式，常常需要在停机状态下进行，一般对实际生产中的数据库不太可取。因此，此方式比较适用于数据库物理迁移，这种场景下这种方式比较高效率。

###### 物理备份的优点及使用场景

- 优点：速度快，效率高。
- 场景：可用于停机维护及数据库物理迁移场景中。

实际生产环境中，具体使用哪种方式，就需要看需求与应用场景所定。

## 全量与增量备份概述

在介绍完备份方式之后，再来介绍一下，增量与全量备份这两个概念。

#### 什么是全量备份？

全量备份：就是将数据库中的所有数据，或者是某一个特定的库里的所有数据，一次全部备份下来。![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_002.png)备份数据库中所有数据

```
mysqldump -A -B --single-transaction ｜gzip>/server/backup/All_data_$(date +%F).sql.gz
```

备份某个库的数据

```
mysqldump -A -B --single-transaction testDB1｜gzip>/server/backup/testDB1_$(date +%F).sql.gz
```

#### 什么是增量备份？

增量备份：指的是上一次全量备份之后到下一次全量备份这前这段时间内数据库所更新或者是增加的数据，将其备份下来。![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_003.png)注：全量备份是一个文件，而增量备份则是MySQL的binlog日志文件。所以常说的增量备份就是备份binlog日志文件。

#### 两者的区别在哪？

全量备份：需要的备份时间长一点，恢复时间会短一点，因为文件数少，维护方便。但是，全量备份的文件大，占用一定的磁盘空间，全理备份时会一定程序上影响数据库的性能（这也就是为什么在0:00点备份的原因），也因文件大的原因，不便于服务器本地保存过多文件，重要业务的全量备份文件可能需要手工下载或迁移到服务器之外的存储空间中。

增量备份：备份简单，恢复时复杂一点，因为文件数量多，需将所有binlog文件解析成SQL语句，如下：

```
mysqlbinlog testDB1-bin.000001 testDB1-bin.000002 >./bin.sql
```

然后，再通过恢复的方式进行恢复

```
mysql -uroot -pMyadmin -h mysqldb.mingongge.com> source /server/backup/bin.sql
```

或者如下操作

```
cd /server/backupmysql testDB1 <./bin.sql
```

## 几种备份操作方式对比

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_004.png)[生产Mysql数据库数据恢复实战过程](https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247484779&idx=1&sn=416ce708cea2e12dfa726d0017e48cda&chksm=e91b6077de6ce9617dbc855d9536e0dad9cc4af2a9f9d663b7b08bfccdbbed626926c90e5d35&token=894169056&lang=zh_CN&scene=21#wechat_redirect) 这篇文章是很早之前写的，大家可以参考一下。

## Xtrabackup 实现数据的备份与恢复实践

#### Xtrabackup介绍

Xtrabackup是由percona开源的免费数据库热备份软件，它能对InnoDB数据库和XtraDB存储引擎的数据库非阻塞地备份（对于MyISAM的备份同样需要加表锁）；mysqldump备份方式是采用的逻辑备份，其最大的缺陷是备份和恢复速度较慢，如果数据库大于50G，mysqldump备份就不太适合。

Xtrabackup安装完成后有4个可执行文件，其中2个比较重要的备份工具是innobackupex、xtrabackup

```
xtrabackup #是专门用来备份InnoDB表的，和mysql server没有交互；
innobackupex #是一个封装xtrabackup的Perl脚本，支持同时备份innodb和myisam，但在对myisam备份时需要加一个全局的读锁。
xbcrypt #加密解密备份工具
xbstream #流传打包传输工具，类似tar
```

#### Xtrabackup优点

- 备份速度快，物理备份可靠
- 备份过程不会打断正在执行的事务（无需锁表）
- 能够基于压缩等功能节约磁盘空间和流量
- 自动备份校验
- 还原速度快
- 可以流传将备份传输到另外一台机器上
- 在不增加服务器负载的情况备份数据

#### Xtrabackup备份原理

备份开始时首先会开启一个后台检测进程，实时检测mysq redo的变化，一旦发现有新的日志写入，立刻将日志记入后台日志文件xtrabackup_log中，之后复制innodb的数据文件一系统表空间文件ibdatax，复制结束后，将执行flush tables with readlock,然后复制.frm MYI MYD等文件，最后执行unlock tables,最终停止xtrabackup_log![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_005.png)输出如下提示信息

```
xtrabackup: Transaction log of lsn (2543172) to (2543181) was copied.
171205 10:17:52 completed OK!
```

#### Xtrabackup增量备份介绍

###### xtrabackup增量备份的原理

- 1)、首先完成一个完全备份，并记录下此时检查点LSN；
- 2)、然后增量备份时，比较表空间中每个页的LSN是否大于上次备份的LSN，若是则备份该页并记录当前检查点的LSN。

###### 增量备份优点

- 1)、数据库太大没有足够的空间全量备份，增量备份能有效节省空间，并且效率高；
- 2)、支持热备份，备份过程不锁表（针对InnoDB而言），不阻塞数据库的读写；
- 3)、每日备份只产生少量数据，也可采用远程备份，节省本地空间；
- 4)、备份恢复基于文件操作，降低直接对数据库操作风险；
- 5)、备份效率更高，恢复效率更高。

#### Xtrabackup安装

下载安装xtrabackup

```
wget https://www.percona.com/downloads/XtraBackup/Percona-XtraBackup-2.4.9/binary/redhat/6/x86_64/Percona-XtraBackup-2.4.9-ra467167cdd4-el6-x86_64-bundle.tar
[root@centos ~]# ll
total 703528
-rw-r--r-- 1 root root 654007697 Sep 27 09:18 mysql-5.7.17-linux-glibc2.5-x86_64.tar.gz
-rw-r--r-- 1 root root  65689600 Nov 30 00:11 Percona-XtraBackup-2.4.9-ra467167cdd4-el6-x86_64-bundle.tar
[root@centos ~]# tar xf Percona-XtraBackup-2.4.9-ra467167cdd4-el6-x86_64-bundle.tar
[root@centos ~]# yum install percona-xtrabackup-24-2.4.9-1.el6.x86_64.rpm -y
[root@centos ~]# which xtrabackup 
/usr/bin/xtrabackup
[root@centos ~]# innobackupex -v
innobackupex version 2.4.9 Linux (x86_64) (revision id: a467167cdd4)
#已经安装完成
```

创建测试数据

```
mysql> create database test;
Query OK, 1 row affected (0.00 sec)
mysql> use test;
Database changed
mysql> create table T1 (name varchar(10) not null,sex varchar(10) not null);
Query OK, 0 rows affected (0.15 sec)
mysql> insert into T1 values('zhang','man');
Query OK, 1 row affected (0.01 sec)
mysql> insert into T1 values('zhan','man');
Query OK, 1 row affected (0.01 sec)
mysql> insert into T1 values('sun','woman');
Query OK, 1 row affected (0.00 sec)
```

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_006.png)

#### Xtrabackup全量备份与恢复

```
[root@centos ~]# innobackupex --defaults-file=/etc/my.cnf --user=root --password="123456" --backup /root
```

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_007.png)![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_008.png)从备份过程截图可以看出会创建一个时间的目录

```
[root@centos ~]# ll /root/2017-12-04_13-57-29/
total 12352
-rw-r----- 1 root root   425 Dec  4 13:57 backup-my.cnf
-rw-r----- 1 root root  322 Dec  4 13:57 ib_buffer_pool
-rw-r----- 1 root root 12582912 Dec  4 13:57 ibdata1
drwxr-x--- 2 root root  4096 Dec  4 13:57 mysql
drwxr-x--- 2 root root   4096 Dec  4 13:57 performance_schema
drwxr-x--- 2 root root   12288 Dec  4 13:57 sys
drwxr-x--- 2 root root   4096 Dec  4 13:57 test
-rw-r----- 1 root root    22 Dec  4 13:57 xtrabackup_binlog_info
-rw-r----- 1 root root    113 Dec  4 13:57 xtrabackup_checkpoints
-rw-r----- 1 root root    537 Dec  4 13:57 xtrabackup_info
-rw-r----- 1 root root   2560 Dec  4 13:57 xtrabackup_logfile
#这里面就是相关的备份文件，同样也可以看到我们创建的库的名称
```

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_009.png)

```
[root@centos ~]#innobackupex --apply-log /root/2017-12-04_13-57-29/
#使用此参数使用相关数据性文件保持一致性状态
```

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_010.png)

```
mysql> drop table T1;
Query OK, 0 rows affected (0.01 sec)
mysql> select * from T1;
ERROR 1146 (42S02): Table 'test.T1' doesn't exist
```

接下来准备恢复误删除数据

```
#恢复数据之前需要保证数据目录是空的状态
[root@centos ~]# innobackupex --defaults-file=/etc/my.cnf --copy-back /root/2017-12-04_13-57-29/
```

```
[root@centos ~]# /etc/init.d/mysqld start
Starting MySQL. SUCCESS! 
[root@centos ~]# lsof -i :3306
COMMAND PID USER  FD TYPE DEVICE SIZE/OFF NODE NAME
mysqld 5935 mysql 21u  IPv6 21850  0t0  TCP *:mysql (LISTEN)
mysql> use test;
Database changed
mysql> select * from T1;
+-------+-------+
| name  | sex |
+-------+-------+
| zhang | man  |
| zhan  | man |
| sun  | woman |
+-------+-------+
3 rows in set (0.00 sec)
#恢复成功
```

#### Xtrabackup增量备份与恢复

#需要注意的是，增量备份仅能应用于InooDB或XtraDB表，对于MyISAM表，增量与全备相同

```
mysql> select * from T1;
+-------+-------+
| name | sex  |
+-------+-------+
| zhang | man  |
| zhan  | man  |
| sun  | woman |
| susun | woman |
| sige | man  |
| mgg  | man |
+-------+-------+
6 rows in set (0.00 sec)
```

创建用于增量备份的数据，用来模拟删除掉了全备后的数据，能否通过增量备份文件来恢复

```
[root@Vcentos ~]# innobackupex --defaults-file=/etc/my.cnf --user=root --password=123456 --incremental /backup/ --incremental-basedir=/root/2017-12-04_13-57-29

--incremental /backup/   #指定增量备份文件备份的目录
--incremental-basedir    #指定上一次全备或增量备份的目录
```

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_011.png)

```
[root@Vcentos ~]# ll /backup/2017-12-05_09-27-06/
total 312
-rw-r----- 1 root root    425 Dec  5 09:27 backup-my.cnf
-rw-r----- 1 root root    412 Dec  5 09:27 ib_buffer_pool
-rw-r----- 1 root root 262144 Dec  5 09:27 ibdata1.delta
-rw-r----- 1 root root     44 Dec  5 09:27 ibdata1.meta
drwxr-x--- 2 root root   4096 Dec  5 09:27 mysql
drwxr-x--- 2 root root   4096 Dec  5 09:27 performance_schema
drwxr-x--- 2 root root  12288 Dec  5 09:27 sys
drwxr-x--- 2 root root   4096 Dec  5 09:27 test
-rw-r----- 1 root root     21 Dec  5 09:27 xtrabackup_binlog_info
-rw-r----- 1 root root    117 Dec  5 09:27 xtrabackup_checkpoints
-rw-r----- 1 root root    560 Dec  5 09:27 xtrabackup_info
-rw-r----- 1 root root   2560 Dec  5 09:27 xtrabackup_logfile
[root@centos ~]# cd /backup/2017-12-05_09-27-06/
[root@centos 2017-12-05_09-27-06]# cat  xtrabackup_binlog_info
mysql-bin.000001 945
[root@centos 2017-12-05_09-27-06]# cat xtrabackup_checkpoints
backup_type = incremental
from_lsn = 2542843
to_lsn = 2547308
last_lsn = 2547317
compact = 0
recover_binlog_info = 0
```

删除一条数据来测试增量恢复

```
mysql> delete  from T1 where name='susun';
Query OK, 1 row affected (0.06 sec)
```

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_012.png)增量恢复操作过程如下

```
[root@centos ~]# innobackupex --apply-log --redo-only /root/2017-12-04_13-57-29/
[root@centos ~]# innobackupex --apply-log --redo-only /root/2017-12-04_13-57-29/ --incremental-dir=/backup/2017-12-05_09-27-06/
```

恢复全部数据

```
[root@centos ~]#innobackupex --defaults-file=/etc/my.cnf --copy-back /root/2017-12-04_13-57-29/
[root@centos ~]# /etc/init.d/mysqld start
Starting MySQL.. SUCCESS! 
[root@centos ~]# lsof -i :3306
COMMAND  PID  USER   FD   TYPE DEVICE SIZE/OFF NODE NAME
mysqld  23217 mysql  21u  IPv6 283226  0t0  TCP *:mysql (LISTEN)
```

查看恢复的数据完整性![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_013.png)以上就是针对 MySQL 数据库的数据备份与恢复的详细介绍，希望对大家有所帮助，**点个在看与转发支持一下吧**。

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_014.png)

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_015.png)

[疯狂涨价！甲骨文推出全新定价模式，想钱想疯了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535857&idx=1&sn=299d822c05deeb832b320e92d5f2f38a&chksm=e91829edde6fa0fb039f924a5fa29b8b5984a4cf907da4f95ae3b9d47083aef2583422dd81fe&scene=21#wechat_redirect)

[卸载 Notepad++！事实已证明，它更牛逼…](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535829&idx=1&sn=8c48ff6491f12850cc44d4de34ab5616&chksm=e91829c9de6fa0df8f03b678976f8b9bc258284e955cc92273871eaea847046d9e8449fff8ad&scene=21#wechat_redirect)

[你还在用 Xshell？试试这款跨平台 SSH 终端工具吧！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535792&idx=1&sn=8c1a03e91eb58b89522b7f5da4b9afce&chksm=e91829acde6fa0ba282c977c427ca1b3f5aaceb1a1537b7f2305cdbc171052575b1e5fea109d&scene=21#wechat_redirect)

[最牛逼的监控系统，不接受反驳！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535746&idx=1&sn=35f41b949c51fe7273ae9af428c73749&chksm=e918299ede6fa08879adbf181da4e7b1a96d94e39da57b8111e11f83528886f7f1581f63bc2e&scene=21#wechat_redirect)

[98家央企及下属409家上市企业全名单（ 2023版）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535736&idx=1&sn=943bf578022b3adb2b661252cb6c5ed5&chksm=e9182964de6fa072753e9ae9aa5baf64cb142c4e64e29a0598303f7d98232a61f49fe75b344d&scene=21#wechat_redirect)

[干掉 VPN ！下一代内核级虚拟网络组网神器横空出世](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535696&idx=1&sn=39b634c094fcbd029d2ebedd14bf199a&chksm=e918294cde6fa05a76288f563d374eb24e5bcf7267c14b644f4e4e7d1ec6d19c3a400c7ab909&scene=21#wechat_redirect)

[开工第一天！就把 Zabbix 换成了 Prometheus](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535644&idx=1&sn=6fbf22cffb49ac46d80fce99b1e6a2c7&chksm=e9182900de6fa016cd37d5b44b2c5d40a3d27f3fac765343a54e99ad1dece341fbf594ea40f4&scene=21#wechat_redirect)

![](006-死磕数据库系列（十）：MySQL 数据库的备份与恢复/img_016.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
