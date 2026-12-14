---
title: "目前最简单的 ChatGPT 申请方法！！"
author: "民工哥技术之路"
date: 2023-02-27
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536256&idx=1&sn=f9918df8eae5c916cb64d6bfa3e4f302&chksm=e9182b9cde6fa28acb01e1c72c7399707df9d73942c2e85635d10a1010d788fbd7e23258111d#rd
tags: [wechat]
---
这段时间科技圈最火出圈的事件当属是 ChatGPT 的横空出世啦。

简单来讲，ChatGPT 就是一个极其智能的AI聊天机器人，能够像人类一样聊天交流，懂得也比咱们多，甚至能完成撰写邮件、视频脚本、文案、翻译、代码、客服、写论文等工作。

对小孩子来说也许稍显稚嫩，对大学生来说刚刚好，而对姬宝这样的社畜而言简直是降维打击。

这么牛叉的东西当然不少人想要尝试，不过问题也是一大堆，注册问题、网络问题、接码问题、IP问题等等，实在是很难倒腾明白。

所以今天姬宝就给大伙带来一个简单的申请使用 ChatGPT 方法，准备好迎接光荣的进化吧！![](187-目前最简单的 ChatGPT 申请方法！！/img_002.png)由于 ChatGPT 和Bing必应搜索是合作关系，所以新Bing使用的内核还是ChatGPT 所使用的 GPT3.5 AI模型升级版，比原生 ChatGPT 还要聪明强大点。

新版Bing搜索地址：bing.com/new

不过新版Bing搜索引擎还未正式开放使用，需要先申请通过方可加入，国内访问新版 Bing 搜索会被重定向到国区版，导致根本无法申请。

第一步，使用新版 Bing 当然需要打开微软家的 Edge 浏览器（Win10以上电脑自带），安装一个扩展插件「Header Editor」，在扩展商店中搜索「Header Editor」扩展，进行安装。![](187-目前最简单的 ChatGPT 申请方法！！/img_003.png)接下来在电脑桌面新建一个记事本文件，将以下代码粘贴进去：

```
{
  "request": [
    {
      "enable": true,
      "name": "bing-cn-to-www",
      "ruleType": "redirect",
      "matchType": "prefix",

      "pattern": "https://cn.bing.com",
      "exclude": "",
      "group": "bing-redirect",
      "isFunction": false,
      "action": "redirect",
      "to": "https://www.bing.com"
    }
  ],
  "sendHeader": [
    {
      "enable": true,
      "name": "bing",
      "ruleType": "modifySendHeader",
      "matchType": "regexp",
      "pattern": "^http(s?)://www\\.bing\\.com/(.*)",
      "exclude": "",
      "group": "bing-direct",
      "isFunction": false,
      "action": {
        "name": "x-forwarded-for",
        "value": "8.8.8.8"
      }
    }
  ],
  "receiveHeader": [],
  "receiveBody": []
}
```

粘贴完成后选择将文件另存为任意名称的json格式文件（如ab.json）。下面的 保存类型 选择为 “所有文件”，完成后点击下方的“保存” ，生成到桌面即可，如图所示。![](187-目前最简单的 ChatGPT 申请方法！！/img_004.png)之后将保存的json文件导入插件「Header Editor」中，导入步骤" 打开「Header Editor」的设置-导出和导入-导入-选择 json 文件-保存"。![](187-目前最简单的 ChatGPT 申请方法！！/img_005.png)这时再访问新版 Bing 就不会被重定向到CN版本了，注意此时还需要将相关语言设置为英文。![](187-目前最简单的 ChatGPT 申请方法！！/img_006.png)最后打开新版Bing，登录微软账户就可以申请加入 ChatGPT 体验计划啦，目前申请人数较多，需要等待大概4-6天时间。![](187-目前最简单的 ChatGPT 申请方法！！/img_007.png)若没有成功的，可以在设置中彻底删除 bing 相关的 Cookie，再输入网址重试即可。

> *来源：扩展迷EXTFANS*

![](187-目前最简单的 ChatGPT 申请方法！！/img_008.png)

![](187-目前最简单的 ChatGPT 申请方法！！/img_009.png)

[Linus 再发飙：这就是一堆垃圾！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536114&idx=1&sn=77b4f92dfcb1ccf7f54b47f7e2116cfe&chksm=e91828eede6fa1f8dd4ff78772c23e1a18a03c04fb6a8d690772550be7fc9fa789f060f0aa6d&scene=21#wechat_redirect)

[一个高性能、无侵入的性能监控工具，有点东西！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536084&idx=1&sn=65966126ca30a169bda7a32bbfd0b240&chksm=e91828c8de6fa1de8a1235805073be28db750ad8f23cc28fdcde6659ee68724216dbe7fbf9d9&scene=21#wechat_redirect)

[不愧是微软出品的工具！逆天啊。。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536043&idx=1&sn=91ebd6b052d1968d7648e2a5a27fdf8d&chksm=e91828b7de6fa1a19f53a95b48ca923e10723b5f6d8bc7f5cb63d6685c46d92322370c34a601&scene=21#wechat_redirect)

[万字总结！40 道 Nginx 经典面试题！（附答案）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535973&idx=1&sn=2e9371b3fe78570fa0fadb15967faea1&chksm=e9182879de6fa16f03edcae0ea9458b9a152ccfc62963d265a81dff9c89ae3d7fa0afab5cb93&scene=21#wechat_redirect)

[使用 VPN 你一定要了解这几个真相！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535947&idx=1&sn=af699b961ccdaa33d7f41e9671514f8f&chksm=e9182857de6fa1418ef62dd8045a7f4435de39860a165c2434c7442113fd7b4f4b85254d257c&scene=21#wechat_redirect)

[这些一夜爆火的国产软件，却被误以为是外国佬研发的](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247535878&idx=1&sn=59d2078ae142eb84a83729b482bf6555&chksm=e918281ade6fa10c0979b903e5c4ecb0fd80936b92cc97c0b9e2e3a666b0c26058f84ac9aba7&scene=21#wechat_redirect)

[死磕数据库系列（十五）：MySQL 存储过程、事务等语法、创建和使用](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247536114&idx=2&sn=1a9ad412bcad43880cc5f96d6f548402&chksm=e91828eede6fa1f849dafc31b54c3e3f2fab2536d1caa66741eeac545859e16de04073ea95a5&scene=21#wechat_redirect)

![](187-目前最简单的 ChatGPT 申请方法！！/img_010.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
