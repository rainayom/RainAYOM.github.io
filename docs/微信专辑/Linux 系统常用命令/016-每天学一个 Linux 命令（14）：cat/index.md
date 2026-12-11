---
title: "每天学一个 Linux 命令（14）：cat"
author: "民工哥技术之路"
date: 2021-01-04
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505993&idx=3&sn=b8a5fe9ed7df98a7dd3f5d68726c7bd9&chksm=e918bd55de6f3443af74687bb4c78fc16372aee0af5826f6abe02186bdd087c481c447199eef#rd
tags: [wechat]
---
点击上方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

[![](assets/img_001.png)](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=1474421459707101188#wechat_redirect)

**推荐：**[每天学一个 Linux 命令（13）：touch](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505943&idx=3&sn=34f63297cf21839d1546612d5eb57e49&chksm=e918bd0bde6f341d090e6a1a67e72a8d24ab81c0757f9c0530b9ae6112e81671bcd9f7492dcf&scene=21#wechat_redirect)

**Github地址：**

https://github.com/mingongge/Learn-a-Linux-command-every-day

## 命令简介

cat命令用来连接文件内容并打印输出到标准设备上，所以，它常常被用来查看显示文件的内容，或者将几个文件连接起来显示，或者从标准输入读取内容并显示，它常与重定向符号配合使用。

## cat命令三大功能

- 1、显示一个文件的全部内容，cat file_name
- 2、创建一个文件，cat > file_name
- 3、合并文件，将几个文件合并到一个文件，cat file1 file2 > file

## 语法格式

```
cat [选项] [文件]
cat [OPTION]  FILE
```

## 选项说明

```
-A, --show-all           #等价于 -vET
-b, --number-nonblank     #对非空输出行编号
-e                       #等价于 -vE
-E, --show-ends           #在每行结束处显示 $
-n, --number              #对输出的所有行编号,由1开始对所有输出的行数编号
-s, --squeeze-blank       #有连续两行以上的空白行，就代换为一行的空白行 
-t                      #与 -vT 等价
-T, --show-tabs          #将跳格字符显示为 ^I
-u                       #(被忽略)
-v, --show-nonprinting   #使用 ^ 和 M- 引用，除了LFD和TAB之外
```

## 应用实例

普通内容输出举例

```
[root@localhost ~]# cat mingongge.txt        #输出文件全部内容
1111111111

2222222222

3333333333
[root@localhost ~]# cat -n mingongge.txt     #输出全部内容，并显示行号
1  1111111111
2
3
4  2222222222
5
6  3333333333
[root@localhost ~]# cat -E mingongge.txt     #以$结束
1111111111$
$
$
2222222222$
$
3333333333$
[root@localhost ~]# cat -s mingongge.txt     #超过二个空行，合并成一个
1111111111

2222222222

3333333333
[root@localhost ~]# cat -ns mingongge.txt   #合并空行，加行号
1  1111111111
2
3  2222222222
4
5  3333333333
```

从键盘录入内容到文件，回车是保存，退出Ctrl+z

```
[root@localhost ~]# cat > mingongge.tx  
111111111111111
2233445566778899
0126459fdfdfdkffffkfkfkfkfdkfdkdfkk
^Z
[4]+  Stopped                 cat > mingongge.tx
```

合并文件

```
[root@localhost ~]# cat mingongge.tar.gz_?? > mingongge.tar.gz   
#可以用cat命令将多个压缩包合并成一个
```

追加文件内容

```
[root@localhost ~]# cat mingongge.txt
aa
aabb
bbcc
[root@localhost ~]# cat mingongge.doc
111111111111
222222222222
[root@localhost ~]# cat mingongge.txt >> mingongge.doc  #将mingongge.txt内容添加到mingongge.doc内容后
[root@localhost ~]# cat mingongge.doc
111111111111
222222222222
aa
aabb
bbcc
```

插入多行内容

```
[root@localhost ~]# cat >> mingongge.doc <<EOF
> 111111111111
> 222222222222
> aa+aabb-bbcc
> EOF
#将你所要输入的内容插入到文件中，输入EOF即为结束插入，EOF也可以使用其它字符替代。
[root@localhost ~]# cat mingongge.doc
111111111111
222222222222
aa+aabb-bbcc
```

清空文件内容

```
[root@localhost ~]# cat mingongge.doc
111111111111
222222222222
aa+aabb-bbcc
[root@localhost ~]# cat /dev/null > mingongge.doc
[root@localhost ~]# cat mingongge.doc
```

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[彻底炸锅！比特币突破3万美元大关，100元狂赚12亿！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505943&idx=1&sn=38665c2d5a62f865685f95d4c8210c4a&chksm=e918bd0bde6f341d7c84d3b8ce6f4f21fbd964f23e0db046731baa2759f5d86f991954ce64da&scene=21#wechat_redirect)

[2021 年第一天，华为跟腾讯“打起来”了。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=1&sn=39f75523bb80dc52c54d60276be838a4&chksm=e918b2c9de6f3bdfd931c4a1e96eccd9113f5b7bdc2a849e39fc8796c9e6fa024a2c3eaeba41&scene=21#wechat_redirect)

[刚刚！iPhone 13 型号曝光，还是十三香啊。。](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505852&idx=1&sn=b17fe122fa65615fc1de94a5032866ba&chksm=e918b2a0de6f3bb6ba9fb105a06cca9918f53359015e0cda7be70e642baa627652715fcbb06c&scene=21#wechat_redirect)

[重磅：微信国产系统版上线](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=1&sn=b1fb6ac2c2e23d204424f36c57c140f6&chksm=e918b255de6f3b43104cf40fdf52eacf92f054a39e8908010492dfc193db7a0185c5f625043d&scene=21#wechat_redirect)

[阮一峰在 GitHub 又一开源力作！抓紧下载](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=1&sn=0df930b21eef78f00eae952d4b9d2813&chksm=e918b3e7de6f3af11ee81595d5d70777da2fd431a337e01225cd8419e2377b29b4c6096eaa4b&scene=21#wechat_redirect)

[你知道吗？du 和 df 的统计结果为什么不一样](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505877&idx=2&sn=c20fde7d8bd9e9b909d8dd7b642eae87&chksm=e918b2c9de6f3bdfdf468a0af153d131c6cfc27cdf4f5b0b188cebbe998cd9814bebe8aa32b8&scene=21#wechat_redirect)

[总结：容灾与备份区别、灾备技术、容灾体系规划](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505820&idx=2&sn=e43b8b5c6b0c17225f2a6c5de9f2e3e5&chksm=e918b280de6f3b966d61f5a0f97b433b68078fbfed2624859d50ad98efe9edfef4ecfe16945b&scene=21#wechat_redirect)

[Redis 低成本高可用方案设计](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505737&idx=2&sn=40cd237449349cc7d59b166263b262a1&chksm=e918b255de6f3b43e2c57d62aaae334ab8deb79af983510e25222f0bd42c3ae62cd96a2d3082&scene=21#wechat_redirect)

[惊了！MySQL 热冷数据分离设计还能这样！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247505659&idx=2&sn=2b78b87f8b400952794738d9152f2462&chksm=e918b3e7de6f3af1130dc2ade083f2818db9454e7c560c45d2622920cdf4bbbf79621c016226&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
