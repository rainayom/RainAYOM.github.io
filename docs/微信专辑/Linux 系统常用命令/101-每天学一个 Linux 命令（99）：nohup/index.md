---
title: "每天学一个 Linux 命令（99）：nohup"
author: "民工哥技术之路"
date: 2021-04-05
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=3&sn=07e44cd596c8354808f45db9911fd331&chksm=e918c9bade6f40ac42f47a04a30c656801a6eddffff168e1ee54830ef90fa6a5b933efe1d4ca#rd
tags: [wechat]
---
## 命令简介

nohup 命令用于将进程放后台运行（不挂断）。

## 命令语法

```
nohup Command [ Arg … ] [ & ]
```

## 选项说明

```
--help    #打印帮助信息并退出
--version  #打印版本信息并退出
```

## 应用举例

后台运行

```
[root@centos7 ~]# nohup java -server -Xms128M -Xmx512M -XX:MetaspaceSize=128M -jar test.jar $1 $2 $3 &
```

执行test.sh 脚本，并重定向输入到 test.log 文件

```
[root@centos7 ~]# nohup /scripts/test.sh > test.log 2>&1 &

2>&1 解释
#将标准错误 2 重定向到标准输出 &1 ，标准输出 &1 再被重定向输入到 test.log 文件中。
0 – stdin (standard input，标准输入)
1 – stdout (standard output，标准输出)
2 – stderr (standard error，标准错误输出)
