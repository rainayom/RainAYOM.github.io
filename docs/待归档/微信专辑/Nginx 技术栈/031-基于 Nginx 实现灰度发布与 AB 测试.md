---
title: "基于 Nginx 实现灰度发布与 AB 测试"
author: "民工哥技术之路"
date: 2021-10-09
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247522673&idx=1&sn=2b7422b8c2836fe0caeb4172a272e5cb&chksm=e918fc6dde6f757b8e4cb0c3f477d0433936ef3607f51f1ffc4f4fbbb613f2365412da64e5c8#rd
tags: [wechat]
---
## 背景

单位的云办公相关系统没有成熟的平滑发布方案，导致每一次发布都是直接发布，dll文件或配置文件的变更会引起站点的重启。

云办公系统的常驻用户有10000+，即使短短半分多钟，也会收到一堆投诉。基于此，我们梳理了一套平滑发布的方案。

## 实施方案

1、跟[nginx](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247522391&idx=1&sn=8eb46821e83b1845427abaf2081e16b3&chksm=e918fd4bde6f745d90a241e0f09c24f98d14afc93182c30dd103afe77d57a7a93a05928313a2&scene=21#wechat_redirect)代理服务器约定了一个健康检查的接口

2、通过接口返回的http状态码来让ngx是否分流用户请求（这个我们单位的技术部那边有标准的做法）

3、根据提供的这个服务健康检查的接口：[nginx](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247521386&idx=1&sn=1ac9dcb0b6306cebfa334f0952d9ae12&chksm=e918f176de6f7860c9c71555565968a8a6012d44f1a4691d6e33b4de1cae9206b3f0b3ba486f&scene=21#wechat_redirect)判断只要某个实例的接口返回5xx的状态码，即把该实例下线（[nginx](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247520574&idx=1&sn=a08f5fec0658cfa7f6e95d4a4f389f83&chksm=e918f422de6f7d34bd64b6ce6164cf88459963428a7ad14f148c13139fb56cd2a740a9d49a02&scene=21#wechat_redirect)不会把流量转发到该实例）

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_001.png)

## 发布流程

目的主要是为了发布的时候能够平滑发布，所以QA与开发人员在发布得时候按照如下步骤操作：

1、打开系统的[nginx](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247519147&idx=1&sn=dc9eb6f0944104e866cdd93223f1261d&chksm=e918eeb7de6f67a10eac232bd0858151abea83db191ab36d4085f77be7a8249646c5070ffc27&scene=21#wechat_redirect)列表管理页面：[/publish/ngxconfig]

2、下架某一个实例（假设系统集群有A、B、C个实例），比如A实例

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_002.png)

3、查看是否下架成功：这个就是我们跟[nginx](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247516174&idx=1&sn=c3a47548cdac175b746a7c14c57881bc&chksm=e918e512de6f6c04ca98b3395599aa210be5e9ced84349cc188cc883e75269c737553c3f06a4&scene=21#wechat_redirect)约定的健康检查接口，正常在线状态下是200的statu，切离线后，这个接口返回的是401的statu。

在线情况：

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_003.png)

离线情况：

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_004.png)

4、观察监控站点，直至该实例下的Req、Connnectiuon流量都消失

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_005.png)

5、在该实例下进行版本发布

6、打开Fidller，host到待发布的实例，然后判断是否发布成功（发布dll、配置文件时，IIS站点会短暂重启）

7、QA同学走查灰度的A实例服务器，保证它正常运行，如此循环，直到所有服务器都发布。

## 进一步AB测试的优化

平滑发布做完之后，确实给我带来很大的便利，不用每次发布都发公告，不重要的或者非功能性的内容发布了就是了。

但是用久了，客户量上去之后，又遇到一个问题，那就是每一次业务大变更，大型发布都是直接发布到生产，这样可能存在风险。设计师设计的功能，用户不一定完全接受，一旦上线新版本，收到一大堆的吐槽，都是用户呀，如果能在小范围人群内进行灰度试用，完成平稳的过度和使用反馈之后，优化后再上到生产会更好一点。

所以这边需要思考和设计一套统一的技术方案，未来无论云办公还是其他的业务系统，都能通过灰度发布在可指定的小范围内先进行体验和功能验证。

基于上面的平滑，我们在Nginx反向代理服务器上动心思，让nginx来帮我们做ABTesting的方案。

## 以下是我们尝试的几种方案

###### 1、Nginx反向代理：来路IP策略

流程图：

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_006.png)

步骤：

- 1、进入云办公系统，进入Nginx反代服务器
- 2、Nginx读取来路IP的AB名单
- 3、根据IP AB名单进行流量转发(名单A走特定实例，名单B走云办公原有集群实例)

```
server {
listen 80;
server_name officecloud.com;
access_log officecloud.com/logs main;
ip_list 192.168.254.4,192.168.254.170

set $group default;
if ($remote_addr in iplist) {
set $group ACluster;
}
location / { 
proxy_pass http://$group;
proxy_set_header Host $host;
proxy_set_header X-Real-IP $remote_addr;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
index index.html index.htm;
}
}
```

优缺点：

- 1、配置简单，原资源平台的灰度升级就是根据IP名单来划分设计升级的
- 2、外部计算机很多都是非固定IP，这个适合在公司内网实现，比如只是配置公司内网的IP。

###### 2、Nginx反向代理：$.Cookies策略

流程图：

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_007.png)

步骤

- 1、进入云办公系统，进入Nginx反代服务器
- 2、Nginx读取Http请求的Cokie的version信息（也可以是别的key）
- 3、根据Key的版本来进行流量转发(比如Version1.1走特定集群，Version1.0走通用集群实例)

```
server {
listen 80;
server_name officecloud.com;
access_log officecloud.com/logs main;
ip_list 192.168.254.4,192.168.254.170

set $group default;
if ($http_cookie ~* "version=V1.0"){
set default;
}
if ($http_cookie ~* "version=V1.1"){
set $group ACluster;
}

location / { 
proxy_pass http://$group;
proxy_set_header Host $host;
proxy_set_header X-Real-IP $remote_addr;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
index index.html index.htm;
}
}
```

优缺点：

- 1、配置简单，根据Nginx的 $COOKIE_version 属性来判断
- 2、相对稳定，对需要开放名单的用户，在Cookie头部加入特定的版本即可，应用只要少许的开发量
- 3、首次访问静态页面可能不会产生cookie

备注：这是团队内认为最好的Nginx代理方案，同理，User-Agent和Header都可以做此种类型的判断，但是Header需要侵入底层HttpRequest去业务添加，不建议。

###### 3、AB集群+业务代理方式

流程图：

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_008.png)

步骤：

- 1、进入云办公系统，两种方式进入系统，一种是登录页登录：~/login ，一种是default页面带uckey登录：~/default?usertoken=#usertoken#
- 2、登录的时候和usertoken传入的时候进去 路由代理模块,进行用户信息校验，根据不同的人员和部门(人员和部门配置归属AB名单)分流到两个不同的AB集群
- 3、根据转发跳到具体的实例集群域名下（可以配置AB集群拥有不同域名,更容易区分）

优缺点

- 1、与Nginx剥离，不用依赖公司的通用平台和技术部的实现
- 2、需要申请AB集群，AB集群拥有不同的域名。
- 3、如果是前后端分离情况下，需要保证静态站点和服务站点均申请AB集群
- 4、所有入口需要统一做代理，有一定的开发量

目前手上2个系统已经根据该方案实现了。

> *作者：翁智华**出处：cnblogs.com/wzh2010/p/13458723.html*

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_009.png)

![](031-基于 Nginx 实现灰度发布与 AB 测试/img_010.png)

[取代 VM ！是什么让 Docker 比 VM 或裸机更安全？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247522631&idx=1&sn=3e9477a75b1aa1e430de5b89e21fefd2&chksm=e918fc5bde6f754d40df04d65d15e4358c73b9dfd0fa54b2291d7d4165e2d5c58b136b40297c&scene=21#wechat_redirect)

[Win 11 正式版免费升级方法、最低系统要求公布](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247522630&idx=1&sn=fa0416f8ac8569b992cf23f9e5f2ca54&chksm=e918fc5ade6f754cf70f6aeb88ce9f1bbc90f8148a059e1faf3703c91ce58663a4424b111e15&scene=21#wechat_redirect)

[“我只警告一次，下次我会直接忽略你发的垃圾，懂？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247522607&idx=1&sn=1982eeb257011ff2fc6e282bac9368c7&chksm=e918fc33de6f7525799c59ddd385d09bc105b87cdc78ee32899072d05119d360da0f24be5e7f&scene=21#wechat_redirect)

```
有个程序员老公有多爽？？？雷军 22 年前写的代码 你见过吗?
程序员之天梯排行榜，你在哪一级？校招黑名单！建议收藏，求职避坑必备
终于搞懂了服务器为啥产生大量的TIME_WAIT！
