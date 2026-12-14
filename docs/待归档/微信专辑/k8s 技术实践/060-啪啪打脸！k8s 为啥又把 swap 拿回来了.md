---
title: "啪啪打脸！k8s 为啥又把 swap 拿回来了"
author: "民工哥技术之路"
date: 2023-11-06
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247545703&idx=1&sn=29e7810d528c99eec021b6d9d3e42cbe&chksm=e918567bde6fdf6d5245de5cd32cbe192c898d8de645c3aecd92db8b21bd887035ae795b07a0#rd
tags: [wechat]
---
我们都知道swap的作用主要是将部分内存中匿名页置换到磁盘中，等到内存缺页异常的时候再交换回来，通过磁盘扩展内存空间。

看似是个好东西，但 k8s 却默认禁用了。![](060-啪啪打脸！k8s 为啥又把 swap 拿回来了/img_001.png)官方强烈建议在环境初始化时关闭 Swap 空间 。比如在进行 K8S 相关操作时，给予如下提示：

Running with swap on is not supported, please disable swap! or set --fail-swap-on flag to false

或者抛以下错误信息：

[ERROR Swap]: running with swap on is not supported. Please disable swap

主要有两个方面原因：

- 第一是因为性能问题，在生产环境我们经常会遇到容器性能突然降低的情况，查看原因后，大部分都是因为开启了swap导致的。swap看似解决了有限内存的问题，但这种通过时间换空间的做法也给性能带来了很大问题，尤其是在高并发场景中，很容易导致系统不稳定。
- 第二是因为k8s定义的资源模型中，CPU和内存都是确定的可用资源，在调度的时候都会考虑在内。比如，设置了内存设置了limit 2G，就代表最大可用内存是2G，而引入swap（cgroup支持swap限制）后这个模型就变得复杂了，而且需要结合Qos，swap的使用完全是由操作系统根据水位自行调节的，并不直接受kubelet管理。

默认是不允许，如果需要也确实可以打开，kubelet的`--fail-swap-on flag`可以控制：这个flag表示为：

```
Makes the Kubelet fail to start if swap is enabled on the node.
```

如果为true（默认值）就要求必须要关闭swap，false是表示即使宿主开启了swap，kubelet也是可以成功启动，但是pod是允许使用swap了，这部分代码因为经常出问题，所以直接swap在宿主上禁用会比较好。

然后没过一周 k8s 1.22 版本就发布，这个版本里面又把 swap 给整回来了，感觉啪啪啪打脸。不过这也正是技术的特点，随着时间的变化，有些东西现在看似是对的，但过了一段时间切换不同的场景，可能又有新的变化。![](060-啪啪打脸！k8s 为啥又把 swap 拿回来了/img_002.png)回到主题，大概是2017年的时候，Denis Gladkikh 提了一个issue ，说k8s 中使用 swap 会有很多问题，这个我们之前的文章也解释过，主要就是性能不稳定。所以k8s 就把swap给禁用了。

但后来某些场景中，发现swap 还是有些好处的：

- 1、cgroup v2 改进了内存管理算法，推荐使用swap，少量使用swap 能够更好地提高资源利用率 ；
- 2、想java 和nodejs 之类的程序，应用的初始化完全可以使用swap；
- 3、有些定时任务，并非常驻，如果一直保留在内存中，会增加内存的成本；
- 4、linux对SSD swap做了优化，性能已经很好了；
- 5、很多边缘设备的内存都是小于2G的，如果不用swap 内存不够。

可见，随着技术的发展，不同的场景中，还是需要灵活应用。

最后还是提醒一句，swap 毕竟只是一种折中的方案，并不能完全指望它解决内存问题。如果你在生产环境多次遇到性能抖动的问题的话，就会理解我这句话的意思了。

> *参考来源：https://www.toutiao.com/article/**7004340371606077984 https://www.toutiao.com/**article/6986225497222939149*
