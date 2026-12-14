---
title: "K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路"
author: "民工哥技术之路"
date: 2022-09-19
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533219&idx=1&sn=f42722a1c569af776902d530cb57f37a&chksm=e91827bfde6faea9f5ca5d068ae0fc85560b2b48d42ab1d0b612208a063461c7dedb827e974b#rd
tags: [wechat]
---
## 概述

Horizontal Pod Autoscaler（HPA，Pod水平自动伸缩），根据平均 CPU 利用率、平均内存利用率或你指定的任何其他自定义指标自动调整 Deployment 、ReplicaSet 或 StatefulSet 或其他类似资源，实现部署的自动扩展和缩减，让部署的规模接近于实际服务的负载。HPA不适用于无法缩放的对象，例如DaemonSet。

官方文档：https://kubernetes.io/zh-cn/docs/tasks/run-application/horizontal-pod-autoscale/

实际生产中，一般使用这四类指标：

- Resource metrics——CPU核 和 内存利用率指标。
- Pod metrics——例如网络利用率和流量。
- Object metrics——特定对象的指标，比如Ingress, 可以按每秒使用请求数来扩展容器。
- Custom metrics——自定义监控，比如通过定义服务响应时间，当响应时间达到一定指标时自动扩容。

## 安装 metrics-server

###### HAP 前提条件

默认情况下，Horizontal Pod Autoscaler 控制器会从一系列的 API 中检索度量值。集群管理员需要确保下述条件，以保证 HPA 控制器能够访问这些 API：

- 对于资源指标，将使用 metrics.k8s.io API，一般由 metrics-server 提供。它可以作为集群插件启动。
- 对于自定义指标，将使用 custom.metrics.k8s.io API。它由其他度量指标方案厂商的“适配器（Adapter）” API 服务器提供。检查你的指标管道以查看是否有可用的 Kubernetes 指标适配器。
- 对于外部指标，将使用 external.metrics.k8s.io API。可能由上面的自定义指标适配器提供。

###### Kubernetes Metrics Server：

- Kubernetes Metrics Server 是 Cluster 的核心监控数据的聚合器，kubeadm 默认是不部署的。
- Metrics Server 供 Dashboard 等其他组件使用，是一个扩展的 APIServer，依赖于 API Aggregator。所以，在安装 Metrics Server 之前需要先在 kube-apiserver 中开启 API Aggregator。
- Metrics API 只可以查询当前的度量数据，并不保存历史数据。
- Metrics API URI 为 /apis/metrics.k8s.io/，在 k8s.io/metrics 下维护。
- 必须部署 metrics-server 才能使用该 API，metrics-server 通过调用 kubelet Summary API 获取数据。

###### 开启 API Aggregator

```
# 添加这行
# --enable-aggregator-routing=true
### 修改每个 API Server 的 kube-apiserver.yaml 配置开启 Aggregator Routing：修改 manifests 配置后 API Server 会自动重启生效。
cat /etc/kubernetes/manifests/kube-apiserver.yaml
```

![](055-K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路/img_002.png)

###### 开始安装 metrics-server

GitHub地址：https://github.com/kubernetes-sigs/metrics-server/releases

下载

```
wget https://github.com/kubernetes-sigs/metrics-server/releases/download/metrics-server-helm-chart-3.8.2/components.yaml
```

修改

```
...
  template:
    metadata:
      labels:
        k8s-app: metrics-server
    spec:
      containers:
      - args:
        - --cert-dir=/tmp
        - --secure-port=4443
        - --kubelet-preferred-address-types=InternalIP,ExternalIP,Hostname
        - --kubelet-use-node-status-port
        - --kubelet-insecure-tls                    #   加上该启动参数，不加可能会报错
        image: registry.aliyuncs.com/google_containers/metrics-server:v0.6.1   # 镜像地址根据情况修改
        imagePullPolicy: IfNotPresent
...
metrics-server pod无法启动，出现日志unable to fully collect metrics: ... x509: cannot validate certificate for because ... it doesn't contain any IP SANs ...
```

解决方法：在`metrics-server`中添加`--kubelet-insecure-tls`参数跳过`证书校验`

![](055-K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路/img_003.png)

###### 开始安装

```
kubectl apply -f components.yaml
kubectl get pod -n kube-system | grep metrics-server
# 查看
kubectl get pod -n kube-system | grep metrics-server
# 查看node和pod资源使用情况
kubectl top nodes
kubectl top pods
```

![](055-K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路/img_004.png)

## Horizontal Pod Autoscaler 工作原理

###### 原理架构图

![](055-K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路/img_005.png)

- 自动检测周期由 `kube-controller-manager` 的 `--horizontal-pod-autoscaler-sync-period` 参数设置（默认间隔为 15 秒）。
- metrics-server 提供 metrics.k8s.io API 为pod资源的使用提供支持。
- 15s/周期 -> 查询metrics.k8s.io API -> 算法计算 -> 调用scale 调度 -> 特定的扩缩容策略执行。

###### HPA扩缩容算法

从最基本的角度来看，Pod 水平自动扩缩控制器根据当前指标和期望指标来计算扩缩比例。

```
期望副本数 = ceil[当前副本数 * (当前指标 / 期望指标)]
```

###### 扩容

如果计算出的扩缩比例接近 1.0, 将会放弃本次扩缩, 度量指标 / 期望指标接近1.0。

###### 缩容

冷却/延迟: 如果延迟（冷却）时间设置的太短，那么副本数量有可能跟以前一样出现抖动。默认值是 5 分钟（5m0s）--horizontal-pod-autoscaler-downscale-stabilization

###### 特殊处理

- 丢失度量值：缩小时假设这些 Pod 消耗了目标值的 100%， 在需要放大时假设这些 Pod 消耗了 0% 目标值。这可以在一定程度上抑制扩缩的幅度。
- 存在未就绪的pod的时候：我们保守地假设尚未就绪的 Pod 消耗了期望指标的 0%，从而进一步降低了扩缩的幅度。
- 未就绪的 Pod 和缺少指标的 Pod 考虑进来再次计算使用率。如果新的比率与扩缩方向相反，或者在容忍范围内，则跳过扩缩。否则，我们使用新的扩缩比例。指定了多个指标， 那么会按照每个指标分别计算扩缩副本数，取最大值进行扩缩。

###### HPA 对象定义

```
apiVersion: autoscaling/v2beta2
kind: HorizontalPodAutoscaler
metadata:
  name: nginx
spec:
  behavior:
  scaleDown:
    policies:
    - type: Pods
      value: 4
      periodSeconds: 60
    - type: Percent
      value: 10
      periodSeconds: 60
    stabilizationWindowSeconds: 300
  
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: nginx
  minReplicas: 1
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 50
```

HPA对象默认行为

```
behavior:
  scaleDown:
    stabilizationWindowSeconds: 300
    policies:
    - type: Percent
      value: 100
      periodSeconds: 15
  scaleUp:
    stabilizationWindowSeconds: 0
    policies:
    - type: Percent
      value: 100
      periodSeconds: 15
    - type: Pods
      value: 4
      periodSeconds: 15
    selectPolicy: Max
```

## 示例演示

###### 编排yaml

```
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: hap-nginx
spec:
  maxReplicas: 10 # 最大扩容到10个节点（pod）
  minReplicas: 1 # 最小扩容1个节点（pod）
  metrics:
  - resource:
      name: cpu
      target:
        averageUtilization: 40 # CPU 平局资源使用率达到40%就开始扩容，低于40%就是缩容
        # 设置内存
        # AverageValue：40
        type: Utilization
    type: Resource
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: hap-nginx
---
apiVersion: v1
kind: Service
metadata:
  name: hap-nginx
spec:
  type: NodePort
  ports:
    - name: "http"
      port: 80
      targetPort: 80
      nodePort: 30080
  selector:
    service: hap-nginx
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hap-nginx
spec:
  replicas: 1
  selector:
    matchLabels:
      service: hap-nginx
  template:
    metadata:
      labels:
        service: hap-nginx
    spec:
      containers:
        - name: hap-nginx
          image: nginx:latest
          resources:
            requests:
              cpu: 100m
              memory: 100Mi
            limits:
              cpu: 200m
              memory: 200Mi
```

主要参数解释如下：

- scaleTargetRef：目标作用对象，可以是Deployment、ReplicationController或ReplicaSet。
- minReplicas和maxReplicas：Pod副本数量的最小值和最大值，系统将在这个范围内进行自动扩缩容操作，并维持每个Pod的内存使用率为40%，这个值就是上面设置的阈值averageUtilization。
- metrics：目标指标值。在metrics中通过参数type定义指标的类型；通过参数target定义相应的指标目标值，系统将在指标数据达到目标值时（考虑容忍度的区间，见前面算法部分的说明）触发扩缩容操作。
- 对于CPU使用率，在target参数中设置averageUtilization定义目标平均CPU使用率。
- 对于内存资源，在target参数中设置AverageValue定义目标平均内存使用值。

###### 执行

```
kubectl apply -f test.yaml
```

###### 使用 ab 工具进行压测

进入apache官网 http://httpd.apache.org/ 下载apache即可，或者直接通过yum安装apache都行，这里选择最简单的方式yum安装

```
yum install httpd -y
```

开始压测

```
ab -n 100000 -c 800 http://local-168-182-112:30080/

#-c：并发数
#-n：总请求数
```

![](055-K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路/img_006.png)![](055-K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路/img_007.png)

从上图发现已经实现了根据CPU 动态扩容了，关于更多 HAP相关的知识点，可以先查看官方文档。

> 来源：cnblogs.com/liugp/p/16654341.html

![](055-K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路/img_008.png)

![](055-K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路/img_009.png)

[政府机构 5000 万台电脑将替换为国产 Linux ！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533218&idx=1&sn=752f50fac8a1effa2ea84ad18b953b5c&chksm=e91827bede6faea8f61826dd623553304bc375d09a1b0d37129eb9ed14662cd9759a5a97d7f3&scene=21#wechat_redirect)

[Oracle 惨不忍睹！！！连续三个月暴跌。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533217&idx=1&sn=74489839474c9c338379a2defe41e665&chksm=e91827bdde6faeab617324b60833cdb56a88ab3c939bbe8eb1a0261679b5fcfe6d202ddffede&scene=21#wechat_redirect)

[这个牛逼的国产低代码生成器！现在开源了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533216&idx=1&sn=48273eadfab657fadc2a4f94bc827c20&chksm=e91827bcde6faeaa05e75828a620b8fa2310a50fa6d76f26a3d4cc5a6f58a07f750e152eaedf&scene=21#wechat_redirect)

[SSH只能用于远程Linux主机？那说明你见识太小了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533183&idx=1&sn=20fb04b72870477f56672e7eea047583&chksm=e9182763de6fae759cba9eca175a6b6839a1a33e0f2772a983b744a7f8e99527317816eb0b72&scene=21#wechat_redirect)

[领导：谁再用Redis过期监听实现关闭订单，立马滚蛋](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533126&idx=1&sn=2dc1db16c0f903032430c00a97bcef1f&chksm=e918275ade6fae4c4614e15bd29f04f6f0c69670a5a50be8495266d525451d30e392c4208d29&scene=21#wechat_redirect)

[Linux 安装包管理工具中文手册！别再说不会了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533125&idx=1&sn=cb74bc6b2926e1abc92be2691cd18482&chksm=e9182759de6fae4f1cf2dedaa89259c7334dbf2de153f8362e9c6ef0393bb0708d4035ad2448&scene=21#wechat_redirect)

![](055-K8s pod 动态弹性扩缩容（HPA ）部署！步骤齐全，少走坑路/img_010.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
