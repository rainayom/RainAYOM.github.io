---
title: "每天学一个 Linux 命令（25）：more"
author: "民工哥技术之路"
date: 2021-01-22
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507114&idx=3&sn=ffabdae8ee85375e6d3d8f9da917a7bb&chksm=e918b9b6de6f30a0f97bdf10c577a66e9b0c5cc606168d6ae006bc1ac36400497cbf187299a5#rd
tags: [wechat]
---
## 命令简介

more 分页显示文件内容。

以全屏的方式来显示文件的内容，每次显示一页，可按键向下翻页。more 命令中自带了很多快捷键，H（获得帮助信息），Enter（向下翻一行），空格（向下滚一屏），Q（退出）。

当你打开一个文件时，可以使用下面的快捷键进行相关的操作：

```
Space（空格）键  #向下翻动一页
Enter（回车）键  #显示文本的下一行
 |    #输入一个模式，可以在当前文本内容查找一个相匹配的模式
H 键  #显示帮助信息
B 键  #向上翻一页
Q 键  #退出
```

## 命令格式

```
more [选项] [文件名]
more [option] [file ...]
```

## 选项说明

```
-<数字>  #指定每页显示的行数
-c  #不进行滚屏操作
-s  #将多个空行压缩成一行显示
-u  #去除下划线
+<数字>  #从指定的行开始显示
```

## 应用举例

```
#查看文件mingongge的内容，在显示之前先清屏并且显示当前页数的百分比
more -dc mingongge

#显示文件mingongge的内容，每100行显示一次，显示之前清屏
more -c -100 mingongge

#从第十行开始显示mingongge.txt文件内容
more +10 mingongge.txt

#从包含字符串 "mingonggee" 行开始显示mingongge.txt文件内容
more +/"mingonggee" mingonggee.txt

#用ls打印当前目录列表，配合more分页显示
ls | more
```

常用的用法基本就这些，也属于比较常用且简单的命令。
