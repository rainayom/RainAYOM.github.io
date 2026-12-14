---
title: "实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了"
author: "民工哥技术之路"
date: 2020-01-18
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491633&idx=1&sn=4f866e35101e752fac48b6f3b976ca21&chksm=e918852dde6f0c3b7b31d7fc0561dbc6093dc065567c96db39f347dd1f0a7d54d810c545fdc2#rd
tags: [wechat]
---
> 转自量子位，作者晓查，郭一璞

如果你对自己手速和市面上的各种 “加速包” 都没什么信心的话，不妨试试用程序员的手段抢票？

况且，[12306 官方宣布屏蔽了一大批付费抢票软件](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491391&idx=3&sn=58e0fff2f1f6fddd4c4a47a5bef6ec5d&chksm=e91b7a23de6cf335aa4fa48ba3d3878b7ddf332110a4baf5779be50ed41338e718457f76fdac&scene=21#wechat_redirect)，这也意味着你即使给这些软件付了会员费，也依旧抢不到票。

所以只能回到最初的手动抢票？No！No！No！

GitHub 上有两个 “年经” 项目，每到春运前一段时间，就会定时定点的登顶热榜，助力一代又一代程序员和姿势丰富的非程序员们抢票回家。

![](027-实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了/img_002.jpeg)

那么，这两个项目究竟怎么用？好不好用？

和手动抢票、第三方软件抢票比起来优势是否明显？

安装使用过程中，会不会遇到不可名状的 bug？

今天为大家一一横评。

# 霸占热榜的两个项目

排在 GitHub 热榜第 1 的项目名字简单粗暴，就直接叫 12306，已经有 21300 星，来自 ID 为 testerSunshine 的作者。

testerSunshine 的 12306 项目可以自动登录用户账户，能卡点抢票，也能捡漏候补，抢到票后会通过邮件进行通知。

排在热榜第 2 位的，叫做 py12306，目前已有 8300 星，今年初就已经非常火了。

# 我该选哪个抢票软件

那么整体来看，这两款开源软件，哪个更好用呢？

py12306 从去年开始就已经被大家广泛使用，其优点是设置比较简洁，甚至还有图形界面。但是它在验证码登录过程中容易出现下载失败的情况，如果把打码接口从 free 换成 “若快” 平台，还需要充值。

![](027-实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了/img_003.jpeg)

如果你对运行代码一无所知，建议使用 py12306.

testerSunshine 的 12306 插件设置比较复杂，自动获取 cookie 经常失败，因此需要手动填写，这一点比不上 py12306；但是它自带了开发者的 12306 图片识别模型，我们可以在本地完成图片识别码的登录过程。

从实际使用效果来看，我们更推荐 testerSunshine 的 12306，目前它在 GitHub 上的高人气，也反映的用户们的选择。

# 测评细节 & 使用教程

两个抢票插件的关键都在配置文件的修改：testerSunshine/12306 的关键在于 TickerConfig.py，而 py12306 的关键在于 env.py。

## 热榜第一：12306

我们先开始测试现在趋势榜第一的 12306，先将项目复制到本地：

```
git clone https://github.com/testerSunshine/12306cd 12306
```

再安装依赖项，为了避免多 python 环境产生问题，建议以 root 用户方式安装：

```
pip3 install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

下面到了整个过程最关键的环节，配置 TickerConfig.py 文件，这一步将决定你的成败！非常重要！

看到配置文件里一长串字符，你是不是觉得很头疼呢？我们经过测试，找到了其中的几个关键点：

1、如果你没有抢到票，寄希望于其他人退票后捡漏，令 TICKET_TYPE = 2，否则设置为 1；

```
# 刷票模式：1=刷票 2=候补+刷票TICKET_TYPE = 1
```

2、STATION_TRAINS可以填入一串你想要抢的车次，比如北京到合肥方向，你想购买 G267、G29 次列车，就设置为 STATION_TRAINS = [“G267”, “G29”]，中间用逗号隔开，不填写等于抢当日全部车次；

```
# 出发日期(list) "2018-01-06", "2018-01-07"STATION_DATES = ["2020-01-30"]# 填入需要购买的车次(list)，"G1353"# 修改车次填入规则，注：(以前设置的车次逻辑不变)，如果车次填入为空，那么就是当日乘车所有车次都纳入筛选返回# 不填车次是整个list为空才算，如果不是为空，依然会判断车次的，这种是错误的写法 [""], 正确的写法STATION_TRAINS = ["G267","G29"]
```

3、STATION_DATES填入你出发的日期，这一步不难；

4、出发站 FROM_STATION 和到达站 TO_STATION 不必精确到具体的站，只需填入城市，除非你想从特定站点出发；

```
# 出发城市，比如深圳北，就填深圳就搜得到FROM_STATION = "北京"# 到达城市 比如深圳北，就填深圳就搜得到TO_STATION = "合肥"
```

5、乘车人填入你 12306 账号中常用联系人的姓名，比如 TICKET_PEOPLES = [“张三”]，如果没有，需要登录 12306 手动添加；

```
# 乘车人(list) 多个乘车人ex:# "张三",# "李四"TICKET_PEOPLES = ["李雷","韩梅梅"]
```

6、填入你的 12306 账户名和密码；

```
# 12306登录账号USER = "Lilei"PWD = "123456"
```

7、如果不需要邮箱和 Server 酱提醒，请把 EMAIL_CONF 和 SERVER_CHAN_CONF 的第一项都设置为 False；

8、开放抢票时间根据自己车次填入，可以提前几秒，比如下午一点开发抢票，则填入 OPEN_TIME = “12:29:57” ；

```
# 预售放票时间, 如果是捡漏模式，可以忽略此操作OPEN_TIME = "12:29:57"
```

9、cookie 设置这一步尤为关键，经过我们实测，COOKIE_TYPE 设置为 1 或 2 都有些问题，建议设置为 3；

```
# 1=使用selenium获取devicesID# 2=使用网页端/otn/HttpZF/logdevice获取devicesId，这个接口的算法目前可能有点问题，如果登录一直302的请改为配置1# 3=自己打开浏览器在headers-Cookies中抓取RAIL_DEVICEID和RAIL_EXPIRATION，这个就不用配置seleniumCOOKIE_TYPE = 3
```

10、上一步设置为 3 以后，还需要手动设置后面的两个参数 RAIL_EXPIRATION和RAIL_DEVICEID。

```
# 如果COOKIE_TYPE=3, 则需配置RAIL_EXPIRATION、RAIL_DEVICEID的值RAIL_EXPIRATION = "1577327361278"RAIL_DEVICEID = "jFAKbAeAInPnm0pAdqdCNG0ID_dU6SW6L8gaX7zDEewcWVJC5w7nTSw63oMK9sd9c6FcdhyDMsuVUV4aknfXwzHhO8c_Z-nLU4W8F4_gj_HlrOrsrR29U82HR4pnMRqoRFBKuCZ3tKAgQrhuYnR5RWsBCe5g7goV"# RAIL_EXPIRATION = "1577034103293"# RAIL_DEVICEID = "CDno29Erc_Pf3FSXb4dzq-Op64EhWrsi5yUZKVIKR1MAfYo2qFlCeXD8VkexY7_1qg-ClV-fE8j9jgVlPZxRh3wVc2iqLe_5A8sdr62qZx4B22JPF8lFCjpgTKZ5ODW90HJd5tiQsJ1KR9nOqHRxHj1FT5LEIwfw"
```

如何找到这两个参数？先用 Chrome 浏览器打开 12306.cn，点击网站地址左边的 “锁形” 图标：再点击下发的 Cookie

![](027-实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了/img_004.jpeg)

接着会出现一组 Cookie，选择来自 12306.cn 的 Cookie：

![](027-实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了/img_005.jpeg)

看到 RAIL_EXPIRATION和RAIL_DEVICEID两个参数，点击它，将内容里的一串字符复制到配置文件中。

![](027-实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了/img_006.jpeg)

需要注意的是 RAIL_DEVICEID 参数很长，可能显示不全，请完整复制。

至此，准备工作已全部完成，启动前请先筛选 cdn，这点很重要！

```
python3 run.py c
```

接着启动服务：

```
python3 run.py r
```

接着它会提出登录成功，并列出当日所有相关车次信息，然后开始抢票：

![](027-实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了/img_007.jpeg)

抢票成功后，这个软件不能帮你完成支付，你还需要在手机或者电脑上登录 12306 网站，在 30 分钟内完成支付动作，否则你辛辛苦苦抢的票就没了。

![](027-实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了/img_008.jpeg)

## 热榜第二：py12306

py12306 的安装方式与前者类似：

```
git clone https://github.com/pjialin/py12306cd py12306pip3 install -r requirements.txt
```

然后修改配置文件，现更改后缀名

```
cp env.py.example env.py
```

默认配置文件中需要修改的选项有：

1、你的 12306 账户和密码；

```
# 12306 账号USER_ACCOUNTS = [# 目前已支持仅查询，不下单，屏蔽掉下面的账号即可{'key': 'lilei', # 如使用多个账号 key 不能重复'user_name': 'Lilei','password': '123456'},
```

2、查询任务 QUERY_JOBS 中的各项参数，包括出发日期 left_dates、出发站 left 和到达站 arrive、乘客姓名 members、坐席 seats、车次 train_numbers；

```
# 查询任务QUERY_JOBS = [{# 'job_name': 'bj -> yl', # 任务名称，不填默认会以车站名命名，不可重复'account_key': 0, # 将会使用指定账号下单'left_dates': [ # 出发日期 :Array"2020-01-22",],'stations': { # 车站 支持多个车站同时查询 :Dict or :List'left': '北京','arrive': '合肥',},'members': [ # 乘客姓名，会根据当前账号自动识别乘客类型 购买儿童票 设置两个相同的姓名即可，程序会自动识别 如 ['张三', '张三']"李雷","韩梅梅"#在姓名前加*表示学生购买成人票# 7, # 支持通过序号确定唯一乘客，序号查看可通过 python main.py -t 登录成功之后在 runtime/user/ 下找到对应的 用户名_passengers.json 文件，找到对应的 code 填入],'allow_less_member': 0, # 是否允许余票不足时提交部分乘客'seats': [ # 筛选座位 有先后顺序 :Array# 可用值: 特等座, 商务座, 一等座, 二等座, 软卧, 硬卧, 动卧, 软座, 硬座, 无座'二等座'],'train_numbers': [ # 筛选车次 可以为空，为空则所有车次都可以提交 如 [] 注意大小写需要保持一致"G267",],'except_train_numbers': [ # 筛选车次，排除车次 train_numbers 和 except_train_numbers 不可同时存在],'period': { # 筛选时间'from': '00:00','to': '24:00'}},
```

接着运行程序：

```
python3 main.py
```

如果你不善于使用命令行模式，还可以使用图形界面观察抢票任务。

将配置中的 WEB_ENABLE 打开，启动程序后访问当前主机地址 + 端口号 (默认 8008) 即可，然后在浏览器中输入 http://127.0.0.1:8008。

![](027-实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了/img_009.jpeg)

现在，就可以让程序帮你抢票啦。

不过，抢票软件并非万能，巧 coder 难为无票之炊，除了技术，你可能还需要一点点运气。

# 传送门

testerSunshine/12306

https://github.com/testerSunshine/12306

py12306

https://github.com/pjialin/py12306

关注**「****民工哥技术之路」**微信公众号对话框回复关键字：**1024**可以获取一份最新整理的 **2TB** 技术干货：包括系统运维、数据库、redis、MogoDB、电子书、Java基础课程、Java实战项目、架构师综合教程、架构师实战项目、大数据、Docker容器、ELK Stack、机器学习、BAT面试精讲视频等。

**精彩文章推荐：**

[可怕！这些第三方软件居然可以删除我微信好友｜小年红包](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491615&idx=1&sn=e47a7516cbd4854617d4ef7b389dd113&chksm=e9188503de6f0c157622ebe2f048d729cd90c4a151077a19e02e4ee1bcb01ad5b2782cc5ab6a&scene=21#wechat_redirect)

[打破垄断！国产统一操作系统UOS 20正式版发布！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491590&idx=1&sn=7dc6c011e80a80942c8feaf893fc0993&chksm=e918851ade6f0c0ca7f285c309a8e5bb04770dffe8822633796790462bfac26aadc2ad223a62&scene=21#wechat_redirect)

[公司年会这么多，这家最可怕！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491568&idx=1&sn=b23b5f8ba24ad4835c0a9bd237decb89&chksm=e91b7aecde6cf3fa8fe4c5c2b7c00973752c66e32701ee78bec6ab5cc284fea1dd8731ce1b34&scene=21#wechat_redirect)

[12306的“官方捡漏神器”，你居然还不知道？！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491543&idx=1&sn=940320b2eaa63498b2016251ef536410&chksm=e91b7acbde6cf3dd9a4f4c3f9fdfc4944e885ac47ce8508f197af60cb118b4c9aab2dc280196&scene=21#wechat_redirect)

[10款最佳的MySQL GUI工具，DBA必备神器！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491590&idx=2&sn=e0560bd6bcdd18a9e5febc9f499e7c70&chksm=e918851ade6f0c0c46caf7e6e6d2e49c04532e978c88b65062b38ca225b6ebdcaaf13b79757e&scene=21#wechat_redirect)

[腾讯QQ正式宣布：支持微信直接转账到QQ](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247491568&idx=2&sn=985ee426e760c4bd8c0604c4f30cfcaa&chksm=e91b7aecde6cf3fa06af1e811c00b4f8de33d2d58e1e90e293a7c296b1aa97bdacabb17c976c&scene=21#wechat_redirect)

![](027-实测两款 GitHub 开源抢票插件，所有坑都帮你踩过了/img_010.jpeg)

**点击【****阅读原文****】发现更多精彩**

******************觉得好看，请点这************************************里************************************↓********↓****************↓**************************
