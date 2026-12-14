---
title: "玩转企业常见应用与服务系列（十二）：HTTP 压力测试工具 wrk 详解"
author: "民工哥技术之路"
date: 2023-11-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546724&idx=2&sn=edcd6dbab815684c7346b0a1c8a84947&chksm=e9185278de6fdb6e6683767bd78a95554b4f3125706b25fca03ff0c2bc2aa95ccd5fe4f5e050#rd
tags: [wechat]
---
前面介绍了企业常用服务 [NFS](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546196&idx=2&sn=eac4b43fe3b8c438c876ec6bc1437645&chksm=e9185048de6fd95eb5f864cd742de9d5f53b5e0aaa273b1cf8d0d170a81b0f5efd5afc2e932e&scene=21#wechat_redirect)、[FTP](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546250&idx=2&sn=ceddc712e4d7f84a130bb03e70bee808&chksm=e9185096de6fd9807f8893e9374267bdbbefdd54148429c286df30ecca1b28f3f9a5260dceb6&scene=21#wechat_redirect) 、[DHCP](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546273&idx=2&sn=5c85d390f5223d164a9bc90584870e5e&chksm=e91850bdde6fd9ab696a0da72c507c574eaccf5cb07cb7fbf0984d4bf5fd5bb49e3cfbd6f5e4&scene=21#wechat_redirect) 、[DNS](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546349&idx=2&sn=241710c6c0717111a7ff82a3e8c0085b&chksm=e91850f1de6fd9e7ba438b130f7478c8bb0225f1e6af8a4468f232419e691c231055fe3c8cf5&scene=21#wechat_redirect)、[Samba](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546382&idx=2&sn=54048ce83724cc61d9d990404b0e272c&chksm=e9185312de6fda047aa58a82ce58c463346a90d7bf7193bb072f7f4820e1530299552aa92a69&scene=21#wechat_redirect) 、[lsyncd](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546404&idx=2&sn=204a7642fe9cffa3f14721e408507c28&chksm=e9185338de6fda2e911fcb4fe51567c0b26b7bb7251845ea389435cef287d013e8a8aacbeba2&scene=21#wechat_redirect) 、[Postfix](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546537&idx=2&sn=8a24885f70bf6006711ab361d09e3f2f&chksm=e91853b5de6fdaa341f44339d601e3a59f036449377a2d71b948c366bc15ba888396a5199300&scene=21#wechat_redirect) 、[Squid](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546631&idx=2&sn=2b8ff1d9b4d5bf63e315fa73bff4e864&chksm=e918521bde6fdb0d7e63f83fe0b927830ca7b53c3d722b5bbb98e5e3b8f778a993d9165de234&scene=21#wechat_redirect) 、[Varnish](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546656&idx=2&sn=a67b729045e6bbc99bcf92e07ac377ea&chksm=e918523cde6fdb2ab709ed162e34e3d679a96d4c8a2248e8da84f15623d68bcebbdce71b0db4&scene=21#wechat_redirect) 、[expect](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546674&idx=2&sn=f3cf7ea6cb5d734fc6fdb06f49eab540&chksm=e918522ede6fdb38d68b556195ebac9df92bcfb84b1ee54dd6e6a4ee1719f93a3a5f4733812a&scene=21#wechat_redirect) 、[Supervisor](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247546703&idx=2&sn=b526bcbf3e01743a7d1be1b273fa22a3&chksm=e9185253de6fdb45c275d8ed7856714719a16838717602cf96cefe726455a235e006a08b2b49&scene=21#wechat_redirect)相关的知识点，今天我将详细的为大家介绍压测工具 wrk相关知识，希望大家能够从中收获多多！如有帮助，请点在看、转发朋友圈支持一波！！！

一个 HTTP 压力测试工具 wrk，非常容易上手和使用。wrk 使用非常简单，对应的命令行参数也不多，但是足够自己简单压测一些 http 服务了。官方下载地址为 https://github.com/wg/wrk。![](012-玩转企业常见应用与服务系列（十二）：HTTP 压力测试工具 wrk 详解/img_001.png)

## 工具安装

安装很简单

需要自己把源码下载下来，自行编译。

```
# 源代码编译安装
$ git clone --depth=1 https://github.com/wg/wrk
$ cd wrk
$ make
```

编译完成之后，会在当前目录下生成一个 `wrk` 的可执行文件。为方便以后使用，可以将其复制到系统 `path` 路径中。

```
# 复制二进制文件到对应的PATH目录下面
$ cp wrk /usr/local/bin/
```

当然你为了方便的话，也是可以从操作系统提供的源进行安装的，一样方便。

```
# Mac
$ brew install wrk
```

```
# Ubuntu的话需要先安装luajit工具
$ sudo apt-get install build-essential libssl-dev git
$ git clone http://luajit.org/git/luajit-2.0.git
$ cd luajit
$ make && sudo make install

# 然后用源码安装wrk工具
$ git clone https://github.com/wg/wrk.git
$ cd wrk
```

## 使用说明

使用也很简单

使用 `wrk` 命令会提示以下使用方式，看看就明白了。

```
$ ./wrk: invalid option -- 'h'
Usage: wrk <options> <url>
Options:
    -c, --connections <N>  Connections to keep open(连接数)
    -d, --duration    <T>  Duration of test(持续时间)
    -t, --threads     <N>  Number of threads to use(线程数)

    -s, --script      <S>  Load Lua script file(制定lua脚本)
    -H, --header      <H>  Add header to request(添加请求头)
    --latency              Print latency statistics(打印延迟分布信息)
    --timeout         <T>  Socket/request timeout(设置请求超时)
    -v, --version          Print version details(打印版本信息)

<N> 表示数字参数，支持国际单位 (1k, 1M, 1G)
<T> 表示时间参数，支持国际单位 (2s, 2m, 2h)
```

## 案例演示

案例依旧很简单

我们对于百度进行测试，看看效果。

```
# 启用100个连接，每个线程并发30个测试线程，压测3分钟
$ wrk -c100 -t30 -d3m --latency http://baidu.com
Running 3m test @ http://baidu.com (压测时间3分钟)
  30 threads and 100 connections (共30个测试线程，100个连接)
  Thread Stats   Avg      Stdev     Max   +/- Stdev
             (平均值)    (标准差) (最大值)   (正负一个标准差所占比例)
    Latency   116.04ms   97.56ms   1.81s    58.20% (延迟)[主要关注]
    Req/Sec     9.48      8.80   310.00     90.34% (每秒处理中的请求数)[主要关注]
  Latency Distribution (延迟分布)[主要关注]
   50%    0.00us
   75%    0.00us
   90%    0.00us
   99%    0.00us
  158766 requests in 3.00m, 65.86MB read
  (再3分钟之内共处理完成了158766个请求，读取了65.86MB数据)
  Socket errors: connect 0, read 0, write 0, timeout 2
  (Socket错误数统计，0个连接错误，0个读取错误，0个写入错误，2个超时)[主要关注]
Requests/sec:    881.54   (平均每秒262.22个请求)[主要关注]
Transfer/sec:    374.44KB (平均每秒读取数据554.27KB)
```

## 扩展功能

#### 使用 Lua 脚本个性化 wrk 压测

###### 使用扩展功能

`wrk` 有个更牛叉的特性就是支持自定义的 `Lua` 脚本，像往常的压力测试工具，我们只是发起固定的请求，请求体是无法改变的。但是 `wrk` 的 `Lua` 脚本不仅是可以做鉴权签名，可以改变请求体，模拟延迟，通过请求的返回值做些收尾`wrk` 支持在三个阶段(即 wrk 的生命周期)对压测进行个性化分别是启动阶段、运行阶段和结束阶段。每个测试线程，都拥有独立的 `Lua` 运行环境。

```
# 使用Lua脚本的请求方式
wrk -t1 -c100 -d10s -s post_test.lua --latency http://test.com
```

###### wrk 的生命周期

`wrk` 可以在 `Lua` 脚本里添加下面的 `Hook` 函数，你可以想象成生命周期，每个生命周期做的事情都不一样，但是生命周期是有时间顺序的，而我们常用一般是 `request` 和 `delay` 周期。

```
# setup
函数在目标域名或IP地址已经解析完，并且所有thread已经生成
但还没有开始时被调用时，每个线程执行一次这个函数，进行初始化
可以通过thread:get(name)/thread:set(name, value)来设置线程级别的变量

# init
每次请求发送之前被调用，可以接受wrk命令行的额外参数

# delay
这个函数返回一个数值，在这次请求执行完以后延迟多长时间执行下一个请求
可以对应 thinking time 的场景，做请求访问间隔的设定，防止请求被禁用

# request
通过这个函数可以每次请求之前修改本次请求体和Header属性，返回一个字符串
这个函数要慎用其会影响测试端性能，我们可以在这里写一些要压力测试的逻辑

# response
每次请求返回以后被调用，可以根据响应内容做特殊处理，比如遇到特殊响应停止执行测试，或输出到控制台等等。
```

```
# delay.lua
# 实现的是每个请求前会有随机的延迟
-- example script that demonstrates adding a random
-- 10-50ms delay before each request

function delay()
   return math.random(10, 50)
end
```

###### POST 请求脚本

```
# post.lua
-- example HTTP POST script which demonstrates setting the
-- HTTP method, body, and adding a header

wrk.method = "POST"
wrk.body = "foo=bar&baz=quux"
wrk.headers["Content-Type"] = "application/x-www-form-urlencoded"

# 调用方式
$ ./wrk -t4 -c100 -d30s -T30s --script=post.lua --latency http://www.douban.com
```

```
# post.lua
-- wrk 全局变量，改动之后会影响所有的请求
wrk = {
    scheme  = "http",
    host    = "localhost",
    port    = nil,
    method  = "GET",
    path    = "/",
    headers = {},
    body    = nil,
    thread  = <userdata>,
}

# 调用方式
$ ./wrk -t1 -c10 -d20s -s post.lua --latency http://www.douban.com
```

```
# post.lua - json
-- wrk 全局变量，改动之后会影响所有的请求
wrk = {
    scheme  = "http",
    host    = "localhost",
    port    = nil,
    method  = "GET",
    path    = "/",
    headers = {},
    body    = nil,
    thread  = <userdata>,
}

# 调用方式
$ ./wrk -t1 -c10 -d20s -s post.lua --latency http://www.douban.com
```

###### 上传文件

```
# 实现上传文件测试与json类似
# 同样是设置wrk.body和wrk.headers的值, 只是body较麻烦一些
wrk.method = "POST"
wrk.headers["Content-Type"] = "multipart/form-data;boundary=------WebKitFormBoundaryX3bY6PBMcxB1vCan"

file = io.open("path/to/fake.jpg", "rb")

-- 拼装form-data
form = "------WebKitFormBoundaryX3bY6PBMcxB1vCan\r\n"
form = form .. "Content-Disposition: form-data; name="file"; filename="fake.jpg"\r\n"
form = form .. "Content-Type: image/jpeg\r\n\r\n"
form = form .. file:read("*a")
form = form .. "\r\n------WebKitFormBoundaryX3bY6PBMcxB1vCan--"

wrk.body  = form
```

## 常见问题

基本没有什么大问题

如果我们执行命令的时候，设置 `-c` 参数太大的话，可能导致出现 `Too many open files` 的情况。可以通过查看一下系统的配置，调整下配置或者测试的连接数量。

```
# 设置最大打开文件数量
$ cat /proc/sys/fs/file-max
```

> *作者:Escape**链接:https://escapelife.site/posts/4b014d0b.html*
