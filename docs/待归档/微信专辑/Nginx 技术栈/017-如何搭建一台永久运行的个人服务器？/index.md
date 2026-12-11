---
title: "如何搭建一台永久运行的个人服务器？"
author: "民工哥技术之路"
date: 2023-05-23
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539639&idx=1&sn=bbb373255ecbc227ed4c6db3f5ab44a4&chksm=e9183eabde6fb7bdd8b0a4c9e95f3d13f35d78e483fcf76379fb331c79f2e6f64b04a5a272ba#rd
tags: [wechat]
---
最近总是想搭建自己的网站，奈何皮夹里空空如也，服务器也租不起，更别说域名了。于是我就寻思能否自己搭建个服务器，还不要钱呢？

还真行！！！

经过几天的冲浪，我发现有两个免费的建站工具：Apache和Nginx

由于两个工具建站方法差不多，所以我就以Nginx为例

## 安装Nginx

首先前往Nginx官网（nginx.org)进行下载，也可以直接用我提供的链接下载1.23版本：http://nginx.org/download/nginx-1.23.1.zip

安装完之后解压，然后你会看到如下目录：

![](assets/img_002.png)由于 Nginx 的功能很多，而我们今天只是搭建个服务器，所以只会用到其中的一部分。

## 配置 Nginx

进入 conf 文件夹，打开 nginx.conf 文件进行编辑，里面的配置很多，我对其中一些重要的配置进行了说明(前面有#的表示并没有真正写入配置，若要加入，只需去掉#)。![](assets/img_003.png)

## 启动 Nginx 服务

配置完 Nginx 后，返回 Nginx 根目录，找到 nginx.exe，双击运行它，你会看到有个小黑框一闪而过，这说明 Nginx 已经成功启动！你可以打开浏览器，输入：虚拟主机名称: 监听的端口（刚刚的配置），回车，就会看到如下网页：![](assets/img_004.png)恭喜你，已经成功搭建了 Nginx 服务器！

## 为你的网站添加文件

光开启了服务可还不够，如果别人看到你的网站只有干巴巴的一段文字，有什么用？接下来，进入刚刚配置的文件夹位置，在该文件夹下新建一个 txt，打开后输入这段代码：

```
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta >
    <title>Document</title>
    <style>
        * {
            margin: 0;
            padding: 0;
        }
        html {
            height: 100%;
        }
        body {
            height: 100%;
        }
        .container {
            height: 100%;
            background-image: linear-gradient(to right, #fbc2eb, #a6c1ee);
        }
        .login-wrapper {
            background-color: #fff;
            width: 358px;
            height: 588px;
            border-radius: 15px;
            padding: 0 50px;
            position: relative;
            left: 50%;
            top: 50%;
            transform: translate(-50%, -50%);
        }
        .header {
            font-size: 38px;
            font-weight: bold;
            text-align: center;
            line-height: 200px;
        }
        .input-item {
            display: block;
            width: 100%;
            margin-bottom: 20px;
            border: 0;
            padding: 10px;
            border-bottom: 1px solid rgb(128, 125, 125);
            font-size: 15px;
            outline: none;
        }
        .input-item:placeholder {
            text-transform: uppercase;
        }
        .btn {
            text-align: center;
            padding: 10px;
            width: 100%;
            margin-top: 40px;
            background-image: linear-gradient(to right, #a6c1ee, #fbc2eb);
            color: #fff;
        }
        .msg {
            text-align: center;
            line-height: 88px;
        }
        a {
            text-decoration: none;
            color: #abc1ee;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="login-wrapper">
            <div class="header">Login</div>
            <div class="form-wrapper">
                <input type="text" >
                <input type="password" >
                <div class="btn">Login</div>
            </div>
            <div class="msg">
                Don't have account?
                <a href="#">Sign up</a>
            </div>
        </div>
    </div>
</body>
</html>
```

再将文件名改为 index.html，保存，最后再次打开浏览器，输入虚拟主机名称: 监听的端口（刚刚的配置），回车，你就会看见如下页面：![](assets/img_005.png)是不是非常好看？这个 index.html 其实是用 HTML+CSS 写出来的，感兴趣的同学可以去学习一下。

除了 html 文件，你还可以在该文件夹里放任何文件，如：图片，视频，压缩包等等。

## 内网穿透

服务器搭建完了，网页也有了，但其实除了跟你在同一个局域网下的人，都无法访问你的网站。

这里就要用到内网穿透了，所谓内网穿透，也即是局域网能够直接通过公网的 ip 去访问，极大的方便用户的日常远程的一些操作的使用。这里我建议大家使用飞鸽内网穿透，使用方法如下：

#### 注册

进入飞鸽内网穿透官网，进行注册，这步就不多讲了。

#### 开通隧道

注册好后，我们点击 “开通隧道” 选项，选择“免费节点”，有实力的也可以选贵的。![](assets/img_006.png)然后填写信息，其中前置域名可以自定，本地 ip 端口一定要设置成：你的内网 ip: 刚配置的端口号。

最后点击确认开通，就 OK 了，这样你就得到了免费域名 + 免费公网 ip。

#### 启动服务

点击此链接根据电脑系统下载客户端。下载完后解压，一共有两个文件：傻瓜式运行点击我. vbs 和 npc.exe。点击傻瓜式运行点击我. vbs，打开后会看见一个弹窗，让你填写指令。我们切回飞鸽官网，点击 “隧道管理”，如下图：根据电脑系统选择指令，点击复制，然后切回刚才的弹窗，将指令输入进去，点击确定。![](assets/img_007.png)这样内网穿透就成功了！打开浏览器，输入刚才开通的隧道的访问地址（上图被抹掉的地方），回车，同样能开到之前编写的网页，就成功了。

> *作者：NuoyaLucas
链接：https://blog.csdn.net/Lucas0623/article/details/126584307*

![](assets/img_008.png)

![](assets/img_009.png)

[微软放大招！旧 ISO 镜像全部作废。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539609&idx=1&sn=924bdc2164f8f4071cd6ff97e297bff2&chksm=e9183e85de6fb793d9176509c87cc7ab3b7d27f8d8c611cc977ab248da7df1d3547654acbddc&scene=21#wechat_redirect)

[面试官：运行ping xxx的时候发生了什么？问倒一大片](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539594&idx=1&sn=1487d8aea6302b7ef77467a24db13a8e&chksm=e9183e96de6fb7809fb0327d5e13933f7de1dddb85644d0cb67e37fd043d8ff7376c10d70a30&scene=21#wechat_redirect)

[国内顶级论坛！倒闭了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539592&idx=1&sn=6fee12fad9c3f2838fea60928a85bc39&chksm=e9183e94de6fb7822708cf345700aab9a405d56aee04ae99da3d4c006cbed3895ce005c8dbed&scene=21#wechat_redirect)

[正式发声：永久免费，网友：再见了，CentOS！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539543&idx=1&sn=4c3470a6dc97a0d5bd12ddab1987dbf4&chksm=e9183e4bde6fb75d9c5fc069fd08f7f0ed1bbcba8b934f73ecc9706fda44433a5a666d82d736&scene=21#wechat_redirect)

[校招污点公司黑名单！月薪2w也不敢去啊](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247539506&idx=1&sn=1c0804e25213290f9fe4b0b5adc8f50d&chksm=e9183e2ede6fb7383c386d0e5ae5f2e22f2859d88e56b142318dcd3598e9348bd06691953e1f&scene=21#wechat_redirect)...
