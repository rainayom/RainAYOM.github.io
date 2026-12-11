---
title: "谁再说不熟悉 Linux 命令，就把这个给他扔过去！"
author: "民工哥技术之路"
date: 2022-01-05
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526338&idx=1&sn=e428f36cdf690d8873ff7bd8d0af925e&chksm=e91802dede6f8bc85345d8e157e32bf815fd4c974b4906100d44df7031722e57f68462b05666#rd
tags: [wechat]
---
**点击**关注**公众号，回复“****1024****”获取****2TB****学习资源！**

虽然平时大部分工作都是和Java相关的开发, 但是每天都会接触Linux系统, 尤其是使用了Mac之后, 每天都是工作在黑色背景的命令行环境中. 自己记忆力不好, 很多有用的Linux命令不能很好的记忆, 现在逐渐总结一下, 以便后续查看。

## 基本操作

###### Linux [关机,重启](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=4&sn=8ebb0680b1f4b605dcf58ae04bfe44b7&chksm=e918be1fde6f3709dd66d71dce79cfb4de384db5314afec0af86af1749acc7a6f618ccd4bb55&scene=21#wechat_redirect)

```
# 关机
shutdown -h now

# 重启
shutdown -r now
```

###### 查看系统,CPU信息

```
# 查看系统内核信息
uname -a

# 查看系统内核版本
cat /proc/version

# 查看当前用户环境变量
env

cat /proc/cpuinfo

# 查看有几个逻辑cpu, 包括cpu型号
cat /proc/cpuinfo | grep name | cut -f2 -d: | uniq -c

# 查看有几颗cpu,每颗分别是几核
cat /proc/cpuinfo | grep physical | uniq -c

# 查看当前CPU运行在32bit还是64bit模式下, 如果是运行在32bit下也不代表CPU不支持64bit
getconf LONG_BIT

# 结果大于0, 说明支持64bit计算. lm指long mode, 支持lm则是64bit
cat /proc/cpuinfo | grep flags | grep ' lm ' | wc -l
```

###### 建立[软连接](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507286&idx=3&sn=b678598cf12ead6196b43d29f0a14094&chksm=e918b84ade6f315ccb1f2be94bd90fa06cab84765c5e6ada4f367d7dc630f741253e6751dd86&scene=21#wechat_redirect)

```
ln -s /usr/local/jdk1.8/ jdk
```

###### [rpm](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=3&sn=ad1cc82c3f2e67e6156e4ad1b3736857&chksm=e918cfbcde6f46aaf5e02309adb9e5373a1a7518871e881d00e8825a36700f8615328af893fb&scene=21#wechat_redirect)相关

```
# 查看是否通过rpm安装了该软件
rpm -qa | grep 软件名
```

###### sshkey

```
# 创建sshkey
ssh-keygen -t rsa -C your_email@example.com

#id_rsa.pub 的内容拷贝到要控制的服务器的 home/username/.ssh/authorized_keys 中,如果没有则新建(.ssh权限为700, authorized_keys权限为600)
```

###### 命令[重命名](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510688&idx=8&sn=7a6ef856e67f8a1877855823ce21cb5b&chksm=e918cfbcde6f46aa46c054bf5a3b6897199ef56540672a04785d5b71919d01d4ff954f0a93a5&scene=21#wechat_redirect)

```
# 在各个用户的.bash_profile中添加重命名配置
alias ll='ls -alF '
```

###### [同步服务器时间](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511134&idx=2&sn=58489095bb20a8fcab577664fc011db6&chksm=e918c942de6f40548e7d9c1d643848a1cb4765f365e8d67914edee88070850696301eeefd3e2&scene=21#wechat_redirect)

```
sudo ntpdate -u ntp.api.bz
```

###### [后台运行](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511206&idx=3&sn=07e44cd596c8354808f45db9911fd331&chksm=e918c9bade6f40ac42f47a04a30c656801a6eddffff168e1ee54830ef90fa6a5b933efe1d4ca&scene=21#wechat_redirect)命令

```
# 后台运行,并且有nohup.out输出
nohup xxx &

# 后台运行, 不输出任何日志
nohup xxx > /dev/null &

# 后台运行, 并将错误信息做标准输出到日志中 
nohup xxx >out.log 2>&1 &
```

###### [强制](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510814&idx=2&sn=b0aebfe296b400ab5bf6615c99f0c36c&chksm=e918ce02de6f4714c068f10eca942958277e6458d2ee4e2e647bcc0a0f1061b4dee6f9b968b2&scene=21#wechat_redirect)活动用户退出

```
# 命令来完成强制活动用户退出.其中TTY表示终端名称
pkill -kill -t [TTY]
```

###### [查看](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509016&idx=4&sn=3cd884e1fc8e9c9942f4439bfe1f73c1&chksm=e918c104de6f48129c780cdd825bf8db43af3b47c08c1d3c5eb6f810332baec3e50a2e3ef656&scene=21#wechat_redirect)命令路径

```
which <命令>
```

###### 查看进程所有打开最大fd数

```
ulimit -n
```

###### 配置dns

```
vim /etc/resolv.conf
```

###### [nslookup](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510273&idx=2&sn=8a91565cf517d8630bb4d5aadad2ba8f&chksm=e918cc1dde6f450bfe93a212ae027356054f101b60cd15ab76736bda1a769eb8e65496b532cb&scene=21#wechat_redirect),查看域名路由表

```
nslookup google.com
```

###### last, 最近登录信息列表

```
# 最近登录的5个账号
last -n 5
```

###### [设置固定ip](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509844&idx=3&sn=1323316782368cc049739075b97d2446&chksm=e918c248de6f4b5e1232bd0171232cbac7863b80e34461f6741c196fdaf39a86e7e58d6b7097&scene=21#wechat_redirect)

```
ifconfig em1  192.168.5.177 netmask 255.255.255.0
```

###### 查看进程内加载的环境变量

```
# 也可以去 cd /proc 目录下, 查看进程内存中加载的东西
ps eww -p  XXXXX(进程号)
```

###### 查看进程树找到服务器进程

```
ps auwxf
```

###### [查看进程](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505631&idx=4&sn=318c53151e8f556909b482676941036b&chksm=e918b3c3de6f3ad5e45756e786c645e4d9df5d50df698310216216f4a57944ea82940d9dfcdf&scene=21#wechat_redirect)启动路径

```
cd /proc/xxx(进程号)
ls -all
# cwd对应的是启动路径
```

###### [添加用户](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=3&sn=b7dfea602ce3097e29351363e47f04d0&chksm=e918b3e7de6f3af1036f6f1d30b4b7eec2974f7b687d87c2435a0f88ea268ecb270b041ff96c&scene=21#wechat_redirect), 配置sudo权限

```
# 新增用户
useradd 用户名
passwd 用户名

#增加sudo权限
vim /etc/sudoers
# 修改文件里面的
# root    ALL=(ALL)       ALL
# 用户名 ALL=(ALL)       ALL
```

###### 强制关闭进程名包含xxx的所有进程

```
ps aux|grep xxx | grep -v grep | awk '{print $2}' | xargs kill -9
```

## 磁盘,文件,目录相关操作

###### [vim](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247489238&idx=1&sn=15b2e2c46116f8ef754dd93d8e4ced07&chksm=e91b73cade6cfadc1ebc534a8616c81da55dec850b778216537cc3b7e7dc1530069b4d7eca34&scene=21#wechat_redirect)操作

```
#normal模式下 g表示全局, x表示查找的内容, y表示替换后的内容
:%s/x/y/g

#normal模式下
0  # 光标移到行首(数字0)
$  # 光标移至行尾
shift + g # 跳到文件最后
gg # 跳到文件头

# 显示行号
:set nu

# 去除行号
:set nonu

# 检索
/xxx(检索内容)  # 从头检索, 按n查找下一个
?xxx(检索内容)  # 从尾部检索
```

###### 打开只读文件,修改后需要保存时(不用切换用户即可保存的方式)

```
# 在normal模式下
:w !sudo tee %
```

###### 查看磁盘, 文件目录基本信息

```
# 查看磁盘挂载情况
mount

# 查看磁盘分区信息
df

# 查看目录及子目录大小
du -H -h

# 查看当前目录下各个文件, 文件夹占了多少空间, 不会递归
du -sh *
```

###### wc命令

```
# 查看文件里有多少行
wc -l filename

# 看文件里有多少个word
wc -w filename

# 文件里最长的那一行是多少个字
wc -L filename

# 统计字节数
wc -c
```

## 常用压缩, 解压缩命令

###### [压缩](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507900&idx=2&sn=968de5395cc1524af561db8a300725a9&chksm=e918baa0de6f33b638378a9bb6b1eea78fb1033b4e97ae7082a65bf01fe161ff094d70e6e247&scene=21#wechat_redirect)命令

```
tar czvf xxx.tar 压缩目录

zip -r xxx.zip 压缩目录
```

###### 解压缩命令

```
tar zxvf xxx.tar

# 解压到指定文件夹
tar zxvf xxx.tar -C /xxx/yyy/

unzip xxx.zip
```

## 变更文件所属用户, 用户组

```
chown eagleye.eagleye xxx.log
```

## cp, scp, mkdir

```
#复制
cp xxx.log

# 复制并强制覆盖同名文件
cp -f xxx.log

# 复制文件夹
cp -r xxx(源文件夹) yyy(目标文件夹)

# 远程复制
scp -P ssh端口 username@10.10.10.101:/home/username/xxx /home/xxx

# 级联创建目录
mkdir -p /xxx/yyy/zzz

# 批量创建文件夹, 会在test,main下都创建java, resources文件夹
mkdir -p src/{test,main}/{java,resources}
```

###### [比较](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507565&idx=2&sn=affa698d4eefe8be466eedd2ef2e0419&chksm=e918bb71de6f3267e7c378f1cef3b195e375e94e57f225f814229a1f265358810e90ed628e02&scene=21#wechat_redirect)两个文件

```
diff -u 1.txt 2.txt
```

###### 日志输出的字节数,可以用作性能测试

```
# 如果做性能测试, 可以每执行一次, 往日志里面输出 “.” , 这样日志中的字节数就是实际的性能测试运行的次数, 还可以看见实时速率.
tail -f xxx.log | pv -bt
```

###### 查看, 去除特殊字符

```
# 查看特殊字符
cat -v xxx.sh

# 去除特殊字符
sed -i 's/^M//g’ env.sh  去除文件的特殊字符, 比如^M:  需要这样输入: ctrl+v+enter
```

###### 处理因系统原因引起的文件中特殊字符的问题

```
# 可以转换为该系统下的文件格式
cat file.sh > file.sh_bak

# 先将file.sh中文件内容复制下来然后运行, 然后粘贴内容, 最后ctrl + d 保存退出
cat > file1.sh

# 在vim中通过如下设置文件编码和文件格式
:set fileencodings=utf-8 ，然后 w （存盘）一下即可转化为 utf8 格式，
:set fileformat=unix

# 在mac下使用dos2unix进行文件格式化
find . -name "*.sh" | xargs dos2unix
```

###### [tee](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511496&idx=3&sn=5943241f17f7d17af937fbc6df514a11&chksm=e918c8d4de6f41c2e7d3832ecd3c417c21c247c626821bd3843bf8bfcff9059785270d727ab4&scene=21#wechat_redirect), 重定向的同时输出到屏幕

```
awk ‘{print $0}’ xxx.log | tee test.log
```

## 检索相关

###### grep([每天学一个 Linux 命令（5）：grep](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505498&idx=3&sn=9aa9f127da5ed122d9d26d5169dc6d3b&chksm=e918b346de6f3a50c59dc8e3d24cf1c595b59f41c4c3f944747e3870519b1051fcab0da44dc7&scene=21#wechat_redirect))

```
# 反向匹配, 查找不包含xxx的内容
grep -v xxx

# 排除所有空行
grep -v '^/pre>

# 返回结果 2,则说明第二行是空行
grep -n “^$” 111.txt    

# 查询以abc开头的行
grep -n “^abc” 111.txt 

# 同时列出该词语出现在文章的第几行
grep 'xxx' -n xxx.log

# 计算一下该字串出现的次数
grep 'xxx' -c xxx.log

# 比对的时候，不计较大小写的不同
grep 'xxx' -i xxx.log
```

###### awk([每天一个 Linux 命令（4）：awk](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505452&idx=3&sn=1eb4247926473c7dbeb69d1e1fe6ebb5&chksm=e918b330de6f3a264a59ed4adff8a9bb842ec80c24719b106a3da090fc39726f622ff3f3d06e&scene=21#wechat_redirect))

```
# 以':' 为分隔符,如果第五域有user则输出该行
awk -F ':' '{if ($5 ~ /user/) print $0}' /etc/passwd 

# 统计单个文件中某个字符（串）(中文无效)出现的次数
awk -v RS='character' 'END {print --NR}' xxx.txt
```

###### find检索命令([每天学一个 Linux 命令（20）：find](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506795&idx=3&sn=c08337c2474c7878f00e478cda4d0224&chksm=e918be77de6f37613ba2f94e7fe248d73b9cb0a7b6ea09002f976b1eec06ddc7cda41c7156fd&scene=21#wechat_redirect))

```
# 在目录下找后缀是.mysql的文件
find /home/eagleye -name '*.mysql' -print

# 会从 /usr 目录开始往下找，找最近3天之内存取过的文件。
find /usr -atime 3 –print

# 会从 /usr 目录开始往下找，找最近5天之内修改过的文件。
find /usr -ctime 5 –print

# 会从 /doc 目录开始往下找，找jacky 的、文件名开头是 j的文件。  
find /doc -user jacky -name 'j*' –print

# 会从 /doc 目录开始往下找，找寻文件名是 ja 开头或者 ma开头的文件。
find /doc \( -name 'ja*' -o- -name 'ma*' \) –print

#  会从 /doc 目录开始往下找，找到凡是文件名结尾为 bak的文件，把它删除掉。-exec 选项是执行的意思，rm 是删除命令，{ } 表示文件名，“\;”是规定的命令结尾。 
find /doc -name '*bak' -exec rm {} \;
```

## 网络相关

###### 查看什么进程使用了该端口

```
lsof -i:por
```

###### 获取本机ip地址

```
/sbin/ifconfig -a|grep inet|grep -v 127.0.0.1|grep -v inet6|awk '{print $2}'|tr -d "addr:"
```

###### [iptables](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247502437&idx=2&sn=7753d573f312bbbfa52e25baebf11895&chksm=e918af79de6f266f1be0a67b10c9d6a7023673d2730658d9dd12e3ab74ed9c258b0334b38f82&scene=21#wechat_redirect)

```
# 查看iptables状态
service iptables status

# 要封停一个ip
iptables -I INPUT -s ***.***.***.*** -j DROP

# 要解封一个IP，使用下面这条命令：
iptables -D INPUT -s ***.***.***.*** -j DROP

备注: 参数-I是表示Insert（添加），-D表示Delete（删除）。后面跟的是规则，INPUT表示入站，***.***.***.***表示要封停的IP，DROP表示放弃连接。

#开启9090端口的访问
/sbin/iptables -I INPUT -p tcp --dport 9090 -j ACCEPT 

# 防火墙开启、关闭、重启
/etc/init.d/iptables status
/etc/init.d/iptables start
/etc/init.d/iptables stop
/etc/init.d/iptables restart
```

###### nc命令, tcp调试利器

```
#给某一个endpoint发送TCP请求,就将data的内容发送到对端
nc 192.168.0.11 8000 < data.txt

#nc可以当做服务器，监听某个端口号,把某一次请求的内容存储到received_data里
nc -l 8000 > received_data

#上边只监听一次，如果多次可以加上-k参数
nc -lk 8000
```

###### tcpdump([每天学一个 Linux 命令（72）：tcpdump](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247510418&idx=2&sn=fea17a63f12102aa0b685f03fcc232b9&chksm=e918cc8ede6f459863bd6c826ea0ecddb89a83a8e9f5d6f67d597b4c00a9c14abb257b312825&scene=21#wechat_redirect))

```
# dump出本机12301端口的tcp包
tcpdump -i em1 tcp port 12301 -s 1500 -w abc.pcap
```

###### 跟踪网络路由路径

```
# traceroute默认使用udp方式, 如果是-I则改成icmp方式
traceroute -I www.163.com

# 从ttl第3跳跟踪
traceroute -M 3 www.163.com  

# 加上端口跟踪
traceroute -p 8080 192.168.10.11ss
# 显示本地打开的所有端口
ss -l 

# 显示每个进程具体打开的socket
ss -pl 

# 显示所有tcp socket
ss -t -a 

# 显示所有的UDP Socekt
ss -u -a 

# 显示所有已建立的SMTP连接
ss -o state established '( dport = :smtp or sport = :smtp )'  

# 显示所有已建立的HTTP连接 
ss -o state established '( dport = :http or sport = :http )'  

#找出所有连接X服务器的进程
ss -x src /tmp/.X11-unix/*  

#列出当前socket统计信息
ss -s 

解释：netstat是遍历/proc下面每个PID目录，ss直接读/proc/net下面的统计信息。所以ss执行的时候消耗资源以及消耗的时间都比netstat少很多
```

###### [netstat](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509907&idx=3&sn=6912a97076e268fb15d62661c7898b68&chksm=e918c28fde6f4b9997f8805bee8fd70cd51eeb186df841cd2ba7a85e581ce323c3725cd9e69e&scene=21#wechat_redirect)

```
# 输出每个ip的连接数，以及总的各个状态的连接数
netstat -n | awk '/^tcp/ {n=split($(NF-1),array,":");if(n<=2)++S[array[(1)]];else++S[array[(4)]];++s[$NF];++N} END {for(a in S){printf("%-20s %s\n", a, S[a]);++I}printf("%-20s %s\n","TOTAL_IP",I);for(a in s) printf("%-20s %s\n",a, s[a]);printf("%-20s %s\n","TOTAL_LINK",N);}'

# 统计所有连接状态, 
# CLOSED：无连接是活动的或正在进行
# LISTEN：服务器在等待进入呼叫
# SYN_RECV：一个连接请求已经到达，等待确认
# SYN_SENT：应用已经开始，打开一个连接
# ESTABLISHED：正常数据传输状态
# FIN_WAIT1：应用说它已经完成
# FIN_WAIT2：另一边已同意释放
# ITMED_WAIT：等待所有分组死掉
# CLOSING：两边同时尝试关闭
# TIME_WAIT：主动关闭连接一端还没有等到另一端反馈期间的状态
# LAST_ACK：等待所有分组死掉
netstat -n | awk '/^tcp/ {++state[$NF]} END {for(key in state) print key,"\t",state[key]}'

# 查找较多time_wait连接
netstat -n|grep TIME_WAIT|awk '{print $5}'|sort|uniq -c|sort -rn|head -n20
```

## 监控linux性能命令

###### top

按大写的 F 或 O 键，然后按 a-z 可以将进程按照相应的列进行排序, 然后回车。而大写的 R 键可以将当前的排序倒转。[每天学一个 Linux 命令（48）：top](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508827&idx=3&sn=acf8055d38b85b5a11f55b30e676da8a&chksm=e918c647de6f4f51b07c9f5e4f9c78e01abf8e58e2b09cb7dd10ec04c96d646050851cd6db65&scene=21#wechat_redirect)

```
PID 进程id
PPID 父进程id
RUSER Real user name
UID 进程所有者的用户id
USER 进程所有者的用户名
GROUP 进程所有者的组名
TTY 启动进程的终端名。不是从终端启动的进程则显示为 ?
PR 优先级
NI nice值。负值表示高优先级，正值表示低优先级
P 最后使用的CPU，仅在多CPU环境下有意义
%CPU 上次更新到现在的CPU时间占用百分比
TIME 进程使用的CPU时间总计，单位秒
TIME+ 进程使用的CPU时间总计，单位1/100秒
%MEM 进程使用的物理内存百分比
VIRT 进程使用的虚拟内存总量，单位kb。VIRT=SWAP+RES
SWAP 进程使用的虚拟内存中，被换出的大小，单位kb。
RES 进程使用的、未被换出的物理内存大小，单位kb。RES=CODE+DATA
CODE 可执行代码占用的物理内存大小，单位kb
DATA 可执行代码以外的部分(数据段+栈)占用的物理内存大小，单位kb
SHR 共享内存大小，单位kb
nFLT 页面错误次数
nDRT 最后一次写入到现在，被修改过的页面数。
S 进程状态。D=不可中断的睡眠状态,R=运行,S=睡眠,T=跟踪/停止,Z=僵尸进程
COMMAND 命令名/命令行
WCHAN 若该进程在睡眠，则显示睡眠中的系统函数名
Flags 任务标志，参考 sched.h
```

###### dmesg,查看系统日志

```
dmesg
```

###### iostat,磁盘IO情况监控

```
iostat -xz 1

# r/s, w/s, rkB/s, wkB/s：分别表示每秒读写次数和每秒读写数据量（千字节）。读写量过大，可能会引起性能问题。
# await：IO操作的平均等待时间，单位是毫秒。这是应用程序在和磁盘交互时，需要消耗的时间，包括IO等待和实际操作的耗时。如果这个数值过大，可能是硬件设备遇到了瓶颈或者出现故障。
# avgqu-sz：向设备发出的请求平均数量。如果这个数值大于1，可能是硬件设备已经饱和（部分前端硬件设备支持并行写入）。
# %util：设备利用率。这个数值表示设备的繁忙程度，经验值是如果超过60，可能会影响IO性能（可以参照IO操作平均等待时间）。如果到达100%，说明硬件设备已经饱和。
# 如果显示的是逻辑设备的数据，那么设备利用率不代表后端实际的硬件设备已经饱和。值得注意的是，即使IO性能不理想，也不一定意味这应用程序性能会不好，可以利用诸如预读取、写缓存等策略提升应用性能。
```

## [free,内存](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247508937&idx=3&sn=855e5925882fc4137ea590f645a68f47&chksm=e918c6d5de6f4fc36587250265dcbc5901c25145483021c28ebf3bc980a24188387b8d0452e3&scene=21#wechat_redirect)使用情况

```
free -m

eg:

     total       used       free     shared    buffers     cached
Mem:          1002        769        232          0         62        421
-/+ buffers/cache:          286        715
Swap:          1153          0       1153
```

第一部分Mem行:

```
total 内存总数: 1002M
used 已经使用的内存数: 769M
free 空闲的内存数: 232M
shared 当前已经废弃不用,总是0
buffers Buffer 缓存内存数: 62M
cached Page 缓存内存数:421M
```

关系：total(1002M) = used(769M) + free(232M)

第二部分(-/+ buffers/cache):

```
(-buffers/cache) used内存数：286M (指的第一部分Mem行中的used – buffers – cached)
(+buffers/cache) free内存数: 715M (指的第一部分Mem行中的free + buffers + cached)
```

可见-buffers/cache反映的是被程序实实在在吃掉的内存,而+buffers/cache反映的是可以挪用的内存总数.

第三部分是指交换分区

###### sar,查看网络吞吐状态

```
# sar命令在这里可以查看网络设备的吞吐率。在排查性能问题时，可以通过网络设备的吞吐量，判断网络设备是否已经饱和。

sar -n DEV 1

#
# sar命令在这里用于查看TCP连接状态，其中包括：
# active/s：每秒本地发起的TCP连接数，既通过connect调用创建的TCP连接；
# passive/s：每秒远程发起的TCP连接数，即通过accept调用创建的TCP连接；
# retrans/s：每秒TCP重传数量；
# TCP连接数可以用来判断性能问题是否由于建立了过多的连接，进一步可以判断是主动发起的连接，还是被动接受的连接。TCP重传可能是因为网络环境恶劣，或者服务器压力过大导致丢包
sar -n TCP,ETCP 1
```

###### vmstat, 给定时间监控CPU使用率, 内存使用, 虚拟内存交互, IO读写

```
# 2表示每2秒采集一次状态信息, 1表示只采集一次(忽略既是一直采集)

vmstat 2 1

eg:
r b swpd free buff cache si so bi bo in cs us sy id wa
1 0 0 3499840 315836 3819660 0 0 0 1 2 0 0 0 100 0
0 0 0 3499584 315836 3819660 0 0 0 0 88 158 0 0 100 0
0 0 0 3499708 315836 3819660 0 0 0 2 86 162 0 0 100 0
0 0 0 3499708 315836 3819660 0 0 0 10 81 151 0 0 100 0
1 0 0 3499732 315836 3819660 0 0 0 2 83 154 0 0 100 0
```

- r 表示运行队列(就是说多少个进程真的分配到CPU)，我测试的服务器目前CPU比较空闲，没什么程序在跑，当这个值超过了CPU数目，就会出现CPU瓶颈了。这个也和top的负载有关系，一般负载超过了3就比较高，超过了5就高，超过了10就不正常了，服务器的状态很危险。top的负载类似每秒的运行队列。如果运行队列过大，表示你的CPU很繁忙，一般会造成CPU使用率很高。
- b 表示阻塞的进程,这个不多说，进程阻塞，大家懂的。
- swpd 虚拟内存已使用的大小，如果大于0，表示你的机器物理内存不足了，如果不是程序内存泄露的原因，那么你该升级内存了或者把耗内存的任务迁移到其他机器。
- free 空闲的物理内存的大小，我的机器内存总共8G，剩余3415M。
- buff Linux/Unix系统是用来存储，目录里面有什么内容，权限等的缓存，我本机大概占用300多M
- cache cache直接用来记忆我们打开的文件,给文件做缓冲，我本机大概占用300多M(这里是Linux/Unix的聪明之处，把空闲的物理内存的一部分拿来做文件和目录的缓存，是为了提高 程序执行的性能，当程序使用内存时，buffer/cached会很快地被使用。)
- si 每秒从磁盘读入虚拟内存的大小，如果这个值大于0，表示物理内存不够用或者内存泄露了，要查找耗内存进程解决掉。我的机器内存充裕，一切正常。
- so 每秒虚拟内存写入磁盘的大小，如果这个值大于0，同上。
- bi 块设备每秒接收的块数量，这里的块设备是指系统上所有的磁盘和其他块设备，默认块大小是1024byte，我本机上没什么IO操作，所以一直是0，但是我曾在处理拷贝大量数据(2-3T)的机器上看过可以达到140000/s，磁盘写入速度差不多140M每秒
- bo 块设备每秒发送的块数量，例如我们读取文件，bo就要大于0。bi和bo一般都要接近0，不然就是IO过于频繁，需要调整。
- in 每秒CPU的中断次数，包括时间中断
- cs 每秒上下文切换次数，例如我们调用系统函数，就要进行上下文切换，线程的切换，也要进程上下文切换，这个值要越小越好，太大了，要考虑调低线程或者进程的数目,例如在apache和nginx这种web服务器中，我们一般做性能测试时会进行几千并发甚至几万并发的测试，选择web服务器的进程可以由进程或者线程的峰值一直下调，压测，直到cs到一个比较小的值，这个进程和线程数就是比较合适的值了。系统调用也是，每次调用系统函数，我们的代码就会进入内核空间，导致上下文切换，这个是很耗资源，也要尽量避免频繁调用系统函数。上下文切换次数过多表示你的CPU大部分浪费在上下文切换，导致CPU干正经事的时间少了，CPU没有充分利用，是不可取的。
- us 用户CPU时间，我曾经在一个做加密解密很频繁的服务器上，可以看到us接近100,r运行队列达到80(机器在做压力测试，性能表现不佳)。
- sy 系统CPU时间，如果太高，表示系统调用时间长，例如是IO操作频繁。
- id 空闲 CPU时间，一般来说，id + us + sy = 100,一般我认为id是空闲CPU使用率，us是用户CPU使用率，sy是系统CPU使用率。
- wt 等待IO CPU时间。

*来源：siye1982.github.io/2016/02/25/linux-list*

![](assets/img_001.png)

![](assets/img_002.png)

[火狐，恶心到我了。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526253&idx=1&sn=87541610ed61d48adfccbb59cdde0af6&chksm=e9180271de6f8b67a64de4549c0e01ff875b78260f72eb2fcc9c0ad2402a64e08f1c7acf10ae&scene=21#wechat_redirect)

[这是我裸辞接单第一个月的收入](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526252&idx=1&sn=e2788d3e7540e9551bc4b59bdf50cb47&chksm=e9180270de6f8b66a783cc64b1fb6493eaa13ad40496def68919dd7d638216a0ffcadff42c34&scene=21#wechat_redirect)

[够横的！元旦春节放假 47 天！！！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526206&idx=1&sn=87a05796f06c760ab995bad7aa4f954a&chksm=e9180222de6f8b34a1f804aaba895d18ccb220b9d50083dee6468c0bcdcc77277682cfea041d&scene=21#wechat_redirect)

[一个由“ YYYY-MM-dd ”引发的惨案 ！警惕 ~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526177&idx=1&sn=61319ee1f45ba3760af7dc1b33930ef0&chksm=e918023dde6f8b2bf3904596fabc4ff85f036b0ff9dfc730b2d0ddf0ddd660fe722f467e2b1c&scene=21#wechat_redirect)

[你还在用Prometheus监控 K8S？这些替代方案更牛逼](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526157&idx=1&sn=0d9fad2d2dcb933e9956d06045e14dd2&chksm=e9180211de6f8b073b4b066cf4f7b0b5a2238174567bea87f560f3c8e81cbd8ce45b1aa9e1b9&scene=21#wechat_redirect)

[比 ping 强大百倍的可视化工具！结果一目了然](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526031&idx=1&sn=8697d4098faf71a25ecbd405d12c8d20&chksm=e9180393de6f8a8588574de6123f2915bd72af0737a7e51a02d31cef3d7d56533a6eb78dd0bb&scene=21#wechat_redirect)

[Spring Boot 五种热部署方式，极速开发就是生产力！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247526177&idx=2&sn=fa56dd956fef977bc927925c5e180b33&chksm=e918023dde6f8b2bafdb8b03b520fa9441f4e4ae172be83504b2914a4df786764ed1a000d9c9&scene=21#wechat_redirect)

![](assets/img_003.png)

![](assets/img_004.gif)
