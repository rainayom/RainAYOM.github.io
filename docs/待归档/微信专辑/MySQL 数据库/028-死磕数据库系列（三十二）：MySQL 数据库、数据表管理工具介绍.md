---
title: "死磕数据库系列（三十二）：MySQL 数据库、数据表管理工具介绍"
author: "民工哥技术之路"
date: 2023-03-21
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247537115&idx=2&sn=ddafba4a350755f5aaa5d836846c9a46&chksm=e91834c7de6fbdd1e1c83ed19699f838c8ae450306423ef348e080042f86dab2cf933da70279#rd
tags: [wechat]
---
今天我将详细的为大家介绍 MySQL 数据库、数据[表](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536282&idx=2&sn=e8e95bfde50800cbd160f03ccfce40ac&chksm=e9182b86de6fa2908d11c263fa1ec7592b209e739b773f8451a8ad656df4e7c27c7131fc6e38&scene=21#wechat_redirect)相关工具的相关知识，希望大家能够从中收获多多！如有帮助，请点在看、转发支持一波！！！

## 数据库比较工具 mysqldbcompare

`mysqldbcompare` 用于比较两个服务器或同个服务器上的数据库，有文件和数据，并生成差异性 SQL 语句。

要比较数据表，请用另外一个工具：`mysqldiff`（下一节介绍）。以下是 `mysqldbcompare` 的用法。

#### 安装

`mysqldbcompare` 是 MySQL Utilities 中的一个脚本，默认的MySQL不包含工具集，所以需要独立安装。

- MySQL Utilities 下载地址：http://downloads.mysql.com/archives/utilities/
- Windows 系统中需提前安装“Visual C++ Redistributable Packages for Visual Studio 2013”，下载地址：https://www.microsoft.com/en-gb/download/details.aspx?id=40784

Linux 系统在下载页面选择对应发行版。![](028-死磕数据库系列（三十二）：MySQL 数据库、数据表管理工具介绍/img_002.png)

#### 语法

mysqldbcompare 的语法如下：

```
$ mysqldbcompare --server1=user:pass@host:port:socket --server2=user:pass@host:port:socket db1:db2
```

#### 参数说明

```
--server1：#MySQL服务器1配置。
--server2：#MySQL服务器2配置。如果是同一服务器，--server2可以省略。
db1:db2：#要比较的两个数据库。如果比较不同服务器上的同名数据库，可以省略:db2。
--all：#比较所有两服务器上所有的同名数据库。--exclude排除无需比较的数据库。
--run-all-tests：#运行完整比较，遇到第一次差异时不停止。
--changes-for=：#修改对象。例如--changes-for=server2，那么对比以sever1为主，生成的差异的修改也是针对server2的对象的修改。
-d DIFFTYPE,--difftype=DIFFTYPE：#差异的信息显示的方式，有[unified|context|differ|sql]，默认是unified。如果使用sql，那么就直接生成差异的SQL，这样非常方便。
--show-reverse：#在生成的差异修改里面，同时会包含server2和server1的修改。
--skip-table-options：#保持表的选项不变，即对比的差异里面不包括表名、AUTO_INCREMENT、ENGINE、CHARSET等差异。
--skip-diff：#跳过对象定义比较检查。所谓对象定义，就是CREATE语句()里面的部分，--skip-table-options是()外面的部分。
--skip-object-compare：#默认情况下，先检查两个数据库中相互缺失的对象，再对都存在对象间的差异。这个参数的作用就是，跳过第一步，不检查相互缺失的对象。
--skip-checksum-table：#数据一致性验证时跳过CHECKSUM TABLE。
--skip-data-check：#跳过数据一致性验证。
--skip-row-count：#跳过字段数量检查。
```

#### 示例

比较两个数据库，并生成差异SQL：

```
$ mysqldbcompare --server1=root:root@localhost --server2=root:root@localhost db1:db2 --changes-for=server1 -a --difftype=sql

# WARNING: Objects in server1.db1 but not in server1.db2:
# TABLE: table2
#
# WARNING: Objects in server1.db2 but not in server1.tb1:
# TABLE: table3
#
#                                                   Defn    Row     Data
# Type      Object Name                             Diff    Count   Check
#-------------------------------------------------------------------------
# TABLE     t1                                      pass    pass    -
#           - Compare table checksum                                FAIL
#           - Find row differences                                  FAIL
#
# Transformation for --changes-for=server1:
#

# Data differences found among rows:
UPDATE db1.t1 SET b = 'Test 123' WHERE a = '1';
UPDATE db1.t1 SET b = 'Test 789' WHERE a = '3';
DELETE FROM db1.t1 WHERE a = '4';
INSERT INTO db1.t1 (a, b) VALUES('5', 'New row - db2');

# Database consistency check failed.
#
# ...done
```

`WARNING` 之后提示两个数据库表之间的差异，也就是一个数据库中有，另一个数据库没有的数据表。

之后就是差异的[SQL](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247521201&idx=2&sn=e268c0f9dfdf3243770214d2c792fe97&chksm=e918f6adde6f7fbb79598ade4265dcc38666632f1b98cbf322d6bac8f6680fc91682bfbd91ca&scene=21#wechat_redirect)语句了，把有 `#` 号注释的行删掉，就能直接在数据库中执行了。

说明：执行MySQL语句时可能会遇到这样错误：`Error 1054 – Unknown column ‘name’ in ‘aspect’`

这是因为 `mysqldbcompare` 生成的 `ALTER` 语句中，用逗号 `,` 拼装了多条 `ADD`、`CHANGE` 等语句，如果这些语句还包含 `AFTER` 关键字，就会提示这个错误并中断执行[MySQL](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247520578&idx=1&sn=bc8a2c52e50ebc4ae4a3e8229d9ed5f6&chksm=e918f45ede6f7d48f38791153c5a17b892d0fdbaaf2bc6a87e300212a237fd1d5c06bf0287be&scene=21#wechat_redirect)语句。解决的办法就是：去除 `AFTER` 及其后面的条件。更多关于MySQL学习的文章，请参阅：[死磕数据库系列之 MySQL](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2796093473857929216&scene=173&from_msgid=2247536256&from_itemidx=2&count=3&nolastread=1&scene=21#wechat_redirect) ，本系列持续更新中。

## 数据表比较工具 mysqldiff

本文介绍mysqldiff工具来比较数据表结构，并生成差异SQL语句。

`mysqldiff` 类似 Linux 下的 diff 命令，用来比较对象的定义是否相同，并显示不同的地方。

以下是 `mysqldiff` 的用法。

#### 安装

`mysqldiff` 是 MySQL Utilities 中的一个脚本，默认的 MySQL 不包含这个工具集，所以需要独立安装（只需安装 MySQL Utilities就可以了）。

- MySQL Utilities下载地址：http://downloads.mysql.com/archives/utilities/
- Windows 系统中需提前安装 Visual C++ Redistributable Packages for Visual Studio 2013，下载地址：https://www.microsoft.com/en-gb/download/details.aspx?id=40784

Linux系统在下载页面选择对应发行版。

#### 语法

mysqldiff 的语法格式是：

```
$ mysqldiff --server1=user:pass@host:port:socket --server2=user:pass@host:port:socket db1.object1:db2.object1 db3:db4
```

这个语法有两个用法：

- `db1:db2`：如果只指定数据库，那么就将两个数据库中互相缺少的对象显示出来，不比较对象里面的差异。这里的对象包括表、存储过程、函数、触发器等。
- `db1.object1:db2.object1`：如果指定了具体表对象，那么就会详细对比两个表的差异，包括表名、字段名、备注、索引、大小写等所有的表相关的对象。

#### 参数说明

```
db1:db2：#如果只指定数据库，那么就将两个数据库中互相缺少的对象显示出来，不比较对象里面的差异。这里的对象包括表、存储过程、函数、触发器等。
db1.object1:db2.object1：#如果指定了具体表对象，那么就会详细对比两个表的差异，包括表名、字段名、备注、索引、大小写等所有的表相关的对象。
接下来看一些主要的参数：
--server1：#配置server1的连接。
--server2：#配置server2的连接。
--character-set：#配置连接时用的字符集，如果不显示配置默认使用character_set_client。
--width：#配置显示的宽度。
--skip-table-options：#保持表的选项不变，即对比的差异里面不包括表名、AUTO_INCREMENT、ENGINE、CHARSET等差异。
-d DIFFTYPE,--difftype=DIFFTYPE：#差异的信息显示的方式，有[unified|context|differ|sql]，默认是unified。如果使用sql，那么就直接生成差异的SQL，这样非常方便。
--changes-for=：#修改对象。例如--changes-for=server2，那么对比以sever1为主，生成的差异的修改也是针对server2的对象的修改。
--show-reverse：#在生成的差异修改里面，同时会包含server2和server1的修改。
```

#### 范例

先创建两个表。

```
use study;

create table test1(
    id int not null primary key,
    a varchar(10) not null,
    b varchar(10),
    c varchar(10) comment 'c',
    d int
)ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='test1';

create table test2(
    id int not null,
    a varchar(10),
    b varchar(5),
    c varchar(10),
    D int
)ENGINE=myisam DEFAULT CHARSET=utf8 COMMENT='test2';
```

不使用 `--skip-table-options`

```
mysqldiff --server1=root:root@localhost --server2=root:root@localhost --changes-for=server2 --show-reverse --difftype=sql study.test1:study.test2
```

![](028-死磕数据库系列（三十二）：MySQL 数据库、数据表管理工具介绍/img_003.png)使用 `--skip-table-options`![](028-死磕数据库系列（三十二）：MySQL 数据库、数据表管理工具介绍/img_004.png)如果需要生成 SQL 文件，加上输出就可以了：

```
mysqldiff --server1=root:root@localhost --server2=root:root@localhost --changes-for=server2 --show-reverse --difftype=sql study.test1:study.test2 > output.sql
```

说明：执行 MySQL 语句时可能会遇到这样错误：`Error 1054 – Unknown column ‘name’ in ‘aspect’`

这是因为 `mysqldbcompare` 生成的 `ALTER` 语句中，用逗号 `,` 拼装了多条 `ADD`、`CHANGE` 等语句，如果这些语句还包含 `AFTER` 关键字，就会提示这个错误并中断执行MySQL语句。解决的办法就是：去除 `AFTER` 及其后面的条件。

> *来源：https://wenjiangs.com/article/mysqldiff.html*
