---
tags:
  - rsync
  - lsync
  - 文件同步
  - 自动化
---

# Rsync 与 lsync 文件同步

多台 web 要看到同一份代码和上传文件，就得同步。rsync 负责「同步一次」，lsync 负责「盯着变化自动同步」。这一篇讲三种 rsync 模式（本地/远程/守护进程）和 lsync 的实时同步配置。

> 本篇整理自课堂笔记，命令均可在 CentOS 7 / openEuler 24.03 上直接执行；实验拓扑沿用 `web01 10.0.0.7`、`web02 10.0.0.8`、`lb01/lb02`、`db01`、`nfs` 这一套地址。

| 工具 | 定位 | 触发方式 |
| --- | --- | --- |
| rsync | 增量同步工具 | 手工或定时（cron） |
| lsync | 监听 inotify 事件 | 文件一变就同步 |

## Rsync 数据同步

![15272070-0ac1-4cc5-97c5-86a269051934](../../images/nginx/)

### rsync基本概述

1.Rsync基本概述

```bash
rsync 是一款开源、快速、多功能、可实现`全量及增量`的本地或`远程数据同步`备份的优秀工具。
rsync 软件适用于Unix/linux/Windows等多种操作系统平台。
```

2.Rsync简介

```Bash
rsync英文称为remote synchronization，从软件的名称就可以看出来，rsync具有可使本地和远程两台主机之间的数据快速复制同步镜像、远程备份的功能，`这个功能类似于ssh带的scp命令，但是又优于scp命令的功能，scp每次都是全量拷贝，而rsync可以增量拷贝。`当然，rsync还可以在本地主机的不同分区或目录之间全量及增量的复制数据，这又类似cp命令。但是同样也优于cp命令，cp每次都是全量拷贝，而rsync可以增量拷贝。

在同步数据的时候，默认情况下，rsync通过其独特的“quick check”算法，它仅同步大小或者最后修改时间发生变化的文件或目录，当然也可根据权限、属主等属性的变化同步，但是需要制定相应的参数，甚至可以实现只同步一个文件里有变化的内容部分，所以，可是实现快速的同步备份数据。

rsync官方地址：TP
rsync监听端口：873
rsync运行模式：C/S

小提示：利用rsync还可以实现删除文件和目录的功能，这又相当于rm命令，一个rsync相当于scp、cp、rm，但是还优于他们的每一个命令。
```

3.Rsync模式

```Bash
1.C/S  Client(客户端) / Server(服务器)   例子：QQ 端游
2.B/S  browser（浏览器）/Server(服务器)   例子：网页游戏 WEB网站
```

4.Rsync备份方案

```Bash
全量备份: 备份所有的内容   将客户端所有的数据内容file1 file2 file3全部备份至服务端 (效率低下, 占用空间)scp、cp
增量备份: 只备份增加的内容  将客户端的file2 file3增量备份至服务端 (提高备份效率,节省空间, 适合异地备份 )
```

![image-20260912181749906.png](../../images/nginx/image-20260912181749906.png)

### rsync的三种模式

#### 本地模式

作用：类似cp命令，但是rsync支持全量和增量  ，cp直支持全量

语法格式：

​	 rsync   参数   源文件   目录

选项参数：

​		-a      归档模式传输, 等于-tropgDl

​		-v      详细模式输出, 打印速率, 文件数量等

​		-z      传输时进行压缩以提高效率

​		-P      显示同步的过程及传输时的进度等信息

案例展示：

案例1：使用rsync 拷贝xuge到 /opt/下   注意：加 / 表示拷贝目录下，不加 / 表示拷贝目录

```bash
mkdir xuge
echo 111 > xuge/1.txt
echo 222 > xuge/2.txt

# 拷贝目录 没有 /
rsync -avz xuge /opt/
sending incremental file list
xuge/
xuge/1.txt
xuge/2.txt

# 拷贝目录下的内容 有/
rsync -avz xuge/ /opt/
sending incremental file list
./
1.txt
2.txt

sent 177 bytes  received 57 bytes  468.00 bytes/sec
total size is 8  speedup is 0.03
ll /opt/
total 8
-rw-r--r-- 1 root root  4 Sep 12 18:20 1.txt
-rw-r--r-- 1 root root  4 Sep 12 18:23 2.txt
```

案例2：在xuge目录下增加一个3.txt，进行增量拷贝

```bash
echo 333 > xuge/3.txt
rsync -avz xuge /opt/
sending incremental file list
xuge/
xuge/3.txt
```

#### 远程访问模式

作用：rsync自身非常重要的功能(不使用系统用户，更加安全)

语法格式：

​	Pull拉取:    rsync -avz root@10.0.0.41:/etc/hosts  .

​	Push推送:   rsyc -avz /etc/hosts  root@10.0.0.41:/root/

```bash
rsync # 命令
USER  # 用户
@     # 分隔符
HOST  # 主机、域名、主机名 IP
SRC   # 源文件
DEST  # 目标位置
```

选项参数：

​	-a                                    归档模式传输, 等于-tropgDl

​	-v                                    详细模式输出, 打印速率, 文件数量等

​	-z                                    传输时进行压缩以提高效率

​	-e                                    指定端口    案例：rsync -avz -e  'ssh -p 2222'  root@10.0.0.7:/root/backup .

​	-P                                    显示同步的过程及传输时的进度等信息

​	--delete                            让目标目录和源目录数据保持一致

​	--bwlimit=1M                    限速传输

​	--exclude 					排除文件

**1.拉取(下载)**

案例1: 将web02上的hosts文件下载到web01服务器

```bash
rsync -avz  10.0.0.8:/etc/hosts .
```

**2.推送(上传)**

案例1.将7 web01上的hosts文件远程拷贝到8 web02服务器的root目录下

```bash
rsync -avz  /etc/hosts root@10.0.0.8:/root/
```

**3.--delete 让目标（远程服务器）和源目录（本地）数据保持完全一致**

```bash
ll xuge/
total 8
-rw-r--r-- 1 root root 4 Sep 12 18:33 1.txt
-rw-r--r-- 1 root root 4 Sep 12 18:34 2.txt


ll xuge/
total 4
-rw-r--r-- 1 root root 5 Sep 12 18:35 1111


rsync -avz --delete xuge  10.0.0.8:/root/
root@10.0.0.8's password:
sending incremental file list
deleting xuge/1111
xuge/
xuge/1.txt
xuge/2.txt

ll xuge/
total 8
-rw-r--r-- 1 root root 4 Sep 12 18:33 1.txt
-rw-r--r-- 1 root root 4 Sep 12 18:34 2.txt
```

**4.--bwlimit 限制传送**

```bash
rsync -avzP --bwlimit=1M 01-linux先导.mp4 10.0.0.7:/root/

Authorized users only. All activities may be monitored and reported.
root@10.0.0.7's password:
sending incremental file list
01-linux先导.mp4
     12,222,464  43%    1.05MB/s    0:00:14
```

5.exclude 排除文件

```bash
rsync -avz --exclude=1.txt xuge 10.0.0.8:/root/


rsync -avz --exclude-from=exclude.txt xuge 10.0.0.8:/root
```

#### 守护进程模式

![image-20260912200854341.png](../../images/nginx/image-20260912200854341.png)

准备环境

```bash
1.克隆虚拟机
ip：10.0.0.41 172.16.1.41
主机名：backup
打快照
```

1.安装rsync服务

```bash
yum -y install rsync
```

2.配置

```bash
cat /etc/rsyncd.conf
uid = rsync
gid = rsync
port = 873
fake super = yes
use chroot = no
max connections = 200
timeout = 600
ignore errors
read only = false
list = false
auth users = rsync_backup
secrets file = /etc/rsync.passwd
log file = /var/log/rsyncd.log
#####################################
[backup]
comment = welcome to xuge backup!
path = /backup


# 解释参数
vim /etc/rsyncd.conf        # rsync配置文件
uid = rsync                      # 运行进程的用户(虚拟用户)
gid = rsync                      # 运行进程的用户组
port = 873                       # 监听端口
fake super = yes                 # 允许非 root 运行 rsync，但依然能保留文件的原始属主和属组信息，便于完整备份
use chroot = no                  # 禁锢推送的数据至某个目录, 不允许跳出该目录
max connections = 200            # 最大连接数200
timeout = 600                    # 超时时间
ignore errors                    # 忽略错误信息
read only = false                # 对备份数据可读写(不只读，需要让客户写入数据)
list = false                     # 不允许查看模块信息
auth users = rsync_backup        # 定义虚拟用户，作为连接认证用户(这个用户不是系统用户，只存在于配置文件中。)
secrets file = /etc/rsync.passwd # 定义rsync服务用户连接认证密码文件路径(名字随便起 需要给600权限)
log file = /var/log/rsyncd.log         #日志存放位置

[backup]                # 定义模块信息
comment = commit        # 模块注释信息
path = /backup          # 定义接收备份数据目录
```

3.根据配置创建必要的数据信息

```bash
1.创建用户
groupadd -g777 rsync
useradd  -u777 -g777 -M -s /sbin/nologin rsync
tail -1 /etc/passwd
rsync:x:777:777::/home/rsync:/sbin/nologin

2.给密码
echo rsync_backup:123 > /etc/rsync.passwd
chmod 600 /etc/rsync.passwd

3.创建目录
mkdir /backup
chown rsync. /backup/
```

4.启动rsync

```bash
systemctl start  rsyncd
systemctl enable rsyncd
```

5.测试

```bash
rsync -avz check_ngx.sh rsync_backup@10.0.0.41::backup
Password:  123
```

补充：

```bash
1.不用输入密码：
echo 123 > /etc/rsync.passwd
chmod 600 /etc/rsync.passwd
ll /etc/rsync.passwd
-rw------- 1 root root 4 Sep 12 20:10 /etc/rsync.passwd

方法1；
rsync -avz xuge rsync_backup@10.0.0.41::backup --password-file=/etc/rsync.passwd

方法2：
export RSYNC_PASSWORD=123
rsync -azv /etc/passwd rsync_backup@10.0.0.41::backup
```


```bash
客户端: 10.0.0.7 10.0.0.31
服务端: 10.0.0.41
#客户端写一个备份脚本 通用
1.客户端提前准备存放的备份的目录，目录规则如下:/backup/nfs_172.16.1.31_2018-09-02
2.客户端在本地打包备份(/etc/hosts /etc/passwd)拷贝至/backup/nfs_172.16.1.31_2018-09-02
3.客户端最后将备份的数据进行推送至备份服务器
4.客户端每天凌晨1点定时执行该脚本
5.客户端服务器本地保留最近7天的数据, 避免浪费磁盘空间


#服务端写一个脚本
1.服务端部署rsync，用于接收客户端推送过来的备份数据
2.服务端需要每天校验客户端推送过来的数据是否完整
3.服务端需要每天校验的结果通知给管理员 发送邮件
4.服务端仅保留6个月的备份数据,其余的全部删除
```

![6c977e2f-0a2a-4b09-a00d-a3a250ccc39c.png](../../images/nginx/6c977e2f-0a2a-4b09-a00d-a3a250ccc39c.png)

**答案：**

##### 1.客户端配置

```bash
`1.客户端提前准备存放的备份的目录，目录规则如下:/backup/nfs_172.16.1.31_2018-09-02`
        `定义一变量dir为这个目录`
dir=/backup/`hostname`_`ifconfig|awk 'NR==2{print $2}'`_`date +%F`
        `创建这个目录`
mkdir -p $dir
`2.客户端在本地打包备份(系统配置文件、应用配置等)拷贝至/backup/nfs_172.16.1.31_2018-09-02`
tar -zcf $dir/etc.tar.gz hosts passwd
`3.客户端最后将备份的数据进行推送至备份服务器`
yum -y install rsync
export RSYNC_PASSWORD=1
rsync -avz $dir rsync_backup@10.0.0.41::backup
        sending incremental file list
        web01_10.0.0.7_2022-10-29-01/
        web01_10.0.0.7_2022-10-29-01/etc.tar.gz

        sent 850 bytes  received 47 bytes  1,794.00 bytes/sec
        total size is 690  speedup is 0.77
        `查看一下是否传送到/backup`
tar -tf /backup/web01_10.0.0.7_2022-10-29-01/etc.tar.gz
        hosts
        passwd
`4.服务端需要每天校验客户端推送过来的数据是否完整(保证发送过程中不被人篡改在客户端先最数据进行MD5校验)`
        客户端：
md5sum $dir/etc.tar.gz > $dir/md5.log
`5.客户端服务器本地保留最近7天的数据, 避免浪费磁盘空间`
find /backup/ -type f -mtime +7|xargs rm > $dir/md5.log
`6.客户端每天凌晨1点定时执行该脚本`
        命令行执行没问题之后写入脚本执行脚本
        vim /etc/crontab
        00 01 * * * root sh /server/scripts/backup.sh

#最终脚本 在web中打包重要数据到backup模块中

dir=/backup/`hostname`_`ifconfig|awk 'NR==2{print $2}'`_`date +%F`
mkdir -p $dir
tar -zcf $dir/all.tar.gz hosts passwd
md5sum $dir/all.tar.gz > $dir/md5.log
export RSYNC_PASSWORD=123456
rsync -avz $dir rsync_backup@10.0.0.41::backup
find /backup/ -type f -mtime +7|xargs rm -rf
```

##### 2.服务端配置

```bash
`服务端需求:`
`1.服务端部署rsync，用于接收客户端推送过来的备份数据`
        客户端脚本完成
`2.服务端需要每天校验客户端推送过来的数据是否完整`
md5sum -c /backup/*_*_`date +%F`/md5.log > /backup/`date +%F`.log
        /backup/nfs_10.0.0.31_2022-10-26/etc.tar.gz: OK
        /backup/web01_10.0.0.7_2022-10-26/etc.tar.gz: OK
`3.服务端需要每天校验的结果通知给管理员（qq邮箱）`
mail -s "backup_md5sum" admin@example.com < /backup/`date +%F`.log
`4.服务端仅保留6个月的备份数据,其余的全部删除`
find /backup/ -mtime +180|xargs rm &>/dev/null
`5.写入脚本`
```

##### 3.配置服务器邮件功能

```bash
`第一步:检查是否存在，如果不存在则下载`
rpm -qa | grep mailx
yum install mailx -y

`第二步：创建备份`
cp /etc/mail.rc /etc/mail.rc.bak

`第三步：配置文件`
vim /etc/mail.rc
        set from=253097001@qq.com               #修改自己的q邮箱
        set smtp=smtps://smtp.qq.com:465        #邮箱服务器地址
        set smtp-auth-user=253097001@qq.com     #修改自己的邮箱
        set smtp-auth-password=#客户端授权码     #修改授权码 在qq邮箱中寻找
        set smtp-auth=login                     #stmp的认证方法
        set ssl-verify=ignore                   #忽略认证
        set nss-config-dir=/etc/pki/nssdb/      #证书文件目录
`第四步:生成证书文件`
mkdir /etc/maildbs && certutil -N -d /etc/maildbs
    Enter a password which will be used to encrypt your keys.
    The password should be at least 8 characters long,
    and should contain at least one non-alphabetic character.

    Enter new password:
    Re-enter password:

`第五步:发送邮件`
mail -s "backup_md5sum" admin@example.com < /backup/`date +%F`.log
```

## lsync 实时同步

![image-20260912203709775](../../images/nginx/)

第一步：配置文件

```bash
cat /etc/rsyncd.conf
uid = rsync
gid = rsync
port = 873
fake super = yes
use chroot = no
max connections = 200
timeout = 600
ignore errors
read only = false
list = false
auth users = rsync_backup
secrets file = /etc/rsync.passwd
log file = /var/log/rsyncd.log
#####################################

[data]
comment = welcome to xuge backup!
path = /data


# 根据配置文件的内容，添加必要的数据文件
```

第二步: nfs服务器中安装lsync服务

```Bash
1.通过epel源安装lsyncd服务(自动会下载rsync整个命令)
yum -y install lsyncd

2.修改配置文件(lua语言)
cat /etc/lsyncd.conf
settings {
    logfile = "/var/log/lsyncd/lsyncd.log",
    statusFile = "/var/log/lsyncd/lsyncd.status",
    maxProcesses = 2,
    nodaemon = false,
}

sync {
    default.rsync,
    source = "/data/",
    target = "rsync_backup@10.0.0.41::data",
    delete = true,
    delay = 1,
    rsync = {
        binary = "/usr/bin/rsync",
        password_file = "/etc/rsyncd.pwd",
        archive = true,
        compress = true,
    }
}


#注释
cat /etc/lsyncd.conf
settings {
    logfile = "/var/log/lsyncd/lsyncd.log",              # 日志文件
    statusFile = "/var/log/lsyncd/lsyncd.status",        # 状态日志
    maxProcesses = 2,                                    # 最大进程数量
    nodaemon = false,                                    # 守护进程方式运行
}
sync {
    default.rsync,
    source = "/data/",                       # 监控哪个目录
    target = "rsync_backup@10.0.0.41::data",  # 推送的目标服务器
    delete = true,                           # --delete参数
    delay = 1,                               # 延时1秒
    rsync = {
        binary = "/usr/bin/rsync",           # 命令绝对路径
        password_file = "/etc/rsyncd.pwd",   # 密码文件
        archive = true,                      # -a参数
        compress = true,                     # -z参数
    }
}

3.创建密码文件，权限给600
echo 123 > /etc/rsyncd.pwd
chmod 600 /etc/rsyncd.pwd


4.启动lsync服务
systemctl start lsyncd
systemctl enable lsyncd
```

第三步: 在backup服务器上部署nfs服务共享/data

```Bash
1.安装
yum -y install nfs-utils

2.配置(需要创建必要信息)
cat /etc/exports
/data 172.16.1.0/24(rw,sync,all_squash,anonuid=777,anongid=777)

3.启动
systemctl start nfs

4.查看是否共享目录
showmount -e
Export list for backup:
/data 172.16.1.0/24

cat /var/lib/nfs/etab
```

第五步：测试

```Bash
1.停止nfs上ens36网卡
ifdown ens36
# 访问wp业务发现图片没有了
http://www.wp.com/

2.webs重新挂载backup 41服务器
df -h                # 卡住了 看内存信息
cat /proc/mounts     # 看哪个挂载点占用了内存空间

umount -lf /code/wordpress/wp-content/uploads
umount -lf /code/wordpress/wp-content/uploads

3.挂载到新backup 41服务器的data
mount -t nfs 172.16.1.41:/data /code/wordpress/wp-content/uploads/
```
