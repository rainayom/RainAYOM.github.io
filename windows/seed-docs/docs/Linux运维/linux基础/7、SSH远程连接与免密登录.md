---
tags:
  - linux基础
  - ssh
  - 远程管理
---

# SSH 远程连接与免密登录

服务器装完第一件事就是远程登录。这一篇覆盖 sshd 服务管理、Windows/Linux 两种客户端、远程执行命令、scp 拷贝，以及免密登录背后的公钥认证流程与实操。

> 本篇整理自课堂笔记，命令均可在 CentOS 7 / openEuler 24.03 上直接执行；实验拓扑沿用 `web01 10.0.0.7`、`web02 10.0.0.8`、`lb01/lb02`、`db01`、`nfs` 这一套地址。


## SSHD服务

### sshd服务

作用：提供远程连接服务；对传输的数据进行加密。

配置文件：/etc/ssh/sshd_config

默认端口：22

```bash
cat  /etc/ssh/sshd_config
Port 22						# 端口
PermitRootLogin yes			# 是否允许root登录
PasswordAuthentication yes	# 是否允许密码登录
GSSAPIAuthentication no		# no
allowusers *@10.0.0.1       # 允许哪个用户从那个IP连接我
denyusers *@10.0.0.1      	# 拒绝哪个用户从哪个IP连接我
UseDNS no					# no
```

### 远程连接

#### windows连接Linux

```bash
案例1：windows远程连接10.0.0.7
[C:\~]$ ssh 10.0.0.7

案例2：windows连接10.0.0.7的xuge用户
[C:\~]$ ssh xuge@10.0.0.7

案例3：windows远程连接10.0.0.7 2222端口
[C:\~]$ ssh 10.0.0.7 2222
```

#### Linux连接Linux

语法格式：

​		ssh  用户名@IP地址

​		ssh  -p 端口  用户名@IP地址

参数选项：

​		-p	指定端口

```bash
案例1：web01 07连接web02 08的root
ssh 10.0.0.8

案例2: web02 连接 web01 2222端口
ssh -p 2222 10.0.0.7
```

### 远程执行命令

语法结构：

​		ssh  服务器  '命令'

```bash
1.远程查看web02的ip地址
ssh -p2222 10.0.0.8 'ip a'
2.远程创建1.txt在web02
ssh -p2222 10.0.0.8 'touch 1.txt'

3.跳过指纹认证和密码
sshpass -pzaza.123 ssh -o StrictHostKeyChecking=no 10.0.0.8 -p2222

4.不用输入密码进行连接(比较危险，内网可以使用)
sshpass -p zaza.123 ssh -p 2222 10.0.0.8
```

### scp远程拷贝

作用：服务器和服务器之间进行拷贝文件

语法结构：

​		推送(上传)：scp  文件  用户名@IP地址:放到哪里

​		拉取(下载)：scp 用户名@IP地址:文件  下载到哪里

选项参数：

​		-P	指定端口默认22

​		-r	递归拷贝目录

案例展示：

```bash
1.将web01的/etc/hosts文件 复制到 web02/root/下
scp -P2222 /etc/hosts root@10.0.0.8:/root/

2.将web02的/etc/hosts文件 下载到 本地(web01)的/root/下
scp 10.0.0.8:/etc/hosts ~

注意：如果大量的数据文件，先打包，在进行传输
```

### ssh免秘钥连接

#### 1 ssh工作流程

![image-20260822223326103.png](../../images/nginx/image-20260822223326103.png)

#### 2 Linux相互连接

##### 1.ssh-keygen 生成密钥对

参数选项：

​		-t  指定密钥类型

##### 2.ssh-copy-id 传送公钥

选项参数：

​		-i		指定公钥位置

​		-p	   指定端口

​		-f		强制覆盖

第一步：生成密钥对

```bash
ssh-keygen -t rsa 	#一路回车
ll .ssh/
total 12
-rw------- 1 root root 2602 Aug 22 22:19 id_rsa			# 私钥(钥匙)
-rw-r--r-- 1 root root  564 Aug 22 22:19 id_rsa.pub		# 公钥(锁)
```

第二步：将公钥拷贝到目标服务器web02(将锁给目标的门)

```bash
ssh-copy-id 10.0.0.8
```

第三步：远程连接使用自己的私钥(钥匙) 开自己的公钥(锁)

```bash
ssh 10.0.0.8
```

#### 3 Win连接Linux

第一步：windows生成密钥对

![image-20260822223513133.png](../../images/nginx/image-20260822223513133.png)

第二步：一路下一步

![image-20260822223533747.png](../../images/nginx/image-20260822223533747.png)

![image-20260822223552681.png](../../images/nginx/image-20260822223552681.png)

![image-20260822223618279.png](../../images/nginx/image-20260822223618279.png)

![image-20260822223634492.png](../../images/nginx/image-20260822223634492.png)

```bash
# 查看公钥
cat .ssh/authorized_keys
ssh-rsa AAAAB3NzaC1yc2EAAAABIwAAAQEA3NvRr3PvjPapJOLJGFpnJppt2etGYc7RmmEOA/iavKLpS+JxFOH2oXje7ht3eUaug9uDCFdBftkf3ghgdZeeF939GOBvWGKquMknFqE3oCEQApfVTQBCL2PfqV7e8wo4WoCrlviQZPO1XyrWzZQQi7h3r0Hp1ANW+RdEBlwqbKNwapdVBNPwCW9swNtvJR+eF+SMSSe51noWcgEm7z7ePzg6Rn0wQaYXcfA+NJL/OA8pHqDaTm6kz7E4PmbuolYsFQ8dvgczC6V4sNNlM7z4tYyVqEHnGkNSEPL2z5+R+TpeBIHs+NHmyBW6Wb7vJHGO1GYNsBNjk3tEqOSy1TcH0Q== rsa 2048-20260822

# 修改权限
chmod 600 .ssh/authorized_keys
ll .ssh/
total 16
-rw------- 1 root root  399 Aug 22 22:37 authorized_keys

```

![image-20260822223934731.png](../../images/nginx/image-20260822223934731.png)
