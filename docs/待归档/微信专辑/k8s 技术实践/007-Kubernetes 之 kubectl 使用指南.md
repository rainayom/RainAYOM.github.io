---
title: "Kubernetes 之 kubectl 使用指南"
author: "民工哥技术之路"
date: 2021-04-15
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247512031&idx=2&sn=bdf5928d387e22d023663add710c8abe&chksm=e918cac3de6f43d5ce403f1032034b81439740ab7c6a2421b3f18c3b56ec6676dd53f1398881#rd
tags: [wechat]
---
kubectl 是 Kubernetes 自带的客户端，可以用它来直接操作 [Kubernetes](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511786&idx=2&sn=a7d8593664ca65dd59753d9b5468696e&chksm=e918cbf6de6f42e0670d0d9531c2a4d98788dab74af28217d4bfa0762efaa6f11d3bf785a405&scene=21#wechat_redirect) 集群。

日常在使用 [Kubernetes](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511562&idx=2&sn=cc8aa9ddbf373a41af579186cd889574&chksm=e918cb16de6f42003fe7d8fdc623c246daf2beff249166e225e6fb5c045c88bd82d24f7673d7&scene=21#wechat_redirect) 的过程中，kubectl 工具可能是最常用的工具了，所以当我们花费大量的时间去研究和学习 [Kuernetes](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247511398&idx=2&sn=1447c3a9026dc8c364e38f3fa4ccdfbc&chksm=e918c87ade6f416c105add3e3669747898c7af09ee93cadc724e3916ede832b1d364949e9dd6&scene=21#wechat_redirect) 的时候，那么我们就非常有必要去了解下如何高效的使用它了。

![](007-Kubernetes 之 kubectl 使用指南/img_002.png)

从用户角度来说，kubectl 就是控制 Kubernetes 的驾驶舱，它允许你执行所有可能的 Kubernetes 操作；从技术角度来看，kubectl 就是 Kubernetes API 的一个客户端而已。

![](007-Kubernetes 之 kubectl 使用指南/img_003.png)

Kubernetes API 是一个 HTTP REST API 服务，该 API 服务才是 Kubernetes 的真正用到的用户接口，所以 [Kubernetes](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247509844&idx=2&sn=daa4fa549e9f139d0e16a14e79366a85&chksm=e918c248de6f4b5eb908c65748e916fd2cd2a3a422b0a61105b10c725f97a04771b3fe0a4d6b&scene=21#wechat_redirect) 通过该 API 进行实际的控制。这也就意味着每个 [Kubernetes](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504836&idx=3&sn=7caf359d1d02eeab1e5bc848cc6e8dd3&chksm=e918b6d8de6f3fce878aaedfd6d7370015b9c2b7a0c3210aa516ce1205a68689b88430d4ba0e&scene=21#wechat_redirect) 的操作都会通过 API 端点暴露出去，当然也就可以通过对这些 API 端口进行 HTTP 请求来执行相应的操作。所以，kubectl 最主要的工作就是执行 [Kubernetes](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507390&idx=2&sn=5887ec3021ce80e44a4c62e2253560a8&chksm=e918b8a2de6f31b45a71be736919c2a99f4ed2f77b48c10c7482bada97198f9a35682962e683&scene=21#wechat_redirect) API 的 HTTP 请求。

## 工具使用参数

```
get       #显示一个或多个资源
describe  #显示资源详情
create    #从文件或标准输入创建资源
update   #从文件或标准输入更新资源
delete   #通过文件名、标准输入、资源名或者 label 删除资源
log       #输出 pod 中一个容器的日志
rolling-update  #对指定的 RC 执行滚动升级
exec  #在容器内部执行命令
port-forward #将本地端口转发到 Pod
proxy   #为 Kubernetes API server 启动代理服务器
run     #在集群中使用指定镜像启动容器
expose   #将 SVC 或 pod 暴露为新的 kubernetes service
label     #更新资源的 label
config   #修改 kubernetes 配置文件
cluster-info #显示集群信息
api-versions #以”组/版本”的格式输出服务端支持的 API 版本
version       #输出服务端和客户端的版本信息
help         #显示各个命令的帮助信息
ingress-nginx  #管理 ingress 服务的插件(官方安装和使用方式)
```

## 使用相关配置

```
# Kubectl自动补全
$ source <(kubectl completion zsh)
$ source <(kubectl completion bash)

# 显示合并后的 kubeconfig 配置
$ kubectl config view

# 获取pod和svc的文档
$ kubectl explain pods,svc
```

## 创建资源对象

###### 分步骤创建

```
# yaml
kubectl create -f xxx-rc.yaml
kubectl create -f xxx-service.yaml

# json
kubectl create -f ./pod.json
cat pod.json | kubectl create -f -

# yaml2json
kubectl create -f docker-registry.yaml --edit -o json
```

###### 一次性创建

```
kubectl create -f xxx-service.yaml -f xxx-rc.yaml
```

###### 根据目录下所有的 yaml 文件定义内容进行创建

```
kubectl create -f <目录>
```

###### 使用 url 来创建资源

```
kubectl create -f https://git.io/vPieo
```

## 查看资源对象

###### 查看所有 Node 或 Namespace 对象

```
kubectl get nodes
kubectl get namespace
```

###### 查看所有 Pod 对象

```
# 查看子命令帮助信息
kubectl get --help

# 列出默认namespace中的所有pod
kubectl get pods

# 列出指定namespace中的所有pod
kubectl get pods --namespace=test

# 列出所有namespace中的所有pod
kubectl get pods --all-namespaces

# 列出所有pod并显示详细信息
kubectl get pods -o wide
kubectl get replicationcontroller web
kubectl get -k dir/
kubectl get -f pod.yaml -o json
kubectl get rc/web service/frontend pods/web-pod-13je7
kubectl get pods/app-prod-78998bf7c6-ttp9g --namespace=test -o wide
kubectl get -o template pod/web-pod-13je7 --template={{.status.phase}}

# 列出该namespace中的所有pod包括未初始化的
kubectl get pods,rc,services --include-uninitialized
```

###### 查看所有 RC 对象

```
kubectl get rc
```

###### 查看所有 Deployment 对象

```
# 查看全部deployment
kubectl get deployment

# 列出指定deployment
kubectl get deployment my-app
```

###### 查看所有 Service 对象

```
kubectl get svc
kubectl get service
```

###### 查看不同 Namespace 下的 Pod 对象

```
kubectl get pods -n default
kubectl get pods --all-namespace
```

## 查看资源描述

###### 显示 Pod 详细信息

```
kubectl describe pods/nginx
kubectl describe pods my-pod
kubectl describe -f pod.json
```

###### 查看 Node 详细信息

```
kubectl describe nodes c1
```

###### 查看 RC 关联的 Pod 信息

```
kubectl describe pods <rc-name>
```

## 更新修补资源

###### 滚动更新

```
# 滚动更新 pod frontend-v1
kubectl rolling-update frontend-v1 -f frontend-v2.json

# 更新资源名称并更新镜像
kubectl rolling-update frontend-v1 frontend-v2 --image=image:v2

# 更新 frontend pod 中的镜像
kubectl rolling-update frontend --image=image:v2

# 退出已存在的进行中的滚动更新
kubectl rolling-update frontend-v1 frontend-v2 --rollback

# 强制替换; 删除后重新创建资源; 服务会中断
kubectl replace --force -f ./pod.json

# 添加标签
kubectl label pods my-pod new-label=awesome

# 添加注解
kubectl annotate pods my-pod icon-url=http://goo.gl/XXBTWq
```

###### 修补资源

```
# 部分更新节点
kubectl patch node k8s-node-1 -p '{"spec":{"unschedulable":true}}'

# 更新容器镜像；spec.containers[*].name 是必须的，因为这是合并的关键字
kubectl patch pod valid-pod -p \
    '{"spec":{"containers":[{"name":"kubernetes-serve-hostname","image":"new image"}]}}'
```

###### Scale 资源

```
# Scale a replicaset named 'foo' to 3
kubectl scale --replicas=3 rs/foo

# Scale a resource specified in "foo.yaml" to 3
kubectl scale --replicas=3 -f foo.yaml

# If the deployment named mysql's current size is 2, scale mysql to 3
kubectl scale --current-replicas=2 --replicas=3 deployment/mysql

# Scale multiple replication controllers
kubectl scale --replicas=5 rc/foo rc/bar rc/baz
```

## 删除资源对象

###### 基于 xxx.yaml 文件删除 Pod 对象

```
# yaml文件名字按照你创建时的文件一致
kubectl delete -f xxx.yaml
```

###### 删除包括某个 label 的 pod 对象

```
kubectl delete pods -l name=<label-name>
```

###### 删除包括某个 label 的 service 对象

```
kubectl delete services -l name=<label-name>
```

###### 删除包括某个 label 的 pod 和 service 对象

```
kubectl delete pods,services -l name=<label-name>
```

###### 删除所有 pod/services 对象

```
kubectl delete pods --all
kubectl delete service --all
kubectl delete deployment --all
```

## 编辑资源文件

在编辑器中编辑任何 API 资源

```
# 编辑名为docker-registry的service
kubectl edit svc/docker-registry
```

## 直接执行命令

在寄主机上，不进入容器直接执行命令

###### 执行 pod 的 date 命令，默认使用 pod 的第一个容器执行

```
kubectl exec mypod -- date
kubectl exec mypod --namespace=test -- date
```

###### 指定 pod 中某个容器执行 date 命令

```
kubectl exec mypod -c ruby-container -- date
```

###### 进入某个容器

```
kubectl exec mypod -c ruby-container -it -- bash
```

## 查看容器日志

###### 直接查看日志

```
# 不实时刷新
kubectl logs mypod
kubectl logs mypod --namespace=test
```

###### 查看日志实时刷新

```
kubectl logs -f mypod -c ruby-container
```

## 常用命令总结

OpenSource: 总结的快捷键使用文档！

![](007-Kubernetes 之 kubectl 使用指南/img_004.png)

![](007-Kubernetes 之 kubectl 使用指南/img_004.png)

> *作者: Escape**链接: https://www.escapelife.site/posts/2b31e1a2.html*
