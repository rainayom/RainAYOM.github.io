---
title: "Linux 命令 su 和 sudo 的区别"
author: "民工哥技术之路"
date: 2021-10-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523399&idx=2&sn=0a9312db7cfebf131a8824155bd1b5f5&chksm=e918f95bde6f704dea721e505a78342db7b8ec9af2ea3c58ffd39ac35d4cb9da0b15dda453fa#rd
tags: [wechat]
---
**点击**关注**公众号，回复“****1024****”获取****2TB****学习资源！**

之前一直对 su 和 sudo 这两个命令犯迷糊，最近专门搜了这方面的资料，总算是把两者的关系以及用法搞清楚了，这篇文章来系统总结一下。

## 准备工作

因为本篇博客中涉及到用户切换，所以我需要提前准备好几个测试用户，方便后续切换。

Linux 中新建用户的命令是 useradd ，一般系统中这个命令对应的路径都在 PATH 环境变量里，如果直接输入 useradd 不管用的话，就用绝对路径名的方式：/usr/sbin/useradd 。

useradd 新建用户命令只有 root 用户才能执行，我们先从普通用户 ubuntu 切换到 root 用户（如何切换后文会介绍）：

```
ubuntu@VM-0-14-ubuntu:~$ su -
Password:                                    # 输入 root 用户登录密码
root@VM-0-14-ubuntu:~# useradd -m test_user     # 带上 -m 参数
root@VM-0-14-ubuntu:~# ls /home
test_user  ubuntu              # 可以看到 /home 目录下面有两个用户了
```

因为还没有给新建的用户 test_user 设置登录密码，这就导致我们无法从普通用户 ubuntu 切换到 test_user，所以接下来，我们需要用 root 来设置 test_user 的登录密码。需要用到 passwd 命令：

```
root@VM-0-14-ubuntu:~# passwd test_user
Enter new UNIX password:           # 输出 test_user 的密码
Retype new UNIX password:       
passwd: password updated successfully
root@VM-0-14-ubuntu:~#
```

接着我们输入 exit 退出 root 用户到 普通用户 ubuntu：

```
root@VM-0-14-ubuntu:~# exit
logout
ubuntu@VM-0-14-ubuntu:~$
```

可以看到，命令提示符前面已经由 root 变成 ubuntu，说明我们现在的身份是 ubuntu 用户。推荐：[120 个《 必知必会的 Linux 系统常用命令 》.PDF](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512706&idx=1&sn=1b08f117cf789992979dc63ca7e8a832&chksm=e918d79ede6f5e88544cc5b892c434b49c06d9a8181add6c62fa531dab01adf8091e1790ab34&scene=21#wechat_redirect)

## su 命令介绍及主要用法

首先需要解释下 su 代表什么意思。

之前一直以为 su是 super user，查阅资料之后才知道原来表示switch user。知道 su 是由什么缩写来的之后，那么它提供的功能就显而易见了，就是切换用户。

###### 参数

su 的一般使用方法是：

```
su  <user_name>
或者
su - <user_name>
```

两种方法只差了一个字符 -，会有比较大的差异：

- 如果加入了 - 参数，那么是一种 login-shell 的方式，意思是说切换到另一个用户 <user_name> 之后，当前的 shell 会加载 <user_name> 对应的环境变量和各种设置；
- 如果没有加入 - 参数，那么是一种 non-login-shell 的方式，意思是说我现在切换到了 <user_name>，但是当前的 shell 还是加载切换之前的那个用户的环境变量以及各种设置。

光解释会比较抽象，我们看一个例子就比较容易理解了。

我们首先从 ubuntu 用户以 non-login-shell 的方式切换到 root 用户，比较两种用户状态下环境变量中 PWD 的值（su 命令不跟任何 <user_name> ，默认切换到 root 用户）：

```
ubuntu@VM-0-14-ubuntu:~$ env | grep ubuntu
USER=ubuntu
PWD=/home/ubuntu                        # 是 /home/ubuntu
HOME=/home/ubuntu
# 省略......
ubuntu@VM-0-14-ubuntu:~$ su             # non-login-shell 方式
Password:                               # 输入 root 用户登录密码
root@VM-0-14-ubuntu:/home/ubuntu# env | grep ubuntu
PWD=/home/ubuntu                        # 可以发现还是 /home/ubuntu
root@VM-0-14-ubuntu:/home/ubuntu#
```

我们的确是切换到 root 用户了，但是 shell 环境中的变量并没有改变，还是用之前 ubuntu 用户的环境变量。

接着我们从 ubuntu 用户以 login-shell 的方式切换到 root 用户，同样比较两种用户转台下环境变量中 PWD 的值：

```
ubuntu@VM-0-14-ubuntu:~$ env | grep ubuntu
USER=ubuntu
PWD=/home/ubuntu                # 是 /home/ubuntu
HOME=/home/ubuntu
# 省略.......
ubuntu@VM-0-14-ubuntu:~$ su -    # 是 login-shell 方式
Password:
root@VM-0-14-ubuntu:~# env | grep root
USER=root
PWD=/root                        # 已经变成 /root 了
HOME=/root
MAIL=/var/mail/root
LOGNAME=root
root@VM-0-14-ubuntu:~#
```

可以看到用 login-shell 的方式切换用户的话，shell 中的环境变量也跟着改变了。

总结：具体使用哪种方式切换用户看个人需求：

- 如果不想因为切换到另一个用户导致自己在当前用户下的设置不可用，那么用 non-login-shell 的方式；
- 如果切换用户后，需要用到该用户的各种环境变量（不同用户的环境变量设置一般是不同的），那么使用 login-shell 的方式。

###### 切换到指定用户

前面已经介绍了，如果 su 命令后面不跟任何 <user_name>，那么默认是切换到 root 用户：

```
ubuntu@VM-0-14-ubuntu:~$ su -
Password:                     # root 用户的密码
root@VM-0-14-ubuntu:/home/ubuntu#
```

因为我们在 1. 准备工作 部分已经新建了一个 test_user 用户，并且我们也知道 test_user 用户的登录密码（root 用户设置的），我们就能从 ubuntu 用户切换到 test_user 用户：

```
ubuntu@VM-0-14-ubuntu:~$ su - test_user
Password:                 # test_user 用户的密码
$
```

###### -c 参数

前面的方法中，我们都是先切换到另一个用户（root 或者 test_user），在哪个用户的状态下执行命令，最后输入 exit 返回当前 ubuntu 用户。

还有一种方式是：不需要先切换用户再执行命令，可以直接在当前用户下，以另一个用户的方式执行命令，执行结束后就返回当前用户。这就得用到 -c 参数。

具体使用方法是：

```
su - -c "指令串"           # 以 root 的方式执行 "指令串"
```

我么看个例子：

```
ubuntu@VM-0-14-ubuntu:~$ cat /etc/shadow
cat: /etc/shadow: Permission denied     
# ubuntu 用户不能直接查看 /etc/shadow 文件内容

ubuntu@VM-0-14-ubuntu:~$ su - -c "tail -n 4 /etc/shadow"
Password:                      # 输入 root 用户密码
ubuntu:$1$fZKcWEDI$uwZ64uFvVbwpHTbCSgim0/:18352:0:99999:7:::
ntp:*:17752:0:99999:7:::
mysql:!:18376:0:99999:7:::
test_user:$6$.ZY1lj4m$ii0x9CG8h.JHlh6zKbfBXRuolJmIDBHAd5eqhvW7lbUQXTRS//89jcuTzRilKqRkP8YbYW4VPxmTVHWRLYNGS/:18406:0:99999:7:::
ubuntu@VM-0-14-ubuntu:~$     #执行完马上返回 ubuntu 用户而不是 root 用户
```

这种执行方式和后面要介绍的 sudo 很像，都是临时申请一下 root 用户的权限。但还是有差异，我们接着往后看。

## sudo 命令介绍及主要用法

首先还是解释下 sudo 命令是什么意思。

sudo 的英文全称是 super user do，即以超级用户（root 用户）的方式执行命令。这里的 sudo 和之前 su 表示的 switch user 是不同的，这点需要注意，很容易搞混。

我们先介绍 sudo 命令能做什么事情，然后说明为何能做到这些，以及如何做到这些。我们开始。

###### 主要用法

我们在 Linux 中经常会碰到 Permission denied 这种情况，比如以 ubuntu 用户的身份查看 /etc/shadow 的内容。因为这个文件的内容是只有 root 用户能查看的。

那如果我们想要查看怎么办呢？这时候就可以使用 sudo :

```
ubuntu@VM-0-14-ubuntu:~$ tail -n 3 /etc/shadow
tail: cannot open '/etc/shadow' for reading: Permission denied      # 没有权限
ubuntu@VM-0-14-ubuntu:~$ sudo !!                                    # 跟两个惊叹号
sudo tail -n 3 /etc/shadow
ntp:*:17752:0:99999:7:::
mysql:!:18376:0:99999:7:::
test_user:$6$.ZY1lj4m$ii0x9CG8h.JHlh6zKbfBXRuolJmIDBHAd5eqhvW7lbUQXTRS//89jcuTzRilKqRkP8YbYW4VPxmTVHWRLYNGS/:18406:0:99999:7:::
ubuntu@VM-0-14-ubuntu:~$
```

实例中，我们使用了 sudo !! 这个小技巧，表示重复上面输入的命令，只不过在命令最前面加上 sudo 。

因为我已经设置了 sudo 命令不需要输入密码，所以这里 sudo !! 就能直接输出内容。如果没有设置的话，需要输入当前这个用户的密码，例如本例中，我就应该输入 ubuntu 用户的登录密码。

两次相邻的 sudo 操作，如果间隔在 5min 之内，第二次输入 sudo 不需要重新输入密码；如果超过 5min，那么再输入 sudo 时，又需要输入密码。所以一个比较省事的方法是设置 sudo 操作不需要密码。后面介绍如何设置。

sudo 除了以 root 用户的权限执行命令外，还有其它几个用法，这里做简单介绍。

切换到 root 用户：

```
sudo su -
```

这种方式也能以 login-shell 的方式切换到 root 用户，但是它和 su - 方法是由区别的：

前者输入 sudo su - 后，需要提供当前用户的登录密码，也就是 ubuntu 用户的密码；后者输入 su - 后，需要提供 root 用户的登录密码。还有一个命令：

```
sudo -i
```

这个命令和 sudo su - 效果一致，也是切换到 root 用户，也是需要提供当前用户（ubuntu 用户）的登录密码。

我们现在切换到 test_user 用户，尝试显示 /etc/shadow 文件的内容：

```
ubuntu@VM-0-14-ubuntu:~$ su - test_user
Password:                                       # test_user 的密码
$ sudo cat /etc/shadow
[sudo] password for test_user:                  # test_user 的密码
test_user is not in the sudoers file.  This incident will be reported.
$
```

我们会看到倒数第二行中的错误提示信息，我们无法查看 /etc/shadow 的内容，这是为什么？为什么 ubuntu 可以使用 sudo 但是 test_user 不行呢？

这就涉及到 sudo 的工作原理了。

###### sudo 工作原理

一个用户能否使用 sudo 命令，取决于 /etc/sudoers 文件的设置。

从上一节中我们已经看到，ubuntu 用户可以正常使用 sudo ，但是 test_user 用户却无法使用，这是因为 /etc/sudoers 文件里没有配置 test_user。

/etc/sudoers 也是一个文本文件，但是因其有特定的语法，我们不要直接用 vim 或者 vi 来编辑它，需要用 visudo 这个命令。输入这个命令之后就能直接编辑 /etc/sudoers 这个文件了。

需要说明的是，只有 root 用户有权限使用 visudo 命令。

我们先来看下输入 visudo 命令后显示的内容。

输入（root 用户）：

```
root@VM-0-14-ubuntu:~# visudo
```

输出：

```
# User privilege specification
root    ALL=(ALL:ALL) ALL

# Members of the admin group may gain root privileges
%admin ALL=(ALL) ALL

# Allow members of group sudo to execute any command
%sudo   ALL=(ALL:ALL) ALL

# See sudoers(5) for more information on "#include" directives:

#includedir /etc/sudoers.d
ubuntu  ALL=(ALL:ALL) NOPASSWD: ALL
```

###### 解释下每一行的格式

```
第一个表示用户名，如 root 、ubuntu 等；
接下来等号左边的 ALL 表示允许从任何主机登录当前的用户账户；
等号右边的 ALL 表示：这一行行首对一个的用户可以切换到系统中任何一个其它用户；
行尾的 ALL 表示：当前行首的用户，能以 root 用户的身份下达什么命令，ALL 表示可以下达任何命令。
```

我们还注意到 ubuntu 对应的那一行有个 NOPASSWD 关键字，这就是表明 ubuntu 这个用户在请求 sudo 时不需要输入密码，到这里就解释了前面的问题。

同时我们注意到，这个文件里并没有 test_user 对应的行，这也就解释了为什么 test_user 无法使用 sudo 命令。

接下来，我们尝试将 test_user 添加到 /etc/sudoers 文件中，使 test_user 也能使用 sudo 命令。我们在最后一行添加：

```
test_user  ALL=(ALL:ALL)  ALL       # test_user 使用 sudo 需要提供 test_user 的密码
```

接下来我们再在 test_user 账户下执行 sudo ：

```
ubuntu@VM-0-14-ubuntu:~$ su - test_user
Password:
$ tail -n 3 /etc/shadow
tail: cannot open '/etc/shadow' for reading: Permission denied
$ sudo tail -n 3 /etc/shadow                   # 加上 sudo
ntp:*:17752:0:99999:7:::
mysql:!:18376:0:99999:7:::
test_user:$6$.ZY1lj4m$ii0x9CG8h.JHlh6zKbfBXRuolJmIDBHAd5eqhvW7lbUQXTRS//89jcuTzRilKqRkP8YbYW4VPxmTVHWRLYNGS/:18406:0:99999:7:::
$
```

可以看到，现在已经可以使用 sudo 了。

###### 思考

我们已经看到了，如果一个用户在 /etc/sudoers 文件中，那么它就具有 sudo 权限，就能通过 sudo su - 或者 sudo -i 等命令切换到 root 用户了，那这时这个用户就变成 root 用户了，那这不对系统造成很大的威胁吗？

实际上的确是这样的。所以如果在编辑 /etc/sudoers 文件赋予某种用户 sudo 权限时，必须要确定该用户是可信任的，不会对系统造成恶意破坏，否则将所有 root 权限都赋予该用户将会有非常大的危险。

当然，root 用户也可以编辑 /etc/sudoers 使用户只具备一部分权限，即只能执行一小部分命令。

## 二者的差异对比

我们已经看到：

- 使用 su - ，提供 root 账户的密码，可以切换到 root 用户；
- 使用 sudo su - ，提供当前用户的密码，也可以切换到 root 用户
- 两种方式的差异也显而易见：如果我们的 Linux 系统有很多用户需要使用的话，前者要求所有用户都知道 root 用户的密码，这显然是非常危险的；后者是不需要暴露 root 账户密码的，用户只需要输入自己的账户密码就可以，而且哪些用户可以切换到 root，这完全是受 root 控制的（root 通过设置 /etc/sudoers 实现的），这样系统就安全很多了。

一般都是推荐使用sudo方式。

你学会了吗？有帮助的话可以点个在看、转发朋友圈支持一下。

来源：https://tanjuntao.github.io/

![](assets/img_001.png)

![](assets/img_002.png)

[成功恢复 Linux 系统中已删除的文件](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523383&idx=1&sn=6dcc27b247e76a58c5f8985a5c71201d&chksm=e918f92bde6f703dcd70a2391bc0aea43fcb398bbf235bf9367de2a7fd1d08e8a2db0b182d0b&scene=21#wechat_redirect)

[Win11被Linux社区炮轰！背叛了用户、不要安装](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523315&idx=1&sn=d46d57f604fc3ff374166ed10147e3ef&chksm=e918feefde6f77f9bcb0796cdb2578026739f31959664adfea9f03f9fa163aefddf7e8e3ef78&scene=21#wechat_redirect)

[雷军做程序员时写的博客，很强大！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523314&idx=1&sn=9067d3360a1acb2296a0cb5b102071c6&chksm=e918feeede6f77f83bdd87fc847c9ad25cc17e88fd480c60e649ef28ec8007470b9793244df9&scene=21#wechat_redirect)

[Nginx+keepalived高可用，防盗链及动静分离配置](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523267&idx=1&sn=50e4836e12fdb9f309df33aff41f6e6e&chksm=e918fedfde6f77c937000427a2fd7cb2167515e3c36c986dd8394ae4e16d4b1c01ab1388b5ae&scene=21#wechat_redirect)

[一入职，就遇上服务器变矿机！差点滚蛋...](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523206&idx=1&sn=c973b383ad48a1aa01a6d65538c16454&chksm=e918fe9ade6f778c5d5b560a0be3235330488b2b7e85b6f7051b553421f4a970975ee1c6efa9&scene=21#wechat_redirect)

[Prometheus+Grafana 打造高逼格监控平台！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523149&idx=1&sn=6a89558f2dce60057b5f5c8ca77a2a9a&chksm=e918fe51de6f7747e9e2aa4c941253a1d7f1adae30f467362a59bed14a26fc8dff9a9f4af1ae&scene=21#wechat_redirect)

[手把手教你实现一个抽奖系统（Java版）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523383&idx=2&sn=8f51ef6993f9af9d03dab4233412ea2d&chksm=e918f92bde6f703d29eb9a86ecf7c3435cac9f3aa124f1d5f14e96edbdb2b2a76f55e2341d8b&scene=21#wechat_redirect)

[还在直接用 JWT 做鉴权？JJWT 真香](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247523371&idx=2&sn=11c7a717bdf7a6e9b3e17485b7cba1fe&chksm=e918f937de6f7021ef1b993866d3a3996dd2cc34a52b6ebb38095e1bd6130e5a3e00b6fd800a&scene=21#wechat_redirect)

![](assets/img_003.png)

![](assets/img_004.gif)
