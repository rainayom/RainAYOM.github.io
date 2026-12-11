---
title: "每天学一个 Linux 命令（39）：tar"
author: "民工哥技术之路"
date: 2021-02-19
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507900&idx=2&sn=968de5395cc1524af561db8a300725a9&chksm=e918baa0de6f33b638378a9bb6b1eea78fb1033b4e97ae7082a65bf01fe161ff094d70e6e247#rd
tags: [wechat]
---
点击下方“民工哥技术之路”，选择“设为星标”

回复“1024”获取独家整理的学习资料！

![](assets/img_001.png)

**昨日推荐：**[每天学一个 Linux 命令（38）：vi/vim](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507677&idx=3&sn=caf553401c93052b49780bfdec0afa96&chksm=e918bbc1de6f32d7941cff5c9fcedb971a6c2372b6e253fcf3f3e16445975a3dc9ff0515ccfe&scene=21#wechat_redirect)

## 命令简介

tar 命令用于打包、压缩与解压压缩包文件。

tar 命令常常用于打包、压缩某些文件或目录，也可以添加新文件到归档文件中。Tar 代表的是磁带存档，是一种归档的文件格式，早期用于将文件归档到磁带备份存储。现可以用于收集、分发、归档文件，还可以保留文件原有的属性，如：用户和组权限，访问和修改日期以及目录结构。

## 语法格式

```
tar [OPTIONS] [FILE]
```

## 选项说明

```
-A  #新增文件到已经存在的归档文件
-B  #设置区块大小
-c  #建立新的归档文件
-C  #将压缩的文件解压到指定的目录下
-d  #记录文件的差异
-x  #解压或提取归档文件内容              
-t  #列出备份文件的内容
-z  #通过gzip命令来压缩/解压缩文件，文件名一般为 xx.tar.gz
-Z  #通过compress命令处理备份文件
-f  #指定备份文件
-v  #显示命令执行过程
-r  #添加新文件到已经压缩的文件中
-u  #添加改变了和现有的文件到已经存在的压缩文件
-j  #通过bzip2命令来压缩/解压缩文件，文件名一般为xx.tar.bz2
-v  #显示操作过程；
-k  #保留原有文件不覆盖
-m  #保留文件不被覆盖
-w  #确认压缩文件的正确性
-p  #保留原来的文件权限与属性
-P  #使用文件名的绝对路径，不删除文件名称前的“/”号
-N  #只将较指定日期更新的文件保存到备份文件中
--exclude=[范本样式]  #排除符合范本样式的文件
--remove-files       #归档/压缩之后删除源文件
```

## 应用举例

常见应用例子

```
tar -cf mingongge.tar *.jpg
#将所有.jpg的文件打包成一个名为mingongge.tar的文件
 
tar -rf mingongge.tar *.gif
#将所有.gif的文件增加到mingongge.tar的包里
 
tar -uf mingonggel.tar mingongge.gif
#更新mingongge.tar文件中的mingongge.gif文件
 
tar -tf mingongge.tar
#列出 all.tar 包中所有文件

tar -cfv mingongge.tar foo bar  
#将文件foo和bar打包成mingongge.tar文件包，也可以理解成：从这两个文件中去创建这个mingongge.tar文件

tar -tvf mingongge.tar         
#详细列出mingongge.tar中的所有文件

tar -xf mingongge.tar          
#从mingongge.tar提取所有文件
```

将文件全部打包成tar包

```
tar -cvf mingongg.tar mingongg.log       #仅打包，不压缩！
tar -zcvf mingongg.tar.gz mingongg.log   #打包后，以gzip方式压缩
tar -jcvf mingongg.tar.bz2 mingongg.log  #打包后，以bzip2方式压缩
```

解压目录

```
tar -xvf portal-web-v2.0.0.tar --strip-components 1  -C 指定目录
#排除目录--strip-components
```

将 tar包解压缩

```
tar -zxvf /opt/soft/test/log.tar.gz
```

打包或压缩文件时，排队指定的文件类型

```
tar -zcf mingongge.tar.gz /etc/ /var/ --exclude=*.txt
```

注意：如果在使用过程中遇到这类错误提示

```
tar: Removing leading `/’ from member names 
```

原因是tar默认为相对路径，使用绝对路径的话就回报这个错，可以使用-P（大写）参数解决这个问题。

![](assets/img_002.jpeg)

![](assets/img_003.jpeg)

![](assets/img_004.jpeg)

![](assets/img_005.jpeg)

[8000 亿元！你贡献了多少？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507889&idx=1&sn=e9fdb7b4c440b24315a3f818ecd1b533&chksm=e918baadde6f33bbc0df4cb78ec6241bf52b3efa0b123df0a59347f26b5cb89d3b80e8f1970a&scene=21#wechat_redirect)

[怎么选？公务员 or 996 ？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507877&idx=1&sn=511fefba71c176c497b62cf43c231fcf&chksm=e918bab9de6f33aff7ff9d1bbcabb2f4ceff7c413f3272cc7c3896c6a2961f4a206228ed21c6&scene=21#wechat_redirect)

[为什么黑客从不用鼠标，一直在敲键盘？看完长见识了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507824&idx=1&sn=d39b5820ad77e897bb801be9294c0058&chksm=e918ba6cde6f337ac242d43309df1dacc785b36d325b81b056685e4a5cddb290f09adb9294d1&scene=21#wechat_redirect)

[墙裂推荐！一款 VM 大规模集群管理工具](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507820&idx=1&sn=a55c236395733255f663fe636d35fde4&chksm=e918ba70de6f33664d92bffb6e64befaf3f5c5ab1f5f4558e3af270f0cdf500e89776976f239&scene=21#wechat_redirect)

[超详细！kafka 入门最佳实践](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507677&idx=2&sn=213a27d76ff4d83e7ba80431d7b80b60&chksm=e918bbc1de6f32d7067d76179212371f6040805c78809e911a6486c72f936a75d54cb492d4d2&scene=21#wechat_redirect)

[一个比 Nginx 功能更强大的 Web 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507547&idx=1&sn=c5f038c39039648af74c4ebb9aeab33b&chksm=e918bb47de6f3251f3db2071941cff9cb9bca0c834df9d752cba76678ed0d5cc91d8014a2e92&scene=21#wechat_redirect)

[牛年第一瓜！阿里女员工被初中文化男子骗走 500 多万元](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507848&idx=1&sn=e478068fa4c83f0f41e8ff965cfdaad7&chksm=e918ba94de6f33822495aa4067c4ff37496e146fc10108868867272e3fe44084015bb3990b4a&scene=21#wechat_redirect)

[热搜第一！中国烟草总公司工资曝光，网友：不锈钢饭碗！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507822&idx=1&sn=8e4f8a57d51b8c92e728846cf960e31c&chksm=e918ba72de6f3364624127684fac74df48c2e80bd23c07513d71b30ab4bf103d965ac81a281d&scene=21#wechat_redirect)

[大一新生开发的小工具火了，网友：我好菜](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247507739&idx=1&sn=e4d319d8090093177c8b7ec0652dea49&chksm=e918ba07de6f331130cb814d35712386bc63ac3cbab10e1ce16987397df170011076ba4664d9&scene=21#wechat_redirect)

![](assets/img_006.png)

![](assets/img_007.gif)
