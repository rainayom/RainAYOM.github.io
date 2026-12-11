---
title: "每天一个 Linux 命令（3）：sed"
author: "民工哥技术之路"
date: 2020-12-23
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505422&idx=3&sn=45c302748d8cbf5638018fbc010d725e&chksm=e918b312de6f3a042d3658b9c1c7cc9a6c464616b51129d23b3b73ef02eb32b3edc95e0f8980#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1336857889704837123#wechat_redirect&__biz=MzI0MDQ4MTM5NQ==#wechat_redirect)

**推荐：**[每天一个 Linux 命令（2）：od](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=3&sn=c694ebc5b8936ce42064d7d9f91b987c&chksm=e918b0cbde6f39dd9a918b9747378a9293cb2b28e9a8e913e5e5c5c965d9e72a748ad2543eff&scene=21#wechat_redirect)

## 功能简介

sed是一种流编辑器，也是文本处理中非常好的工具，配合正则使用更强大处理时，把当前处理的行存储在临时缓冲区中，称为“模式空间”，接着用sed命令处理缓冲区的内容，完成后输出到屏幕，接着处理下一行。文件内容并没有改变，除非使用-i选项。sed主要用来编辑一个或多个文件，简化对文件的反复操作或者用来编写转换程序等。

sed功能同awk类似，差别在于，sed简单，对列处理的功能要差一些，awk功能复杂，对列处理的功能比较强大。

## 命令格式

```
 sed [options] 'command' file(s)
 sed [options] -f scriptfile file(s)
```

## 常用参数

```
-e #以指定的指令来处理输入的文本文件
-n #取消默认输出（如果和p命令同时使用只会打印发生改变的行）
-h #帮助
-V #显示版本信息
```

## 常用动作

```
a #在当前行下面插入文本
i #在当前行上面插入文本
c #把选定的行改为新的文本
d #删除，删除选择的行
D #删除模板块的第一行 
s #替换指定字符
h #拷贝模板块的内容到内存中的缓冲区
H #追加模板块的内容到内存中的缓冲区
g #获得内存缓冲区的内容，并替代当前模板块中的文本 
G #获得内存缓冲区的内容，并追加到当前模板块文本的后面 
l #列表不能打印字符的清单
n #读取下一个输入行，用下一个命令处理新的行而不是用第一个命令
N #追加下一个输入行到模板块后面并在二者间嵌入一个新行，改变当前行号码
p #打印匹配的行
P #(大写)打印模板的第一行
q #退出Sed
b #lable 分支到脚本中带有标记的地方，如果分支不存在则分支到脚本的末尾
r #file 从file中读行
t #label if分支，从最后一行开始，条件一旦满足或者T，t命令，将导致分支到带有标号的命令处，或者到脚本的末尾
T #label 错误分支，从最后一行开始，一旦发生错误或者T，t命令，将导致分支到带有标号的命令处，或者到脚本的末尾
w #file 写并追加模板块到file末尾**
W #file 写并追加模板块的第一行到file末尾**
! #表示后面的命令对所有没有被选定的行发生作用** 
= #打印当前行号码**
# #把注释扩展到下一个换行符以前**
```

## Sed替换命令

```
g #表示行内全面替换（全局替换配合s命令使用）
p #表示打印行 
w  #表示把行写入一个文件 
x #表示互换模板块中的文本和缓冲区中的文本 
y #表示把一个字符翻译为另外的字符（但是不用于正则表达式） 
1  #子串匹配标记 
& #已匹配字符串标记
```

## Sed正则

```
^ #匹配行开始 
$ #匹配行结束
. #匹配一个非换行符的任意字符
* #匹配0个或多个字符
[] #匹配一个指定范围内的字符
[^]  #匹配一个不在指定范围内的字符 
(..) #匹配子串
&  #保存搜索字符用来替换其他字符
< #匹配单词的开始
>  #匹配单词的结束
x{m} #重复字符x，m次
x{m,} #重复字符x，至少m次 
x{m,n} #重复字符x，至少m次，不多于n次
```

## Sed常用实例

1、替换操作

```
echo "hello world" |sed 's/ /-/1g'
hello-world 
#从第一个空格开始全局替换成-，只不过文本中只有一个空格
```

2、删除操作

```
sed '/^$/d' filename #删除空白行

sed '2d' filename #删除第二行

sed '2，$d' filename #删除第二直到未尾所有行

sed '$d' filename #删除最后一行

sed '/^test/'d filename #删除以test开头行
```

3、匹配替换

```
echo "hello world" |sed 's/w+/[&]/g'
[hello] [world]
echo "hello world" |sed 's/w+/"&"/g'
"hello" "world"
#w+匹配每一个单词，&表示匹配到的字符串

echo AAA bbb |sed 's/([A-Z]+) ([a-z]+)/[2] [1]/'
[bbb] [AAA]
#子串匹配替换
```

4、选定范围

```
sed -n '/= 0/,/max/p' svnserve.conf
#min-encryption = 0
#max-encryption = 256

#所有在=0到max范围内的行都会被打印出来
```

5、sed多点编辑功能（-e）

```
[root@centos001 ~]#cat -n test 
1  this is a test file
2  welcome
3  to
4  here
5  hello WORLD
6
7  linux centos6.8
8  redhat

sed -e '2,6d' -e 's/linux centos6.8/Linux Centos6.8/' test
this is a test file
Linux Centos6.8
redhat
#如果两条命令功能一样，那么就需要用到下面的参数

sed --expression='s/linux centos6.8/Linux Centos6.8/' --expression='s/to/TO/' test**
this is a test file
welcome
TO
here
hello WORLD
Linux CenTOs6.8
redhat
```

6、读入与写入

```
[root@centos001 ~]#cat test1
welcom 
to 
here

[root@centos001 ~]#sed '/here/r test1' test
this is a test file
welcome
to
here
#welcom
to
here#
hello WORLD
linux centos6.8
redhat

#将test1的文件内容读取显示所有匹配here行的后面
sed -n '/centos6.8/w test2' test

[root@centos001 ~]#cat test2
linux centos6.8

#将test文件匹配到centos6.8的所有行都写入到test2文件中，文件可以不存在.
#如果文件存在，就会被重定向不是追加
```

7、追加与插入

```
[root@centos001 ~]#sed '/^l/a2017-08-08' test2
linux centos6.8
2017-08-08
#在匹配以l开头的行的后面追加2017-08-08

[root@centos001 ~]#sed '1a2017-08-08' test2
linux centos6.8
2017-08-08
#在第一行的后面追加2017-08-08

[root@centos001 ~]#sed '/^l/i2017-08-08' test2
2017-08-08
linux centos6.8
#在匹配以l开头的行的前面插入2017-08-08
#######以上操作是不会改变文件内容################

[root@centos001 ~]#sed -i '/^l/i2017-08-08' test2
[root@centos001 ~]#cat test2
2017-08-08
linux centos6.8
```

8、其它命令实例

```
[root@centos001 ~]#cat -n test2
 1 2017-08-08
 2 linux centos6.8
 3 08
 4
 5 test

[root@centos001 ~]#**sed '/08/{ n; s/l/L/; }' test2
2017-08-08
Linux centos6.8
08
test
#如果08匹配到就跳到下一行，将小写l替换成大写，注意到第三行也是被匹配到
#但是后面的条件不满足，所有没有被替换

[root@centos001 ~]#sed '1,4y/8/9/' test2
2017-09-09
linux centos6.9
09
test
#将1至4行所有的数字8替换成9

[root@centos001 ~]#**sed '1q' test2**
2017-08-08
#打印第一行内容后退出
```

9、打印奇数或公偶数行

```
[root@centos001 ~]#sed -n 'p;n' test2
20170808
08

[root@centos001 ~]#sed -n 'n;p' test2
linux centos6.8
test

[root@centos001 ~]#sed -n '1~2p' test2
20170808
08

[root@centos001 ~]#sed -n '2~2p' test2
linux centos6.8
test
```

10、打印匹配字符串行的下一行

```
[root@centos001 ~]#sed -n '/linux/{n;p}' test2
08
[root@centos001 ~]#awk '/linux/{getline; print}' test2
08
```

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[蛋壳终于＂退钱＂了（附指南）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=1&sn=4824fed082fd9b72870e4c502ae7cc00&chksm=e918b0cbde6f39dd181a782ac706c17364dea47d0b8cd99e40ad8c45d4bf00de8b5068ea141f&scene=21#wechat_redirect)

[超经典！十步完全理解 SQL](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505036&idx=2&sn=68c247401c83eb23b3ffb95e81613114&chksm=e918b190de6f3886d2422e9e1fe1955d5a594d278da0f9f2d120e2e269040c8aac5f95189d65&scene=21#wechat_redirect)

[鸿蒙系统，真机上手](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504973&idx=1&sn=a6de80ccb11382edb7d3a79ccd85c515&chksm=e918b151de6f3847500ee44515fba0aa6a1d6b9defa7d6eb034521002619c171879bbef563ed&scene=21#wechat_redirect)

[5 天后，微信将封杀这种行为。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504836&idx=1&sn=c381f13b11f2c69da60f46a93a12816b&chksm=e918b6d8de6f3fceea3590e6b1bc8c0ca0b4c63c68fbebce44a850e343122d7303ec52553265&scene=21#wechat_redirect)

[高性能Mysql主从架构的复制原理及配置详解](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505367&idx=2&sn=8eaf87e3d8d108fbee06799ff9f80cbd&chksm=e918b0cbde6f39dd540ac9758c5fe1b15c7abd47b2245c8c6d446a67a266170d3de0c316e712&scene=21#wechat_redirect)

[你还为网络故障排查头大？试试这些工具，真心强大！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504976&idx=2&sn=3f7c5bed8c226306a9478c6260749560&chksm=e918b14cde6f385ab9b7bb73fc1495b4f8b794f411ac8bf4af6146b71ae2a3a1e0573b4cc678&scene=21#wechat_redirect)

[阿里巴巴官方最新Redis开发规范！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504861&idx=2&sn=cd62c69d35122dd66610e4e0af13f298&chksm=e918b6c1de6f3fd79f2f5f95bea3352d1e3100a9ea8bd9d1b1a856f35b4914a793b4d4f200b4&scene=21#wechat_redirect)

[不会这些搜索技巧，别说你懂GitHub！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504836&idx=2&sn=ef25e54acbe5e7d2ea50458b035d4d10&chksm=e918b6d8de6f3fceff950884da8dafe15281d69e2bafebd2ab7d3a7db85c4c0ea2811db8151c&scene=21#wechat_redirect)

[SQL 优化极简法则，还有谁不会？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247504973&idx=3&sn=e7ee9d7965082114446a2489807e6068&chksm=e918b151de6f384751c7ba5bffbb8ebb096a3f58a9117ff6b6f9adff44d287eb1b40f847bba4&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
