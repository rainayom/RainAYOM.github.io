---
title: "Web 可视化操作！一键完成自动化部署，这款神器有点厉害"
author: "民工哥技术之路"
date: 2022-07-07
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531510&idx=1&sn=2f1b46352ded678ef44555e62c388b04&chksm=e9181eeade6f97fced0d7d43376c578577484a37c9c0c4eeac3add62d148243e1046d836205f#rd
tags: [wechat]
---
可视化、自动化一直程序员追求的工具化最高境界！通过可视化界面来实现自动化过程，从而提高生产、工作效率。所以，好用的工具是必须的前提。

今天，给大家介绍一款轻量级自动化部署服务：Go Runner！

## 介绍

Go Runner 是领先的开源自动化项目部署服务！支持各种 web、php、java、python、go 等代码的发布，**所有操作可以通过 web 来一键完成**。Go Runner 基于 go 构建安装简单，无需安装其他依赖环境，开箱即用。Go Runner 是一个可自由配置项目的开源上线部署系统。

## 特性

- 支持 gitlab、github、gitee仓库；
- 支持手动发布上线部署；
- 支持Test、Dev等多种环境webhook自动化部署，减少团队协作及开发成本；
- websocket 实时展示部署中的 shell console

## 下载

大家可以通过访问 https://gitee.com/marksirl/go-runner/releases 选择自己需要的安装包（根据操作系统）进行下载

## 安装

解压安装包，详细的目录结构如下

![](assets/img_002.png)

## 配置

###### 配置 etc/config.yaml

具体的配置文件如下：

```
# 配置文件
Host: "127.0.0.1" # 运行addr
Port: "8080"      # 运行端口

# webhook 自动化部署回调域名，根域名，如www.gn.com/www.ol.com
Domain: "http://go.runner.io"

# mysql (此处配置暂时不用理会)
MysqlDNS: mysql://root:123456@tcp(127.0.0.1:3306)/pave?charset=utf8mb4&parseTime=True&loc=Local
TimeZone: Asia/Shanghai

# 本地redis连接配置
RedisDNS: 61c07e1ae08d08a2@127.0.0.1:6379
# 默认redis使用库
DefaultDb: 1
# redis队列使用库
QueueDb: 12
# 消费者work数量 
WorkNumber: 1
```

###### Nginx 配置

```
upstream runner {
    server 0.0.0.0:8080 weight=1;
}

server {
    listen       80;
    server_name  go.runner.io; # 域名设置
    access_log   /usr/local/var/log/nginx/runner.log; # 日志目录
    error_log    /usr/local/var/log/nginx/runner.error.log; # 日志目录

    index index.html index.htm;

    add_header Access-Control-Allow-Origin *;
    add_header Access-Control-Allow-Methods 'GET, POST, OPTIONS, PUT, DELETE, PATCH';
    add_header Access-Control-Allow-Headers 'DNT,Keep-Alive,User-Agent,Cache-Control,Content-Type,Authorization,Access-Token';
    # cors
    if ($request_method = 'OPTIONS') {
        return 204;
    }

    # api
    location / {
        client_max_body_size       50m;
        client_body_buffer_size    128k;
        proxy_connect_timeout      300;
        proxy_send_timeout         300;
        proxy_read_timeout         300;
        proxy_buffer_size          4k;
        proxy_buffers              4 32k;
        proxy_busy_buffers_size    64k;
        proxy_temp_file_write_size 64k;

        # 将客户端的 Host 和 IP 信息一并转发到对应节点
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header REMOTE-HOST $remote_addr;
        proxy_set_header HTTP-VIA $http_via;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;

        # 转发Cookie，设置 SameSite
        # proxy_cookie_path / "/; secure; HttpOnly; SameSite=strict";
        proxy_cookie_path / "/; HttpOnly; SameSite=Lax";

        # 执行代理访问真实服务器
        proxy_pass http://runner;
    }
    
    # websocket
    location /ws {
        proxy_set_header Upgrade "websocket";
        proxy_set_header Connection "upgrade";
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header Host $host;
        proxy_http_version 1.1;

        # 转发到多个 ws server
        proxy_pass http://runner;
    }
}
```

## 运行项目

运行项目前请保证 `data` 目录和 `runtime` 目录的`可写`权限

###### windows 用户打开cmd 运行

```
.\awesome-runner.exe
```

###### mac、linux 运行

```
./awesome-runner 
```

项目运行成功如下：

![](assets/img_003.png)

打开浏览器访问`http://go.runner.io/web` 进入 web 控制台

###### Web界面

![](assets/img_004.png)![](assets/img_005.png)![](assets/img_006.png)

## 项目部署脚本

需要明确部署脚本文件名为 `xxx.runner-ci.yml`，它是存在于您的实际项目根目录下，随仓库提交更新下载，用于约束和申明部署时执行的脚本的配置文件。配置文件格式说明如下：

```
# 工作目录
webpath: /Users/zrone/Developments/dtest/runnnn
# 部署分支，至少一个，可以配置多个，用于自动化部署触发部署
only:
  - master
  - dev
  - test
# 环境变量，用于脚本执行时申明环境变量，仅当前session有效，不会污染全局，可配置多个
environment:
  workdir: /home/wwwroot/deploy
  a: b
  c: d
# pull前运行脚本
prepare:
  - nginx -s stop
# pull 完成运行脚本
script:
  - cd ${webpath} && pwd
# 发布运行脚本
release:
  - nginx 
  - netstae -tunlp | grep 8080
```

## Webhook 自动化部署配置

###### sshkey

自动化部署使用 webhook 通知实现，支持 gitlab/github/gitee，实现前建议配置 sshkey, 可通过以下代码生成 sshkey。

```
ssh-keygen -t rsa
```

###### github webhook 配置

![](assets/img_007.png)![](assets/img_008.png)Payload Url 和 Secret，可在web后台项目配置中找到，分别对应通知地址和秘钥，复制粘贴保存即可。![](assets/img_009.png)

###### gitlab webhook 配置

![](assets/img_010.png)配置链接和私密授权码即可

###### gitee webhook 配置

![](assets/img_011.png)需要注意的是，gitee 的签名方式需要选择签名秘钥，否则可能无法通过验证。

![](assets/img_012.png)

![](assets/img_013.png)

[Grafana 9.0 正式发布！堪称最强！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531505&idx=1&sn=8e7cdc3ddf61f0e52ead8450f6381c4d&chksm=e9181eedde6f97fba34f37b4dcef2e5ba8e8a788495c003a5d73d1e9603d597d0925a39b5897&scene=21#wechat_redirect)

[Docker 火了！外部网络可直接访问映射到 127.0.0.1 的服务](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531407&idx=1&sn=d274c1dfc9c370adb08d34b8152f793e&chksm=e9181e93de6f9785e30f810e713c1ef3f1a9aa2e7df98dd00f9e3991b41579e995e0fd5cf59b&scene=21#wechat_redirect)

[俄罗斯著名压缩软件 7Zip 被抵制！伪开源、还有后门](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531385&idx=1&sn=4faa6da225edceb34de892b6ae9ff612&chksm=e9181e65de6f9773e7e688e15886bf003c193dc374e629405fd37db2b407911083806b5d2610&scene=21#wechat_redirect)

[GitLab 进军中国是为了服务中国用户，还是收割中国韭菜？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531331&idx=1&sn=9470c0d86b4c86940cf38351237c8030&chksm=e9181e5fde6f97497df1ebd96e88e001e3ff9b163cfe485c0c33b8532200c21128ffdf78f9e9&scene=21#wechat_redirect)

[重镑！首个国产桌面操作系统开发者平台正式发布](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531312&idx=1&sn=1094c41900072655491e22188971d830&chksm=e9181e2cde6f973a000ee4fd57576fd650fef297cf13ba465a6f8a6a9db3e8457b435f524a2a&scene=21#wechat_redirect)

[你还在用收费的文档管理工具？我这有更牛逼的选择](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531284&idx=1&sn=07ef511f13014928be204fd301dccd05&chksm=e9181e08de6f971e0baa3322b58d684d173b81e7b004da8e56322a1b5ddb51a7f37355c7211d&scene=21#wechat_redirect)

[我们公司使用 7 年的这套通用解决方案，稳的一批！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247531162&idx=1&sn=56c4005d4bc353af5ed2ebaca54895c1&chksm=e9181f86de6f969090cc646ce198e34d578a7b6ccc66d07a1a70225dfbe13e64ea5e89945505&scene=21#wechat_redirect)

![](assets/img_014.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
