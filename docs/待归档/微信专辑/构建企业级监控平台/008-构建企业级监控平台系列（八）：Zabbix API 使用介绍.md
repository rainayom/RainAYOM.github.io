---
title: "构建企业级监控平台系列（八）：Zabbix API 使用介绍"
author: "民工哥技术之路"
date: 2023-10-11
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247544839&idx=2&sn=884f0a3c4d6d2455679a1c3192e5750c&chksm=e918551bde6fdc0d243c0abc7a7a59029d9fa36f00144a9a911d91d97987d2604018ecd26075#rd
tags: [wechat]
---
## 什么是 API

API（Application Programming Interface，应用程序接口）是一些预先定义的函数，或指软件系统不同组成部分衔接的约定。目的是提供应用程序与开发人员基于某软件或硬件得以访问一组例程的能力，而又无需访问原码，或理解内部工作机制的细节。更多关于企业级监控平台系列的学习文章，请参阅：[构建企业级监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)，本系列持续更新中。

## Zabbix API

Zabbix分为Zabbix server、数据库和前端。Zabbix server和前端连接到数据库。当Zabbix server从PC或其他设备收集信息时，数据由二进制进程处理并写入数据库。每次打开前端并创建新主机时，相关信息也会写入数据库。

Zabbix API开始扮演着越来越重要的角色，尤其是在集成第三方软件和自动化日常任务时。很难想象管理数千台服务器而没有自动化是多么的困难。Zabbix API为批量操作、第三方软件集成以及其他作用提供可编程接口。![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_001.png)Zabbix API允许你以编程方式检索和修改Zabbix的配置，并提供对历史数据的访问。它广泛用于：

- 创建新的应用程序以使用Zabbix；
- 将Zabbix与第三方软件集成；
- 自动执行常规任务。

Zabbix API是基于Web的API，作为Web前端的一部分提供。它使用JSON-RPC 2.0协议，这意味着两件事：

- 该API包含一组独立的方法；
- 客户端和API之间的请求和响应使用JSON格式进行编码。

大多数API至少包含四种方法：get， create， update 和 delete ，分别是检索，创建，更新和删除数据。当完成了前端的安装配置后，你就可以使用远程HTTP请求来调用API。

#### API分类

根据单个或分布式平台上不同软件应用程序间的数据共享性能，可以将 API 分为四种类型：

- 远程过程调用（RPC）：通过作用在共享数据缓存器上的过程（或任务）实现程序间的通信。
- 标准查询语言（SQL）：是标准的访问数据的查询语言，通过通用数据库实现应用程序间的数据共享。
- 文件传输：文件传输通过发送格式化文件实现应用程序间数据共享。
- 信息交付：指松耦合或紧耦合应用程序间的小型格式化信息，通过程序间的直接通信实现数据共享。

#### API常用接口

```
user.login  #用户登录
host.get(create|delete|update)  #主机操作
hostgroup.get(create|delete|update)  #主机组操作
item.get(create|delete|update)  #监控项目操作
history.get  #历史数据查询
event.get  #事件查询
trigger.get  #触发器查询
```

更多关于企业级监控平台系列的学习文章，请参阅：[构建企业级监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)，本系列持续更新中。

## API的使用示例

#### 获取身份令牌

在server1中：

```
vim zabbix-api

curl -XPOST -H "Content-Type: application/json-rpc" -d ' #构建一个API的请求头
{
    "jsonrpc": "2.0",
    "method": "user.login",
    "params": {
        "user": "Admin",
        "password": "zabbix"
    },
    "id": 1,
    "auth": null
}' http://172.25.1.1/zabbix/api_jsonrpc.php

chmod +x zabbix-api
./zabbix-api
```

![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_002.png)可以看到，当我们运行脚本之后，会返回一个用户身份验证令牌，但是格式不太好看，我们可以加入 json 模块：

```
vim zabbix-api

curl -XPOST -H "Content-Type: application/json-rpc" -d '
{
    "jsonrpc": "2.0",
    "method": "user.login",
    "params": {
        "user": "Admin",
        "password": "zabbix"
    },
    "id": 1,
    "auth": null
}' http://172.25.1.1/zabbix/api_jsonrpc.php | python -m json.tool

./zabbix-api 
```

![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_003.png)

#### 检索主机

我们现在有一个有效的用户身份验证令牌，可以用来访问Zabbix中的数据。再开一台server1：![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_004.png)

```
>zabbix-api
vim zabbix-api

curl -XPOST -H "Content-Type: application/json-rpc" -d '
{
    "jsonrpc": "2.0",
    "method": "host.get",
    "params": {
        "output": [
            "hostid",
            "host"
        ],
        "selectInterfaces": [
            "interfaceid",
            "ip"
        ]
    },
    "id": 2,
    "auth": "6fc9c0869a025ec464754ec7b5c955a1" #这里填写之前我们获取到的身份令牌
}' http://172.25.1.1/zabbix/api_jsonrpc.php | python -m json.tool

./zabbix-api
```

![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_005.png)![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_006.png)![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_007.png)更多关于企业级监控平台系列的学习文章，请参阅：[构建企业级监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)，本系列持续更新中。

#### 删除主机

```
>zabbix-api
vim zabbix-api

curl -s -XPOST -H "Content-Type: application/json-rpc" -d '
{
    "jsonrpc": "2.0",
    "method": "host.delete",
    "params": [
        "10308"   #这里填写上面获取到的主机id
    ],
    "auth": "6fc9c0869a025ec464754ec7b5c955a1",  #这里填写之前我们获取到的身份令牌
    "id": 2
}' http://172.25.1.1/zabbix/api_jsonrpc.php | python -m json.tool
```

![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_008.png)接下来我们将自动发现和自动注册停用掉，否则你删除之后又会自动添加，我们就看不到效果了。![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_009.png)![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_010.png)

```
#执行
./zabbix-api
```

![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_011.png)可以看到，在监控界面已经将server3主机删除掉了：![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_012.png)

#### 创建主机

```
>zabbix-api
vim zabbix-api

curl -s -XPOST -H "Content-Type: application/json-rpc" -d '
{
    "jsonrpc": "2.0",
    "method": "host.create",
    "params": {
        "host": "server3",
        "interfaces": [ 
            {   
                "type": 1,
                "main": 1,
                "useip": 1,
                "ip": "172.25.1.3",
                "dns": "",
                "port": "10050"
            }
        ],      
        "groups": [
            {
                "groupid": "2"   #可以在监控页面点击配置-->主机群组后，网址上看到groupid
            }
        ],      
        "templates": [
            {
                "templateid": "10001" #可以在监控页面点击配置-->模板后，随便点击一个模板，在网址处可以看到templates
            }
        ]
    },
    "auth": "6fc9c0869a025ec464754ec7b5c955a1",
    "id": 2
}' http://172.25.1.1/zabbix/api_jsonrpc.php | python -m json.tool
```

![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_013.png)![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_014.png)

```
#执行
./zabbix-api
```

![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_015.png)执行完毕后，在监控界面可以看到，已经将server3主机创建并添加进去：
![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_016.png)更多关于企业级监控平台系列的学习文章，请参阅：[构建企业级监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)，本系列持续更新中。

#### 自定义信息监控

在server3中自定义监控内容：

```
####在自定义脚本中编写/etc/zabbix/zabbix_agentd.d/userparameter_nginx.conf：
UserParameter=nginx.active,curl -s http://127.0.0.1/status | grep Active | awk '{print $3}'
UserParameter=nginx.accept,curl -s http://127.0.0.1/status | awk NR==3 | awk '{print $1}'
```

![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_017.png)在server1中测试：![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_018.png)配置图形监控：![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_019.png)添加图形监控：![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_020.png)图形预览：![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_021.png)增加访问量，重新查看图形：![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_022.png)查看图形：![](008-构建企业级监控平台系列（八）：Zabbix API 使用介绍/img_023.png)更多的使用示例可以参考Zabbix官网的使用手册API部分。更多关于企业级监控平台系列的学习文章，请参阅：[构建企业级监控平台](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=3095510929230036998#wechat_redirect)，本系列持续更新中。

> *参考链接：https://blog.csdn.net/weixin_45775963/article/**details/104909239  https://blog.csdn.net/qq_41056224/**article/details/106467094*
