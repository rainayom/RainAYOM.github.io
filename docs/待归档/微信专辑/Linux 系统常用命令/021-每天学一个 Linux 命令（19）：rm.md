---
title: "每天学一个 Linux 命令（19）：rm"
author: "民工哥技术之路"
date: 2021-01-16
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506744&idx=3&sn=dd2e93e3858be3ae8a87d4e00d278445&chksm=e918be24de6f373224af89b3f7d74331d8c8f656b60d3b04bf2d211bb506e2743cf354fdc8a5#rd
tags: [wechat]
---
## 命令简介

rm 命令用来删除指定的文件或目录，此命令是一个危险的命令，操作前一定要再三确认是否正确，然后再执行操作步骤。

默认情况，它是不能直接删除目录的，需要配合选项来删除。当使用 -r 或 -R 选项来执行 rm 时，它会递归删除任何匹配到的目录，且它们的子目录以及子目录下包含的所有文件。

如需要针对文件扩展名字符匹配来删除多个文件时，rm 命令需要使用 -i 选项来配合完成。使用这个选项时，系统会逐一提示你是否要删除文件，当你输入y并按Enter键，文件就会被删除，反之，则文件不会被删除。

## 语法格式

```
rm [选项] 文件或目录
mv [options] FILE DIRECTORY
```

## 选项说明

```
-d：#把要删除的目录的硬连接数量变成0，删除该目录
-f：#强制删除文件或目录
-i：#删除之前提示用户是否删除
-r或-R：#递归处理
--preserve-root：#不对根目录进行递归操作；
-v：#显示指令的详细执行过程。
```

## 应用举例

删除文件test.txt和文件test1.txt前进行确认是否删除，删除命令如下

```
[root@test ~]# rm -i test.txt test1.txt 
rm: remove regular file ‘test.txt’? y
rm: remove regular file ‘test1.txt’? y
#输入y确认删除
```

删除/test目录下所有目录，并删除前不进行确认。删除命令如下。

```
[root@test ~]# rm -rf /test/
[root@test ~]# ls /test
ls: cannot access /test: No such file or directory
```

![](021-每天学一个 Linux 命令（19）：rm/img_002.jpeg)

![](021-每天学一个 Linux 命令（19）：rm/img_003.jpeg)

![](021-每天学一个 Linux 命令（19）：rm/img_004.jpeg)

![](021-每天学一个 Linux 命令（19）：rm/img_005.jpeg)

[996 违法？？？真相是这样的。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506691&idx=1&sn=ad34b0a25f3c195cb67a85bf5774e030&chksm=e918be1fde6f37090713d25359ed761c3372c488d2e49e13c8d25fe040070919c631d40ec612&scene=21#wechat_redirect)

[微信出硬件了！或于春节上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506647&idx=1&sn=3283c10df2814a41e23b3e130d30db6c&chksm=e918bfcbde6f36dd274ba8179dbde9c7c948ebb3c7e8deebdaedc9ce708b7c97ab19df261aff&scene=21#wechat_redirect)

[淦！又是美团。。。。这次吃相很难看](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247506595&idx=1&sn=2baa81b2f91f4c48885200341b93fcc9&chksm=e918bfbfde6f36a9e3b236eca2ec68c9ae9278daa518f9c8f2098fb4f1f79317ebc925748120&scene=21#wechat_redirect)！
