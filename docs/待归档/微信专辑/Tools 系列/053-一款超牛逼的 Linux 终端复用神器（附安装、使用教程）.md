---
title: "一款超牛逼的 Linux 终端复用神器（附安装、使用教程）"
author: "民工哥技术之路"
date: 2020-11-17
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247503203&idx=1&sn=97c2451998647305b37b014a2823dc87&chksm=e918a87fde6f2169172d40bf1b8cfc3cca18b96799dc169fba566353e423f91a6ddd116ef15f#rd
tags: [wechat]
---
## Tmux简介

Tmux是一个优秀的终端复用软件，类似GNU Screen，但来自于OpenBSD，采用BSD授权。使用它最直观的好处就是，通过一个终端登录远程主机并运行tmux后，在其中可以开启多个控制台而无需再“浪费”多余的终端来连接这台远程主机。是BSD实现的Screen替代品，相对于Screen，它更加先进：支持屏幕切分，而且具备丰富的命令行参数，使其可以灵活、动态的进行各种布局和操作。

Tmux 可用于在一个终端窗口中运行多个终端会话。不仅如此，还可以通过 Tmux 使终端会话运行于后台或是按需接入、断开会话，这个功能非常实用。

## Tmux的使用场景

- 1）可以某个程序在执行时一直是输出状态，需要结合nohup、&来放在后台执行，并且ctrl+c结束。这时可以打开一个Tmux窗口，在该窗口里执行这个程序，用来保证该程序一直在执行中，只要Tmux这个窗口不关闭
- 2）公司需要备份数据库时，数据量巨大，备份两三天弄不完，这时不小心关闭了终端窗口或误操作就前功尽弃了，使用Tmux会话运行命令或任务，就不用担心这些问题。
- 3）下班后，你需要断开ssh或关闭电脑，将运行的命令或任务放置后台运行。
- 4）关闭终端,再次打开时原终端里面的任务进程依然不会中断

## Tmux功能：

- 提供了强劲的、易于使用的命令行界面。
- 可横向和纵向分割窗口。
- 窗格可以自由移动和调整大小，或直接利用四个预设布局之一。
- 支持 UTF-8 编码及 256 色终端。
- 可在多个缓冲区进行复制和粘贴。
- 可通过交互式菜单来选择窗口、会话及客户端。
- 支持跨窗口搜索。
- 支持自动及手动锁定窗口。

## Tmux安装

ubuntu版本下直接apt-get安装

```
# sudo apt-get install tmux
```

centos7版本下直接yum安装

```
# yum install -y tmux
```

Centos6 编译安装
tmux官网下载地址：http://tmux.github.io/

```
# yum install libevent libevent-devel ncurses-devel
# tar -zvxf tmux-2.3.tar.gz                      (提前下载：wget https://github.com/tmux/tmux/releases/download/2.3/tmux-2.3.tar.gz)
# cd tmux-2.3
# ./configure
# make && make install
```

1）make编译tmux时，可能出现的错误

```
control.c: In function ‘control_callback’:
control.c:63: warning: implicit declaration of function ‘evbuffer_readln’
control.c:63: error: ‘EVBUFFER_EOL_LF’ undeclared (first use in this function)
control.c:63: error: (Each undeclared identifier is reported only once
control.c:63: error: for each function it appears in.)
control.c:63: warning: assignment makes pointer from integer without a cast
make: *** [control.o] Error 1
```

原因：使用的libevent的版本太低造成的，tmux1.8要求libevent>= 2.0.10-stable

解决办法：

```
# yum remove libevent libevent-devel      //先卸载yum安装的libevent
# rpm -qa|grep libevent          //确保已经卸载
```

到http://libevent.org/里面下载最新版的libevent

```
# tar -zvxf libevent-2.0.21-stable.tar.gz      (提前下载：wget https://cloud.github.com/downloads/libevent/libevent/libevent-2.0.21-stable.tar.gz)
# cd libevent-2.0.21-stable
# ./configure
# make && make install
# ll /usr/local/lib/libevent.so
```

然后再接着make编译tmux就顺利通过了~~

2）运行tmux可能出现的错误：

```
tmux: error while loading shared libraries: libevent-2.0.so.5: cannot open shared object file: No such file or directory
```

解决办法：建立相应的软链接

```
32bit系统
# ln -s /usr/local/lib/libevent-2.0.so.5 /usr/lib/libevent-2.0.so.5
64bit系统
# ln -s /usr/local/lib/libevent-2.0.so.5 /usr/lib64/libevent-2.0.so.5
```

在Mac OS中安装

安装 Homebrew

```
$ ruby -e "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/master/install)"
```

安装tmux

```
$ brew install tmux
```

## Tmux的使用

安装完成后输入命令tmux即可打开软件，界面十分简单，类似一个下方带有状态栏的终端控制台；但根据tmux的定义，在开启了tmux服务器后，会首先创建一个会话，而这个会话则会首先创建一个窗口，其中仅包含一个面板；也就是说，这里看到的所谓终端控制台应该称作tmux的一个面板，虽然其使用方法与终端控制台完全相同。

```
# tmux               //直接进入面板，如下使用效果：
```

![](053-一款超牛逼的 Linux 终端复用神器（附安装、使用教程）/img_002.png)

Tmux的快捷键使用说明：![](053-一款超牛逼的 Linux 终端复用神器（附安装、使用教程）/img_003.png)![](053-一款超牛逼的 Linux 终端复用神器（附安装、使用教程）/img_004.png)![](053-一款超牛逼的 Linux 终端复用神器（附安装、使用教程）/img_005.png)

需要注意:进入tmux面板后，一定要先按ctrl+b，然后松开，再按其他的组合键才生效。

###### 常用到的几个组合键：

```
ctrl+b ?            显示快捷键帮助
ctrl+b 空格键       采用下一个内置布局，这个很有意思，在多屏时，用这个就会将多有屏幕竖着展示
ctrl+b !            把当前窗口变为新窗口
ctrl+b  "           模向分隔窗口
ctrl+b %            纵向分隔窗口
ctrl+b q            显示分隔窗口的编号
ctrl+b o            跳到下一个分隔窗口。多屏之间的切换
ctrl+b 上下键      上一个及下一个分隔窗口
ctrl+b C-方向键    调整分隔窗口大小
ctrl+b &           确认后退出当前tmux
ctrl+b [           复制模式，即将当前屏幕移到上一个的位置上，其他所有窗口都向前移动一个。
ctrl+b c           创建新窗口
ctrl+b n           选择下一个窗口
ctrl+b l           最后使用的窗口
ctrl+b p           选择前一个窗口
ctrl+b w           以菜单方式显示及选择窗口
ctrl+b s           以菜单方式显示和选择会话。这个常用到，可以选择进入哪个tmux
ctrl+b t           显示时钟。然后按enter键后就会恢复到shell终端状态
ctrl+b d           脱离当前会话；这样可以暂时返回Shell界面，输入tmux attach能够重新进入之前的会话
```

## tmux的常规运维命令

新建会话，比如新创建一个会话以"ccc"命名

```
[root@Centos6 ~]# tmux new -s ccc
```

加上参数-d，表示在后台新建会话

```
root@bobo:~# tmux new -s shibo -d
root@bobo:~# tmux ls
shibo: 1 windows (created Tue Oct  2 19:22:32 2018) [135x35]
```

查看创建得所有会话

```
[root@Centos6 ~]# tmux ls
0: 1 windows (created Wed Aug 30 17:58:20 2017) [112x22](attached)    #这里的attached表示该会话是当前会话
aaa: 2 windows (created Wed Aug 30 16:54:33 2017) [112x22]
ccc: 1 windows (created Wed Aug 30 17:01:05 2017) [112x22]
```

登录一个已知会话。即从终端环境进入会话。第一个参数a也可以写成attach。后面的aaa是会话名称。

```
[root@Centos6 ~]# tmux a -t aaa 
```

退出会话不是关闭：

- 登到某一个会话后，依次按键ctrl-b + d，这样就会退化该会话，但不会关闭会话。
- 如果直接ctrl + d，就会在退出会话的通话也关闭了该会话！关闭会话（销毁会话）

```
[root@Centos6 ~]# tmux ls
aaa: 2 windows (created Wed Aug 30 16:54:33 2017) [112x22]
bbb: 1 windows (created Wed Aug 30 19:02:09 2017) [112x22]
   
[root@Centos6 ~]# tmux kill -session -t bbb
   
[root@Centos6 ~]# tmux ls
aaa: 2 windows (created Wed Aug 30 16:54:33 2017) [112x22]
```

重命名会话

```
[root@Centos6 ~]# tmux ls  
wangshibo: 1 windows (created Sun Sep 30 10:17:00 2018) [136x29] (attached)
  
[root@Centos6 ~]# tmux rename -t wangshibo kevin
  
[root@Centos6 ~]# tmux ls
kevin: 1 windows (created Sun Sep 30 10:17:00 2018) [136x29] (attached)
```

## tmux的远程批量操作的shell脚本

在使用SSH或telnet远程连接服务器时，可能都遇到为一些长时间运行的任务而头疼，比如系统备份、ftp 传输等等。通常情况下我们都是为每一个这样的任务开一个远程终端窗口，因为他们执行的时间太长了。必须等待它执行完毕，在此期间可不能关掉窗口或者断开连接，否则这个任务就会被杀掉，一切半途而废了。也许nohup命令可以达到这个目的，如果程序的标准输出/标准错误是终端， nohup默认将其重定向到nohup.out文件。值得注意的是nohup命令只是使得程序忽略SIGHUP信号，还需要使用标记&把它放在后台运行。

```
nohup <command> [argument…] &
```

虽然nohup很容易使用，但还是比较“简陋”的，对于简单的命令能够应付过来，对于复杂交互的程序就麻烦了。

使用tmux打开一个终端窗口，可以在窗口里执行一个长时间运行的交互式命令操作，令其一直在后台跑着，并且在按键ctrl-b-d后，可以无感知的退出窗口，而退出后窗口不会关闭，即窗口里执行的交互命令也不会结束。这比起传统的"nohup commang & （然后按ctrl+c）"的方式要还用很多。

如何在linux终端里创建一个tmux窗口的同时直接在窗口终端里执行命令呢？这就需要用到tmux send -t session_name "command" ENTER！！！

示例一

```
root@bobo:~# tmux new -d -s kevin_session && tmux send -t kevin_session '/usr/local/bin/main' ENTER && tmux attach -t kevin_session
[detached (from session kevin_session)]
   
root@bobo:~# tmux ls
kevin_session: 1 windows (created Tue Oct  2 19:38:36 2018) [135x34]
```

上面的命令可以拆分为下面三个：

```
root@bobo:~# tmux new -d -s kevin_session
root@bobo:~# tmux send -t kevin_session '/usr/local/bin/main' ENTER
root@bobo:~# tmux attach -t kevin_session
```

解释说明：上面涉及到三个命令

- 第一个表示：在后台创建一个窗口，名为kevin_session
- 第二个表示：创建窗口的同时在终端里执行命令'/usr/local/bin/main'，这里用单引号或双引号都可以。
- 第三个表示：进入到刚才创建的窗口kevin_session里面去

示例二

在创建窗口的同时，可以同时在窗口终端里连续执行两个或多个命令

```
root@bobo:~# su - kevin -c "tmux new -d -s haha && tmux send -t haha 'ifconfig' ENTER && tmux send -t haha 'hostname' ENTER"
kevin_session: 1 windows (created Tue Oct  2 19:38:36 2018) [135x34]
root@bobo:~# su - kevin
kevin@bobo:~$ tmux ls
haha: 1 windows (created Tue Oct  2 19:48:12 2018) [135x34]
kevin@bobo:~$ tmux a -t haha
```

如下一个实例：

在远程进行tmux的批量关闭和批量开启的shell脚本操作

1)批量关闭/opt/ip.list文件里ip所在机器的main二进制进程（这个main进程是在tmux执行的，一直交互执行的那种）

```
[root@shell002 ~]# vim /opt/script/6_main_stop.sh
#!/bin/bash
for i in $(cat /opt/ip.list)
do
ssh -p22 root@$i 'ps -ef|grep main|grep -v grep|awk -F " " "{print $2}"|xargs kill -9 >/dev/null 2>&1'
done
```

2）批量开启/opt/ip/list文件里ip所在机器的tmux窗口里的main二进制进程（即先关闭tmux，再创建tmux窗口以及在里面执行main进程）

```
[root@shell002 ~]# vim /opt/script/7_main_start.sh
#!/bin/bash
for i in $(cat /opt/ip.list)
do
ssh -p22 root@$i 'ps -ef|grep tmux|grep -v grep|awk -F " " "{print $2}"|xargs kill -9 >/dev/null 2>&1'
ssh -p22 root@$i 'tmux new -d -s kevin_session && tmux send -t kevin_session '/usr/local/bin/main' ENTER'
done
```

是不是觉得很不错？？动动手点**在看**与**转发朋友圈**分享支持一下吧！！

> *来源：https://www.cnblogs.com/kevingrace/p/6496899.html*

![](053-一款超牛逼的 Linux 终端复用神器（附安装、使用教程）/img_006.jpeg)

![](053-一款超牛逼的 Linux 终端复用神器（附安装、使用教程）/img_007.jpeg)

![](053-一款超牛逼的 Linux 终端复用神器（附安装、使用教程）/img_008.jpeg)

![](053-一款超牛逼的 Linux 终端复用神器（附安装、使用教程）/img_009.jpeg)

[11月全国程序员平均工资出炉，网友：我丢了同行的脸~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247503009&idx=1&sn=256d70db2a442f2310f5501c110513fc&chksm=e918a9bdde6f20ab9af61d323c9c16002c60ac70d5f2a0c0dc15cdc300eb5678aa84435ab649&scene=21#wechat_redirect)

[阿里突遭断网断电！双 11 最惊险一幕刚刚曝光](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247502964&idx=1&sn=c69a306a54989b57fd69c00a23d8f31e&chksm=e918a968de6f207e6a475b2a214f725fe033aea866c88b951935835a331179481d02804baf9b&scene=21#wechat_redirect)

[写给 35 岁的自己！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247502951&idx=1&sn=8fbbc73a42ee9d3dc2e201e517f95139&chksm=e918a97bde6f206d3cea82237be7693cc400b16442a82f2f0871daca3c7e4b12b2b787e9e1f7&scene=21#wechat_redirect)

[5 款顶级 Kubernetes 日志监控工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247502908&idx=1&sn=8152c23ebf9f7f39285a1045012fe2ce&chksm=e918a920de6f20363325550f727d9e4be6570e302035175a0bc1c56972e75636dad1a9563b00&scene=21#wechat_redirect)

[Linux 或 Windows上实现端口映射](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247503147&idx=2&sn=f861397be37577011630734d5a890069&chksm=e918a837de6f2121eed0beaf0d8678ce284765a4e77c8e293f1e19c0a037a76c302a1c8a17c8&scene=21#wechat_redirect)

[肝货！Nginx 高性能优化配置实战总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247502884&idx=1&sn=fd270a85e3e4613052eefb82144209ac&chksm=e918a938de6f202ee96a7b950bbcdcca6a66d0fd8229af8a72cdef2ddecb265816c930d3d31a&scene=21#wechat_redirect)

[Linux Shell 中 ()、(())、[]、[[]]、{} 的作用](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247503009&idx=2&sn=6d3caafaae6807fd7b4cc0f330acd713&chksm=e918a9bdde6f20ab93883e315938916387ffa1ba315deda523795373c629ed2dde8811362563&scene=21#wechat_redirect)
