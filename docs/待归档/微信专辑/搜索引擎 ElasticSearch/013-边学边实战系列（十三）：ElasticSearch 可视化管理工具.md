---
title: "边学边实战系列（十三）：ElasticSearch 可视化管理工具"
author: "民工哥技术之路"
date: 2023-06-05
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247540242&idx=2&sn=9d29855ef28b78d99ac44d0065c44617&chksm=e9183b0ede6fb218b1f495580674a784c5ac332c917ed6e24b2ba2f3986d8929e0287c882d59#rd
tags: [wechat]
---
本文主要介绍几款比较常见的可视工具，供大家自行选择，工具没有好坏之分，只有适合之说，所以，选择合适自己的才是最好的。

工欲善其事，必先利其器。Elasticsearch 和我们的数据库是一样的都需要客户端才可以看到相关数据。更多关于 ElasticSearch 数据库的学习文章，请参阅：[搜索引擎 ElasticSearch](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2931171682919415809#wechat_redirect)，本系列持续更新中。

## 推荐的五种客户端

1.Elasticsearch-Head ， Elasticsearch-Head 插件在5.x版本之后已不再维护，界面比较老旧。

2.cerebro 据传该插件不支持ES中5.x以上版本。

3.kinaba 功能强大，但操作复杂，以后可以考虑。

4.Dejavu 也是一个 Elasticsearch 的 Web UI 工具，其 UI界面更符合当下主流的前端页面风格，因此使用起来很方便。但是网上可借鉴的文档较少，我也没有细查。

5.ElasticHD 不依赖ES的插件安装，更便捷；导航栏直接填写对应的ES IP和端口就可以操作Es了。

## Dejavu 下载、安装、使用

github地址：https://github.com/appbaseio/dejavu/

###### Docker安装

```
docker run -p 1358:1358 -d appbaseio/dejavu
```

启动访问：http://localhost:1358/

###### 使用效果

这个数据预览页面非常直观，索引/类型/文档 看得一清二楚![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_002.png)查询功能![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_003.png)![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_004.png)更多关于 ElasticSearch 数据库的学习文章，请参阅：[搜索引擎 ElasticSearch](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2931171682919415809#wechat_redirect)，本系列持续更新中。

## elasticsearch-head 下载、安装、使用

#### Windows

###### 配置Node环境

Head插件是采用HTML编写的，它的运行需要Node.js环境。npm在安装Nodejs时顺带已经安装成功了。

###### 安装Grunt

Grunt是一个基于命令的Javascript工程命令行构建工具。

使用npm安装Grunt的安装命令如下：

```
npm install -g grunt-cli
```

测试是否安装成功

```
grunt -version
```

###### 下载Head插件源码

https://github.com/mobz/elasticsearch-head

到elasticsearch-head-5.0.0 目录下，安装依赖：

```
npm install
```

###### 修改Elastic search配置

编辑 `elasticsearch-x.x.x/config/elasticsearch.yml`，加入如下配置：

```
http.cors.enabled: true
http.cors.allow-origin: "*"
```

作用是开启HTTP对外提供服务，使 Head插件能够访问Elasticsearch集群，修改完成之后需重启 Elasticsearch。

###### 修改Head插件配置文件

打开`elasticsearch-head-master/Gruntfile.js`，找到下面connect属性，修改hostname的值为Elasticsearch的访问IP：（默认没有hostname这一项，此时hostname值实际为localhost，所以本处不配置也可以）

```
connect: {
 server: {
  options: {
   hostname: 'localhost',
   port: 9100,
   base: '.',
   keepalive: true
  }
 }
}
```

###### 启动Head插件

切换到elasticsearch-head-master/目录下，运行启动命令:

```
grunt server
```

启动结果如下：![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_005.png)建议将命令写为批处理：

```
cd /d D:\dev\ES\elasticsearch-head-5.0.0
grunt server
@cmd /k
Docker
docker run -d -p 9100:9100 docker.io/mobz/elasticsearch-head:5
```

###### 使用

访问 http://localhost:9100

使用效果![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_006.png)![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_007.png)更多关于 ElasticSearch 数据库的学习文章，请参阅：[搜索引擎 ElasticSearch](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2931171682919415809#wechat_redirect)，本系列持续更新中。

## ElasticHD 下载、安装、使用

目前支持如下功能：

```
ES 实时搜索；
ES DashBoard 数据可视化；
ES Index Template (在线修改、查看、上传）；
SQL Converts to DSL；
ES 基本查询文档
```

不要下载源码，要下载可执行程序：https://github.com/360EntSecGroup-Skylar/ElasticHD/releases/![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_008.png)在bin下启动bat即可，如果不行，就需要使用cmd启动。

命令：

```
cd D:\Eshome\esHD  （这里替换掉你下载解压后的文件夹目录）

ElasticHD -p 127.0.0.1:9800
```

![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_009.png)如果你觉得每次都这样启动麻烦，可以用个记事本写下来，然后把记事本后缀名改成.bat ，这样就双击启动了。

然后，我们浏览器访问下（如果你启动的服务想要别的电脑访问，就不要使用127.0.0.1 ，要使用局域网IP或者外网的固定IP）。![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_010.png)![](013-边学边实战系列（十三）：ElasticSearch 可视化管理工具/img_011.png)

> *参考来源：https://blog.csdn.net/feiying0canglang/article/**details/126347285
https://blog.csdn.net/zth_killer/article/**details/122744578*
