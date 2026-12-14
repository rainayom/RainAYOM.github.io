---
title: "一款功能强大的 IP 查询工具！开源，放心用"
author: "民工哥技术之路"
date: 2022-09-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533467&idx=1&sn=915865da4df5bb7ccb35eadcb058cfcb&chksm=e9182687de6faf91751ccad849919b205a920fd6238763585284166f6508ba82930e1d08ea37#rd
tags: [wechat]
---
## Fav-up

Fav-up 是一款功能强大的IP查询工具，该工具可以通过Shodan和Favicon（网站图标）来帮助研究人员查询目标服务或设备的真实IP地址。

## 工具安装

首先，该工具需要本地设备安装并部署好Python 3环境。然后广大研究人员需要使用下列命令将该项目源码克隆至本地：

```
git clone https://github.com/pielco11/fav-up.git
```

接下来， 运行下列命令安装好Fav-up所需的依赖组件：

```
pip3 install -r requirements.txt
```

除此之外，你还需要一个Shodan API密钥！

## 工具使用

###### 命令行接口

首先，你需要确定如何传递你的API密钥：

```
-k或—key：#向stdin传递密钥
-kf或—key-file：#传递获取密钥的目标文件名
-sc或—shodan-cli：#从Shodan命令行接口获取密钥
```

配置好密钥之后，我们就能够以下列几种不同方式使用Fav-up了：

```
-f或—favicon-file：#在本地存储的需要查询的Favicon网站图标文件
-fu或—favicon-url：#无需在本地存储Favicon网站图标，但是需要知道目标图标的实际URL地址
-w或—web：#如果你不知道Favicon网站图标的实际URL，可以直接传递目标站点地址
-fh或—favicon-hash：#在全网搜索Favicon网站图标哈希
```

你可以指定包含了Favicon网站图标的URL和域名的输入文件，或者直接提供Favicon网站图标的本地存储路径：

```
-fl或—favicon-list：#文件包含所有待查询Favicon网站图标的完整路径
-ul或—url-list：#文件包含所有待查询Favicon网站图标的完整URL地址
-wl或—web-list：
```

当然了，你也可以将搜索结果存储至一个CSV/JSON文件中：

```
-o或—output：#指定数据输出文件和格式，比如说csv，它会将存储结果存储至一个CSV文件中
```

## 工具使用样例

###### Favicon-file

```
python3 favUp.py --favicon-file favicon.ico -sc
```

###### Favicon-url

```
python3 favUp.py --favicon-url https://domain.behind.cloudflare/assets/favicon.ico -sc
```

###### Web

```
python3 favUp.py --web domain.behind.cloudflare -sc
```

###### 作为模块导入使用

```
from favUp import FavUp

f = FavUp()          

f.shodanCLI = True

f.web = "domain.behind.cloudflare"

f.show = True

f.run()

for result in f.faviconsList:

    print(f"Real-IP: {result['found_ips']}")

print(f"Hash: {result['favhash']}")
```

###### 所有属性

![](assets/img_002.png)

###### 工具使用截图

![](assets/img_003.png)![](assets/img_004.png)

链接：https://github.com/pielco11/fav-up

![](assets/img_005.png)

![](assets/img_006.png)

[如何在60秒内优化提升Linux性能？只有2%的人知道](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533405&idx=1&sn=00530defac817af4c59cd0ac18c2e920&chksm=e9182641de6faf5700409fccd492ae7a3baf1c696e6c19566245dd38542e87ebadf3ce034c90&scene=21#wechat_redirect)

[一个网站部署的详细流程！步骤齐全！少走坑路](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533404&idx=1&sn=263003f6e46a3aa20a19c873c7c239fd&chksm=e9182640de6faf56182ba88684d9dac0cf230b94cada0812525425c445a63cbae62264358c3e&scene=21#wechat_redirect)

[国产操作系统成了！装机量已超 3 亿台](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533347&idx=1&sn=68e43b2a4d04fc3e81feb87c49bf4bc1&chksm=e918263fde6faf29afa9b43e58eff04bec6deaa265160d3dce7538442350625098d750ca8cc3&scene=21#wechat_redirect)

[杀疯了！深圳虾皮光速大裁员！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533346&idx=1&sn=dc6637495d96276ef416c215e0955fd8&chksm=e918263ede6faf28333e348f56b569a6b572a0a05ca1245f2ae24683008de2246fcf21674e98&scene=21#wechat_redirect)

[超牛逼！这款开源性能监控工具真强大~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533289&idx=1&sn=dee417114c7788b7592fdc833b682ff8&chksm=e91827f5de6faee37b4c2f0905eb0d622886e0a4aed37c7e1e7da4ac8060f70f5ec6990b497b&scene=21#wechat_redirect)

[神器！你不可错过的几款超牛逼终端工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533263&idx=1&sn=06f3742ecb32f8e8902153b3362cafc6&chksm=e91827d3de6faec54aeb90a9fef5ca8fa32107ef01507ef7074dd10301f1cd9185857224245c&scene=21#wechat_redirect)

[7 款颜值超高的 Linux 操作系统，帅爆了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247533247&idx=1&sn=2b6b4bc4ca29f50baeb221fc0e69fb7d&chksm=e91827a3de6faeb5253f7d1fe7194d2734df0e07f6759912e31cac5e274c4e00dfb447864a55&scene=21#wechat_redirect)

![](assets/img_007.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
