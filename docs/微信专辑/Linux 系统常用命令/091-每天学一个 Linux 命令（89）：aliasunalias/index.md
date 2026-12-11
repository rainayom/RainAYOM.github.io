---
title: "每天学一个 Linux 命令（89）：alias/unalias"
author: "民工哥技术之路"
date: 2021-03-28
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=8&sn=7a6ef856e67f8a1877855823ce21cb5b&chksm=e918cfbcde6f46aa46c054bf5a3b6897199ef56540672a04785d5b71919d01d4ff954f0a93a5#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

## 命令简介

alias 命令用来设置指令的别名。

unalias 命令是一个 shell 命令，可从定义的别名列表中删除每个名称，主要用于删除一个或多个别名 、删除全部已定义的别名。

## 语法格式

```
alias [OPTIONS]
```

```
unalias  [OPTIONS] name [name ...]
#指定要删除的一个或多个已定义的别名。
```

## 选项说明

alias 选项

```
-p  #打印已经设置的命令别名
```

unalias 选项

```
-a  #删除全部已定义的别名
```

## 应用举例

查看系统当前设置的别名列表

```
[root@centos7 ~]# alias
alias cp='cp -i '
alias egrep='egrep --color=auto'
alias fgrep='fgrep --color=auto'
alias grep='grep --color=auto'
alias l.='ls -d .* --color=auto'
alias ll='ls -l --color=auto'
alias ls='ls --color=auto'
alias mv='mv -i '
alias rm='rm -i '
alias which='alias | /usr/bin/which --tty-only --read-alias --show-dot --show-tilde'
```

设置与删除别名

```
[root@centos7 ~]# alias df='df -h '
[root@centos7 ~]# df
Filesystem               Size  Used Avail Use% Mounted on
devtmpfs                 475M     0  475M   0% /dev
tmpfs                    487M     0  487M   0% /dev/shm
tmpfs                    487M  7.7M  479M   2% /run
tmpfs                    487M     0  487M   0% /sys/fs/cgroup
/dev/mapper/centos-root   17G  2.0G   16G  12% /
/dev/sda1               1014M  167M  848M  17% /boot
tmpfs                     98M     0   98M   0% /run/user/0
[root@centos7 ~]# unalias df
[root@centos7 ~]# df
Filesystem              1K-blocks    Used Available Use% Mounted on
devtmpfs                   486068       0    486068   0% /dev
tmpfs                      497840       0    497840   0% /dev/shm
tmpfs                      497840    7788    490052   2% /run
tmpfs                      497840       0    497840   0% /sys/fs/cgroup
/dev/mapper/centos-root  17811456 2009976  15801480  12% /
/dev/sda1                 1038336  170064    868272  17% /boot
tmpfs                       99572       0     99572   0% /run/user/0
```

![](assets/img_001.jpeg)

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

[2020 国内互联网公司薪酬、加班排名出炉！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=1&sn=8bbe3be7e87ce5999deb1ff8f7be325f&chksm=e918cc02de6f4514da91ccd76c382b7a067d8c0e67c2d07809b5bf7bc0d43b4c9aa5ec8c1d9d&scene=21#wechat_redirect)

[Docker部署Prometheus+Grafana监控系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510238&idx=2&sn=12c1f7de62a3d77e8f37be1800c403ac&chksm=e918cdc2de6f44d45dbd1cfdcb27487666c68df16af953f76cbad134370f4b63695c542d779a&scene=21#wechat_redirect)

[超全整理！Linux 性能分析工具汇总](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510302&idx=2&sn=6941b48a26ad8f5ddb5e9db65f917ca6&chksm=e918cc02de6f45144290d52d821ce8e16bf76377f19ce446abc0aa2fd9b84eb26c7ff85894ce&scene=21#wechat_redirect)

[每天学一个 Linux 命令（81）：e2fsck](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510586&idx=2&sn=23cc226808800e19df1d3769c764563e&chksm=e918cf26de6f4630483c4f06190dfcce04a4ea98f9020b26437d21e182f0c6ff08b0d2083121&scene=21#wechat_redirect)

[用 GitLab 做 CI/CD 是什么感觉，太强了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=1&sn=b839cc770b700e28879a856c12e723d7&chksm=e918cd5bde6f444d882ff844eeb80e1ed11d76f590315aaef5b0e43810cc28a05dbae9ee989a&scene=21#wechat_redirect)

[MongoDB 日常运维实践总结](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510087&idx=2&sn=f6203e80f47fddcd0a432fda96165c7d&chksm=e918cd5bde6f444da1ec7f53e63c9e97b94a01e4df2f8c8a240f40c5b2a67e0f01dd0210cee9&scene=21#wechat_redirect)

[超详细讲解！10 种常见的软件架构模式](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510011&idx=2&sn=a73a2b2ffd758bfb2b93c0951cae855e&chksm=e918c2e7de6f4bf192a4cd1762bef0806911cf0bef0f1cc003d7f45b8f42cf50513877b4a0b3&scene=21#wechat_redirect)

![](assets/img_004.png)

![](assets/img_005.gif)
