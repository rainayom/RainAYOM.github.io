---
title: "每天学一个 Linux 命令（38）：vi/vim"
author: "民工哥技术之路"
date: 2021-02-05
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507677&idx=3&sn=caf553401c93052b49780bfdec0afa96&chksm=e918bbc1de6f32d7941cff5c9fcedb971a6c2372b6e253fcf3f3e16445975a3dc9ff0515ccfe#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

## 命令简介

vi/vim 命令是功能强大的纯文本编辑器。![](assets/img_002.png)vim 是 vi 的加强版，比vi更容易使用。vim编辑器是Unix系统和Linux系统中最标准的编辑器，功能非常强大。它可以执行查找、删除、替换、输出多种文本操作方式。因此，学习vim编辑器也是学习Linux系统过程中比较重要的一个基础部分。

vim编辑器有三种模式，分别如下

```
#命令模式
此种模式下，可能通过移动光标，对字符或行进行删除操作。
#插入模式
在命令模式下，按键盘上字母“i”键即可进行插入模式，只有在此模式下才可以进行文字、字符的输入操作，按“ESC”键退出插入模式（返回命令模式）。
#底行模式
对文件保存或退出，以及设置编辑环境。
```

![](assets/img_003.png)

```
语法格式
```

```
vi/vim [选项] [文件]
vi/vim [OPTION] [FILE]
```

## 选项说明

```
+<行号>  #从指定行号的行开始显示文本内容
-b  #以二进制模式打开文件，用于编辑二进制文件和可执行文件
-c<指令>  #多个文件时，先完成第一文件操作，然后再执行指定的指令动作
-d  #以diff模式打开文件，当多个文件编辑时，显示文件差异部分
-l  #使用lisp模式
-m  #取消写文件功能
-M  #关闭修改功能
-n  #不使用缓存功能
-o<文件数目>  #指定同时打开文件的数量
-R  #以只读方式打开文件
-s  #安静模式
```

## vi/vim的基本操作

### 命令模式下光标的移动方法

```
Ctrl+f #屏幕向下移动一页，相当于Page Down
Ctrl+b #屏幕向上移动一页，相当于Page Up
0（数字） #移动到行首位置
$    #移动到行尾位置
gg #移动到第一行
G   #移动到最后一行，与Shift+g功能相同
n<Enter> #光标向下移动n行（n为数字）
```

### 命令模式下搜索与查找

```
/word  #向下查找匹配名为word的字符串
?word  #向上查找匹配名为word的字符串
:n1,n2s/word1/word2/g  #n1,n2为数字，在第n1与n2行之间查找匹配word1的字符串，并将word1全部替换成word2
:1,$s/word1/word2/g  #在第一行与最后一行之间查找匹配word1的字符串，并将word1全部替换成word2
:1,$s/word1/word2/gc #在第一行与最后一行之间查找匹配word1的字符串，并将word1全部替换成word2,替换前进行提示确认是否需要替换
:%s/word1/word2/g   #将匹配word1的内容全替换成word2
```

### 命令模式下删除、复制与粘贴方法

```
yy #复制光标当前所在的行
nyy #复制当前光标所在向下n行（n为数字）
dd #删除光标当前所在的行
ndd #删除当前光标所在向下n行（n为数字）
u  #撤销上一次的操作
p   #将复制的内容粘贴在光标所在的下一行
P  #将复制的内容粘贴在光标所在的上一行
x   #删除光标所在后一个字符
X   #删除光标所有前一个字符
```

### 插入模式下保存与退出

```
:wq  #保存并退出
:wq! #保存交强制退出
:q!  #强制退出不保存
```

vi/vim命令非常强大，也是日常工作中常用的命令之一，大家必须把它掌握好。之前公众号也推送过相关的文章<[用聪明的方式学习Vim，复杂命令一学就会](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247499009&idx=3&sn=8483cb2abb6630e927e5ea932f3fd901&chksm=e918981dde6f110bbf44b3ee1022af9f425c9ba6892822ed9b7f15cc47a9d0d288c1e2bb2f49&scene=21#wechat_redirect)>，<[史上最全的 vim 快捷键文档](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247498433&idx=3&sn=f70b04bed1e86601161f3eee94425c13&chksm=e9189fddde6f16cbbc62a7c0e45cc5009f98eca803345b534639b91d8395226b0e3f992e9f9a&scene=21#wechat_redirect)>，<[VIM 编辑器操作指南](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247501102&idx=3&sn=589f77d8ede5fc6e963bfda6cf248499&chksm=e918a032de6f29247d0b6b42d8d512d5e29ca4e0c4abfad8116bcac9251d09429461ff0ff6ba&scene=21#wechat_redirect)>，<[苦练一年后总结的 Vim 使用技巧，送你，拿好了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247487809&idx=1&sn=bc79751299d0061e7f97b535aed66dc0&chksm=e91b745dde6cfd4b7d9141c097b162557fb0a59a180a3187d7bbbfb414ec3ac456190b073a0d&scene=21#wechat_redirect)>大家也可以查阅参考，在学习本文的同时，参考之前的文章，然后再总结出一套自己的笔记。

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

![](assets/img_006.jpeg)

![](assets/img_007.jpeg)

[一个比 Nginx 功能更强大的 Web 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=1&sn=c5f038c39039648af74c4ebb9aeab33b&chksm=e918bb47de6f3251f3db2071941cff9cb9bca0c834df9d752cba76678ed0d5cc91d8014a2e92&scene=21#wechat_redirect)

[Bash 脚本进阶，经典用法及其案例](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507543&idx=1&sn=f3bfe38e4b4bc67c241c403b1570bfc2&chksm=e918bb4bde6f325de74b34262fc1053ab2dc637fa71ea6e4e79a3925c6cd6a4a5e561b5504e4&scene=21#wechat_redirect)

[全球当下最厉害的 14 位程序员，说没听过简直离谱~](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507529&idx=1&sn=37c31eaf1334e7d2698b6fd439ae342a&chksm=e918bb55de6f32437eed5c9ac9485de4849f635a893c3d8cb57fd42524302d8c52241d4269c9&scene=21#wechat_redirect)

[别瞎学了，这几门语言要被淘汰了！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=1&sn=1aed3a84a4ea97ba1a478178dac2008c&chksm=e918b8e1de6f31f75c5c660e4dba9d9d4865b6a57005b4f38ee7ad830cbcbc668b8ed35d56b5&scene=21#wechat_redirect)

[收藏！17 张程序员专属壁纸（使用频率很高）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507510&idx=2&sn=d3461ad318a3615512f0c294d09440e6&chksm=e918bb2ade6f323cb4938a93e4af11052bf2211ba5cc057c32e1006533595fa166c9ca28dbf5&scene=21#wechat_redirect)

[只知道HDFS和GFS？你其实并不懂分布式文件系统](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507453&idx=2&sn=a44f747927adf54f88834b25340c688b&chksm=e918b8e1de6f31f70b8373c4d2ceaaf300c20416b50d869f80adf8f28af770b54df7e9439fb4&scene=21#wechat_redirect)

[CentOS搭建VPN服务，一次性成功，收藏了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507310&idx=1&sn=f68b7e4b6c5af64694639749c5543bfb&chksm=e918b872de6f31648be2a6c7e3c9692f548e6f2d678cc881fc04595a501ee2214f507ee3960b&scene=21#wechat_redirect)

![](assets/img_008.png)

![](assets/img_009.gif)
