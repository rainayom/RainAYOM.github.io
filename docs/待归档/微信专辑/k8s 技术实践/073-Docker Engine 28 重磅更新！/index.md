---
title: "Docker Engine 28 重磅更新！"
author: "民工哥技术之路"
date: 2025-03-12
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247568416&idx=1&sn=90ca5256579d66bbb48c77c2fd210154&chksm=e919a93cde6e202afc4139f060111d40150cae5db3c98e49eabe5d02f4006d897bc4078d3761#rd
tags: [wechat]
---
Docker Engine 28 重磅更新！

Docker Engine 28带来了多项更新，主要涵盖了容器网络安全和实用性功能等方面。

在Docker Engine 28之前，如果宿主机的防火墙设置较为宽松，未公开的端口在特定条件下仍可能被访问，这可能导致本地网络漏洞被利用。从Docker Engine 28开始，所有未公开的端口默认被阻止，这一改变有效防止了此类安全风险。

大多数单机Docker用户在升级后，安全性将自动提升，无需额外配置。而Docker Desktop用户则不受影响，因为其内部网络机制本就包含了未公开端口的保护措施。

#### 新增功能

**Linux内核支持ipset**：Docker Engine 28明确要求Linux内核支持ipset，以便更好地管理新的网络过滤规则。

**--mount支持直接挂载镜像子路径**：开发者现在可以使用`docker run --mount type=image,image-subpath=[subpath] ...`命令，直接从镜像挂载整个路径到容器内，从而简化文件访问和管理。

**docker images --tree增强显示本地镜像关系**：`docker images --tree`命令新增了树状结构的详细元数据，方便用户可视化本地镜像的层级关系。

**docker load/save/history支持--platform参数**：现在可以在多架构镜像（multi-arch images）上指定单一平台进行操作，例如`docker save --platform linux/amd64 -o myimage.tar myimage`。这一功能使得跨架构的Docker镜像管理更加高效。

#### 优化与修复

**桥接网络连接速度提升**：Docker Engine 28对桥接网络连接进行了优化，提高了容器间的网络性能。

**命令行为一致性增强**：例如`docker export`等命令的行为在不同环境下更加一致，减少了不稳定情况的发生。

**Windows用户管理容器方式改进**：Windows用户现在可以选择让Docker以子进程（child process）方式管理容器，这一改变有助于提高容器的运行稳定性。

**网络通信稳定性提升**：当容器启动时，会自动广播ARP或邻居通告（neighbor advertisements），确保IP地址正确关联到新MAC地址，从而提升了网络通信的稳定性。
