---
title: "进阶分布式系统架构系列（十五）：Zookeeper 可视化工具"
author: "民工哥技术之路"
date: 2023-09-04
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247543497&idx=2&sn=fbeb1542f406bc683845dbdc059653de&chksm=e9184fd5de6fc6c30ddc143bb2630b75dfa62d67414abb8d514565897b0eeea515572929f65a#rd
tags: [wechat]
---
介绍几款Zookeeper可视化管理工具。

## Zookeeper 图形化工具 ZooInspector

- ZooInspector下载地址：https://issues.apache.org/jira/secure/attachment/12436620/ZooInspector.zip
- ZooInspector带bat启动的版本：链接: https://pan.baidu.com/s/1_HymsNrbvEUy0wSTxMarAA 提取码: p7uf

下载完后，解压压缩包，进入zookeeper-dev-ZooInspector.jar目录后执行run jar包命令。

用cmd命令进入目录ZooInspector\build，运行zookeeper-dev-ZooInspector.jar。![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_001.png)![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_002.png)进入目录之后，执行命令

```
java -jar zookeeper-dev-ZooInspector.jar
```

登录客户端：输入zk服务的ip和端口![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_003.png)登录后：查看zk各节点信息![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_004.png)如果说每次都cmd和运行命令太麻烦，写个bat快捷启动。在解压目录新建start.bat文件（build文件夹同级目录）。![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_005.png)写入如下命令（cmd运行start.bat所在目录下的build文件夹下的zookeeper-dev-ZooInspector.jar）.

```
@echo off
:: 设置变量,=号前后不要加空格
rem 当前盘符
:: set pan=%~d0
:: echo 所在盘符:%pan%
rem 当前盘符和路径
set panPath=%~dp0
:: echo 所在盘符和路径:%panPath%

rem 路径处理
set filePath=%panPath%build
echo ZooInspector.jar所在目录:%filePath% 
rem cmd运行start.bat所在目录下的build文件夹下的zookeeper-dev-ZooInspector.jar
rem 拼接完成的命令格式类似：cmd /k "cd C:\Users\Administrator\Desktop\ZooInspector\build  && java -jar zookeeper-dev-ZooInspector.jar"
cmd /k "cd %filePath% && java -jar zookeeper-dev-ZooInspector.jar
pause
```

双击start.bat，就会自动打开工具，如下图所示：![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_006.png)觉得还不方便的，可以把start.bat发送到桌面快捷方式，这样可以不用每次打开文件夹。注：该工具当前版本对应的cmd黑色关闭，客户端会一并退出。

## Zookeeper图形化工具 prettyZoo

PrettyZoo 是一个基于 JavaFX 和 Apache Curator 实现的 Zookeeper 图形化工具，该项目完全开源。名字prettyZoo，意为美丽的动物园。

它拥有众多个性化的功能，比如

- 支持 Mac / WIndows / Linux 多平台
- 支持 SSH-Tunnel 连接
- 节点 CRUD （增删改查）
- 节点数据 pretty format，目前支持 JSON、XML
- 支持命令行操作（80% 的命令都支持了）
- 支持 4-letter command

github：https://github.com/vran-dev/PrettyZoo/

根据自己需要下载对应版本，我用的是windows版本，选.msi。

- 下载地址：https://github.com/vran-dev/PrettyZoo/releases/download/![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_007.png)下载完成点击安装![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_008.png)![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_009.png)配置完成之后，点击save保存，然后双击连接即可进入![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_010.png)![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_011.png)

## Zookeeper 图形化工具 ZooKeeperAssistant

![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_012.png)ZooKeeperAssistant意为zookeeper助手，是一款zookeeperk可视化管理与监控工具，是企业化的可视化工具（有些功能需要收费），UI设计好看。

- 官网：http://www.redisant.cn/za
- 下载：https://download.redisant.com/

![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_013.png)下载完成之后是一个压缩包，解压后运行.exe后缀文件![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_014.png)![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_015.png)配置zk连接名和连接信息![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_016.png)![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_017.png)

## zkui

zkui是zookeeper的一个web管理界面，可以对zookeeper进行CRUD操作。

github地址：https://github.com/DeemOpen/zkui

###### 环境要求

- 编译环境官方要求是jdk7，但是浪尖这里jdk8正常运行。
- 本文使用的maven版本是mvn-3.3.3

#### 安装部署

###### 编译打包

```
mvn clean install
```

在执行结束之后，会在target目录下生成一个jar包。![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_018.png)

###### 配置

```
vim config.cfg
添加如下配置
# zkui web页面访问端口
serverPort=9090

# zookeeper集群的IP地址和端口
zkServer=localhost:2181

# 设置登录zkui的用户名和密码，这里是默认值
userSet = {"users": [{ "username":"admin" , "password":"manager","role": "ADMIN" },{ "username":"appconfig" , "password":"appconfig","role": "USER" }]}
```

###### 启动

启动zkui也比较简单，可以直接执行。

```
$ java -jar zkui-2.0-SNAPSHOT-jar-with-dependencies.jar
```

也可以使用nohup &是其变为后台进程。

```
nohup java -jar target/zkui\-2.0\-SNAPSHOT-jar-with\-dependencies.jar &
```

###### 登陆ui

访问http://localhost:9090即可看到以下界面：输入刚刚设置的用户名密码：admin/manager即可登录。![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_019.png)![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_020.png)![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_021.png)![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_022.png)

## taokeeper 监控工具

基于zookeeper的监控管理工具taokeeper，由淘宝团队开源的zk管理中间件，安装前要求服务前先配置nc 和 sshd。

###### 下载数据库脚本

```
wget https://github.com/downloads/alibaba/taokeeper/taokeeper.sql
```

###### 下载主程序

```
wget https://github.com/downloads/alibaba/taokeeper/taokeeper-monitor.tar.gz
```

###### 下载配置文件

```
wget https://github.com/downloads/alibaba/taokeeper/taokeeper-monitor-config.properties
```

###### 配置 taokeeper-monitor-config.properties

```
#Daily 
systemInfo.envName=DAILY 
#DBCP 
dbcp.driverClassName=com.mysql.jdbc.Driver 
#mysql连接的ip地址端口号 dbcp.dbJDBCUrl=jdbc:mysql://192.168.60.130:3306/taokeeper dbcp.characterEncoding=GBK
#用户名
dbcp.username=root 
#密码 
dbcp.password=root 
dbcp.maxActive=30
dbcp.maxIdle=10 
dbcp.maxWait=10000 
#SystemConstant 
#用户存储内部数据的文件夹 
#创建/home/zookeeper/taokeeperdata/ZooKeeperClientThroughputStat SystemConstent.dataStoreBasePath=/home/zookeeper/taokeeperdata 
#ssh用户 
SystemConstant.userNameOfSSH=zookeeper
#ssh密码 
SystemConstant.passwordOfSSH=zookeeper 
#Optional 
SystemConstant.portOfSSH=22
```

###### 安装配置 tomcat，修改catalina.sh

```
#指向配置文件所在的位置 
JAVA_OPTS=-DconfigFilePath="/home/zookeeper/taokeeper-monitor-tomcat/webapps/ROOT/conf/taokeeper-monitor-config.properties"
```

###### 部署工程启动

![](015-进阶分布式系统架构系列（十五）：Zookeeper 可视化工具/img_023.png)

> *参考来源：https://blog.csdn.net/qq_41929714/article/**details/127865231  https://github.com/DeemOpen/zkui https://blog.csdn.net/qq_43409401/article/details**/128554334*
