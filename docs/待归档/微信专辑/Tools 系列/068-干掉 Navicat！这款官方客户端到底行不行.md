---
title: "干掉 Navicat！这款官方客户端到底行不行?"
author: "民工哥技术之路"
date: 2021-06-22
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247517100&idx=1&sn=6400bfb43abc325378fd7d970227bd49&chksm=e918e6b0de6f6fa6f93be5a14eb219fc97a43a9bd02c4774f14fe5691a3245d1bf0a98bcf2a7#rd
tags: [wechat]
---
无论是开发、还是运维，选择一个好的工具，不仅能用的舒服，还能在很大程度上提高我们的工作生产效率。对于数据库的管理工具，在这之前我们也介绍过很多：[介绍一款免费好用的可视化数据库管理工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247493308&idx=2&sn=bed9e093efcee6300263602c6546d3a7&chksm=e91883a0de6f0ab637eb23eb4acdaedf1ff1a376e5c4b9887f1f5c05236997a0ee3082aff2ec&scene=21#wechat_redirect)

[发现一款好用到爆的数据库工具，吊炸天的功能，真TMD多！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247516287&idx=1&sn=863aa750c95b0466cd72aa49fd262991&chksm=e918e563de6f6c7560645e4efc9013d7934a6e55b20b382cf4a6ead335a30db3b642634a0760&scene=21#wechat_redirect)

大家首选都是开源免费的，不过有些收费的工具功能也相当强大，不防尝试一下。但是我们今天不讲其它的开源软件，来试试官方的工具，难道不比其它开源工具强吗？？不香吗？只有试过才知道。

MySQL 的官方客户端工具 MySQL Workbench，今天的主角。

## 安装

官方下载地址：https://dev.mysql.com/downloads/workbench/

![](068-干掉 Navicat！这款官方客户端到底行不行/img_001.png)

目前版本是 8.0.25 ，点击下载即可（需要注册用户）。如需此软件的可在民工哥技术之路公众号后台回复关键字 **MySQL Workbench** 获取。

下载完成后会得到一个 mysql-workbench-community-8.0.25-winx64.msi的文件，双击安装即可。

![](068-干掉 Navicat！这款官方客户端到底行不行/img_002.png)

安装完成后打开的界面

![](068-干掉 Navicat！这款官方客户端到底行不行/img_003.png)

## 使用操作

###### 连接数据库

使用左上方的Database菜单中的连接数据库按钮，或者点击图的 + 号去连接数据库都可以。

![](068-干掉 Navicat！这款官方客户端到底行不行/img_004.png)

输入数据库的相关信息即可。

![](068-干掉 Navicat！这款官方客户端到底行不行/img_005.png)

![](068-干掉 Navicat！这款官方客户端到底行不行/img_006.png)

成功连接后的界面

![](068-干掉 Navicat！这款官方客户端到底行不行/img_007.png)

###### 状态管理

数据库的状态

![](068-干掉 Navicat！这款官方客户端到底行不行/img_008.png)

数据库的权限信息

![](068-干掉 Navicat！这款官方客户端到底行不行/img_009.png)

实例管理

![](068-干掉 Navicat！这款官方客户端到底行不行/img_010.png)

日志

![](068-干掉 Navicat！这款官方客户端到底行不行/img_011.png)

性能界面

![](068-干掉 Navicat！这款官方客户端到底行不行/img_012.png)

###### 表操作

查看表结构

![](068-干掉 Navicat！这款官方客户端到底行不行/img_013.png)

修改表结构

![](068-干掉 Navicat！这款官方客户端到底行不行/img_014.png)

![](068-干掉 Navicat！这款官方客户端到底行不行/img_015.png)

###### 数据管理

![](068-干掉 Navicat！这款官方客户端到底行不行/img_016.png)

通过使用select Rows 来查看表里数据，点击之后发现这个工具已将这个图形化操作自动转换成了 sql 语句。

![](068-干掉 Navicat！这款官方客户端到底行不行/img_017.png)

如果要修改表中字段的数据，直接双击字段的值即可，然后修改成你想要的值，这里你会发现原来灰色状态的 Apply 按钮变蓝，点击它即可。

![](068-干掉 Navicat！这款官方客户端到底行不行/img_018.png)

最终工具将你的操作转换成SQL语句

```
UPDATE `sys`.`sys_config` SET `value` = '1000' WHERE (`variable` = 'statement_performance_analyzer.limit');
```

确认即可修改完成。

![](068-干掉 Navicat！这款官方客户端到底行不行/img_019.png)

###### SQL 编辑

![](068-干掉 Navicat！这款官方客户端到底行不行/img_020.png)

直接点击左上角的图标即可

![](068-干掉 Navicat！这款官方客户端到底行不行/img_021.png)

使用还是比较方便的

总体来说，MySQL Workbench 操作简单、方便。但对比 Navicat，还是有居多不足之处：

- Navicat支持 MySQL、MariaDB、MongoDB、SQL Server、Oracle、PostgreSQL等多种数据库
- MySQL Workbench只支持 MySQL
- Navicat 可以备份数据和表结构，这个功能非常实用、强大
- MySQL Workbench 只能导入、导出 SQL
- Navicat 可以设计数据库
- MySQL Workbench 无此功能，需要其它第三方工具配合

如果你的工作中只有Mysql数据库，那么 MySQL Workbench 可能是个不错的选择，但是如果还需要管理其它的数据库、或者需要更强大功能需求，MySQL Workbench 显然不太合适。所以，工具的选择还是要看具体的使用场景与需求。

也欢迎大家留言参与讨论，你在使用 MySQL Workbench 或其它数据库管理工具过程的经验分享，或者你有更好用的工具也可以留言分享出来，大家一同学习共同提高生立效率。
