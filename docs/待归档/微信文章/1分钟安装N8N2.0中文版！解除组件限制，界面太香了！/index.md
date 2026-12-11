---
title: "1分钟安装N8N2.0中文版！解除组件限制，界面太香了！"
author: "小小白学AI"
date: 2025-12-15
source: https://mp.weixin.qq.com/s/iuJ90QVeNrZUHfFhcb908w
tags: [wechat]
---
![](assets/img_001.png)

******学AI技术：www.javacn.site******

N8N 2.0 界面太帅了，执行的效果也很好看，如下图所示：

![](assets/img_002.png)

![](assets/img_003.png)

很多同学想玩自动化工作流，但看到 **n8n** 全是英文界面就头大。再加上最近 n8n 更新到了 2.0 版本，很多老教程都失效了。

别慌！今天磊哥手把手教你，**只需要 1 分钟，3 个步骤，就能在本地安装最新的 n8n 2.0 中文版！**

而且，我不光教你汉化，还要教你如何**解除 2.0 版本对 **`Execute Command`** 等组件的默认限制**。

话不多说，咱们直接开始！👇

## 视频教程

https://www.bilibili.com/video/BV1LYmCBiEBb/

## 🛠️ 第一步：搞定环境基础

首先，我们需要一个容器运行环境。

大家直接访问 `docker.com`，下载并安装 **Docker Desktop**。

![](assets/img_004.png)

安装过程很简单，一路默认点下去就行。安装完成后，确保 Docker 已经启动并在后台运行。

## 📄 第二步：准备关键配置文件

这是最关键的一步！

随便在电脑上找个风水宝地，创建一个文件夹。然后在里面新建一个名为 `docker-compose.yml` 的文件：

```
version: '3.8'

services:
n8n:
    image:deluxebear/n8n:2.0.0-chs# 镜像name:tag
    container_name:n8n2x
    restart:unless-stopped# 确保容器在意外退出时自动重启
    ports:
      -"5678:5678"# 将本地的5678端口映射到容器的5678端口
    environment:
      # 时区设置
      -TZ=Asia/Shanghai
      -GENERIC_TIMEZONE=Asia/Shanghai
      
      # 数据库配置
      # - DB_TYPE=postgresdb
      # - DB_POSTGRESDB_HOST=host.docker.internal
      # - DB_POSTGRESDB_PORT=5432
      # - DB_POSTGRESDB_DATABASE=n8nv2
      # - DB_POSTGRESDB_USER=postgres
      # - DB_POSTGRESDB_PASSWORD=12345678
      # - DB_POSTGRESDB_SCHEMA=public
      # - DB_POSTGRESDB_SSL_ENABLED=false

      # 启用 ExecuteCommand 和 LocalFileTrigger 节点
      -NODES_EXCLUDE=[]

      # 开启其他目录访问（默认只能访问 ~/.n8n-files目录）
      -N8N_RESTRICT_FILE_ACCESS_TO=/mnt
      -N8N_FILESYSTEM_ALLOW_LIST=/mnt

      # 语言设置
      -N8N_DEFAULT_LOCALE=zh-CN
      
      # 可选：日志级别
      -N8N_LOG_LEVEL=info
      # 可选：生产环境建议设置一个32位随机字符串作为加密密钥
      # - N8N_ENCRYPTION_KEY=your_32_character_encryption_key_here
      
    volumes:
      # 目录映射
      -D:\data\n8n-mnt:/mnt
```

**这个文件的内容非常重要，它决定了你的 n8n 是否是中文版，以及是否能解锁高级权限。**

> ⚠️ **注意**：目录映射前面路径换成你本地的路径。

有了这个文件，咱们就可以进行下一步了。

## 💻 第三步：一键启动

打开刚才存放文件的目录，在这个目录下打开命令行窗口（CMD 或 Terminal）。

输入启动命令并回车（通常是 `docker-compose up -d`）。

这时候你会看到代码飞快地跑起来，稍等片刻，Docker 就把服务启动好了。

## ✨ 见证奇迹的时刻

好，服务启动后，咱们打开浏览器访问一下，看看效果。

第一次访问需要简单的注册一下，输入信息，点击 Next，直接开始。

**重点来了！**

进来之后，大家可以看到：

1. **版本号实锤**：目前的版本号显示为 **2.0**，是最新的！
2. **全中文界面**：不管是菜单栏，还是新建工作流后的内部界面，统统都是中文！再也不用对着翻译软件查单词了。

## 🔥 独家优势：解除限制 + UI 升级

玩过 2.0 版本的同学可能知道，官方出于安全考虑，默认禁用了一些强大但危险的命令，比如 **Execute Command**（执行命令）等组件：

![](assets/img_005.png)

但在磊哥这套安装方式里，**这些被禁用的组件全都可以直接使用！** 我们可以去添加组件试一下，完全没问题，直接起飞！✈️

另外，不得不说，n8n 2.0 的界面设计真的**质的飞跃**。相比 1.0 版本，线条更加圆润，配色更加高级，操作起来丝般顺滑。

## 总结

只需三步，中文版、无限制、高颜值的 n8n 工作流平台就搭建好了。在这个基础上，咱们就可以愉快地通过拖拉拽来实现各种自动化神操作了。

**我是磊哥，每天分享一个实用的干货内容。**

觉得有用的话，记得**点赞、在看**支持一下，咱们下期见！👋

## 特殊说明

以上内容来自我的**[《AI 体系课》](https://mp.weixin.qq.com/s?__biz=MzkxOTcxNzIxOA==&mid=2247510988&idx=2&sn=0569c0548c65a8be71c85f37351030e1&scene=21#wechat_redirect)** ，该课程为视频教程(含图文课件)，**快速、系统**的带大家学习各种大模型应用技术，如**Python/LangChain/N8N/SpringAI/SpringAIAlibaba/LangChain4j/Dify/Coze/AI实战项目/AI常见面试题**等技术。

如果对此课程感兴趣，请加我微信：vipStone【备注：LLM】

![](assets/img_006.jpeg)
