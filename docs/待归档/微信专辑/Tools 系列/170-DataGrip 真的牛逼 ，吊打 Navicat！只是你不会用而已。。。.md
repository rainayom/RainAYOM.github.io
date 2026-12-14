---
title: "DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。"
author: "民工哥技术之路"
date: 2022-11-18
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534359&idx=1&sn=4574738e5086057e8b939aa1b8defa5d&chksm=e918220bde6fab1dc7fc6c14e013df7513b586e4f93a5409e789960fefd3df9e3ce7a6a7adbb#rd
tags: [wechat]
---
## DataGrip使用入门

最近看到一款数据库客户端工具，DataGrip，是大名鼎鼎的JetBrains公司出品的，就是那个出品 Intellij IDEA的公司。

DataGrip是一款数据库管理客户端工具，方便连接到数据库服务器，执行 sql、创建表、创建索引以及导出数据等。之前试用的客户端工具是 dbvisualizer，但是在试用了 DataGrip 以后，我就决定抛弃 dbvisualizer。

我相信，当你第一眼看到 DataGrip 以后，会有一种惊艳的感觉，就好比你第一眼看到一个姑娘，就是那么一瞥，你对自己说，就是她了！废话不多说，来看看 DataGrip 的常用功能。

DataGrip 下载链接 *https://www.jetbrains.com/datagrip/download*

安装过程也很简单，双击安装，下一步，中间会让你选择主题，本人选择的是经典的Darcula，安装完成后，启动，界面如下

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_002.png)

相信使用过IDEA的同学会感到很亲切。接下来管理数据库驱动。DataGrip支持主流的数据库，`File->DataSource`

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_003.png)

也可以在Database视图中展开绿色的+号，添加数据库连接

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_004.png)

选择需要连接的数据库类型

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_005.png)

在面板中，左上部分列出了已经建立的数据库连接，点击各项，右侧会展示当前连接的配置信息，General面板中，可以配置数据库连接的信息，如主机、用户名、密码等，不同数据库配置信息不完全相同，填入数据库URL，注意，URL后有个选项，可以选择直接填入url，那么就不需要单独填主机名、端口等信息了。

Driver部分显示数据库驱动信息，如果还没有下载过驱动，底部会有个警告，提示缺少驱动

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_006.png)

点击Driver后的数据库类型，会跳转到驱动下载页面，点击download，下载完会显示驱动包

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_007.png)![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_008.png)

如果下载的驱动有问题，可以手动添加本地驱动包，在试用过程中，创建Oracle连接时，下载的驱动包就有问题，提示缺少class，点击右侧绿色的+号，选择本地下载好的jar包，通过右侧上下箭头，将导入的jar包移到最上位置就OK了

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_009.png)

点击`Test Connection`，查看配置是否正确，接下来就可以使用了。打开DataGrip，选择`File->Settings`，当前面板显示了常用设置项

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_010.png)

基本上默认设置就足够了，要更改设置也很简单，左侧菜单已经分类好了，第一项是数据库相关的配置，第二项是配置外观的，在这里可以修改主题，key map修改快捷键，editor配置编辑器相关设置，在这里可以修改编辑器字体，展开edit项，`Editor->Color & Fonts->Font`

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_011.png)

需要将当前主题保存一下，点击save as，起个名，选择重命名后的主题就能修改了，这里我选择习惯的Conurier New字体，大小为14号，点击右下角的apply，点击OK

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_012.png)

其他的没啥好设置的了。

接下来，我们来使用DataGrip完成数据库的常用操作，包括查询数据、修改数据，创建数据库、表等。

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_013.png)

左上区域显示了当前数据库连接，展开后会显示数据库表等信息，如果展开后没有任何信息，需要选中数据库连接，点击上面的旋转图标同步一下，下方有个`More Schema`选项，点击可以切换不同的`schema`。

右键选中的数据库连接，选择 `open console`，就可以在右侧的控制台中书写 sql 语句了。

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_014.png)

DataGrip 的智能提示非常爽，无论是标准的 sql 关键字，还是表名、字段名，甚至数据库特定的字段，都能提示，不得不感叹这智能提示太强大了，Intellij IDEA 的智能提示也是秒杀 eclipse。

写完sql语句后，可以选中，电子左上侧绿色箭头执行

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_015.png)

也可以使用快捷键Ctrl+Enter，选中情况下，会直接执行该sql，未选中情况下，如果控制台中有多条sql，会提示你要执行哪条sql。之前习惯了dbvisualizer中的操作，dbvisualizer中光标停留在当前sql上(sql以分号结尾)，按下Ctrl+.快捷键会自动执行当前sql，其实DataGrip也能设置，在`setting->Database-General`中

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_016.png)

语句执行时默认是提示，改成smallest statement后，光标停留在当前语句时，按下Ctrl+Enter就会直接执行当前语句。语句的执行结果在底部显示。

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_017.png)

如果某列的宽度太窄，可以鼠标点击该列的任意一个，使用快捷键Ctrl+Shift+左右箭头可以调整宽度，如果要调整所有列的宽度，可以点击左上角红框部分，选择所有行，使用快捷键`Ctrl+Shift+`左右箭头调整。

添加行、删除行也很方便，上部的+、-按钮能直接添加行或删除选中的行，编辑列同样也很方便，双击要修改的列，输入修改后的值，鼠标在其他部分点击就完成修改了

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_018.png)

有的时候我们要把某个字段置为null，不是空字符串""，DataGrip也提供了渐变的操作，直接在列上右键，选择`set null`

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_019.png)

对于需要多窗口查看结果的，即希望查询结果在新的tab中展示，可以点击pin tab按钮，那新查询将不会再当前tab中展示，而是新打开一个tab

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_020.png)

旁边的output控制台显示了执行sql的日志信息，能看到sql执行的时间等信息![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_021.png)

我就问这么吊的工具，还有谁！！！

要新建表也是相当简单、智能，选中数据库连接，点击绿色+号下选择table![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_022.png)

在新打开的窗口中，可以填写表信息![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_023.png)我就问你看到这个窗口兴奋不兴奋！！！

顶部可以填写表名、表注释，中间可以点击右侧绿色+号添加列，列类型type也是能自动补全，default右侧的消息框图标点击后能对列添加注释，旁边的几个tab可以设置索引及外键。

所有这些操作的DDL都会直接在底部显示

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_024.png)

我就问你怕不怕？

表建完后，可以点击下图中的table图标，打开表查看视图

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_025.png)

可以查看表的数据，也能查看DDL语句。

这些基本功能的设计、体验，已经惊艳到我了，接下来就是数据的导出。

## DataGrip 的导出功能也是相当强大

选择需要导出数据的表，右键，`Dump Data To File`![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_026.png)

即可以导出insert、update形式的sql语句，也能导出为html、csv、json格式的数据。

也可以在查询结果视图中导出![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_027.png)

点击右上角下载图标，在弹出窗口中可以选择不同的导出方式，如sql insert、sql update、csv格式等![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_028.png)

如果是导出到csv格式，还能控制导出的格式![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_029.png)

导出后用excel打开是这种结果![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_030.png)

除了能导出数据外，还能导入数据。

选择表，右键->`Import from File`，选择要导入的文件![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_031.png)

注意，导出的时候如果勾选了左侧的两个header选项，导入的时候如果有header，也要勾选，不然会提示列个数不匹配。

## 其它强大的功能

###### 1、关键字导航：

当在datagrip的文本编辑区域编写sql时，按住键盘Ctrl键不放，同时鼠标移动到sql关键字上，比如表名、字段名称、或者是函数名上，鼠标会变成手型，关键字会变蓝，并加了下划线，点击，会自动定位到左侧对象树，并选中点击的对象。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_032.png)

###### 2、快速导航到指定的表、视图、函数等：

在datagrip中，使用`Ctrl+N`快捷键，弹出一个搜索框，输入需要导航的名称，回车即可。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_033.png)

###### 3、全局搜索

连续两次按下shift键，或者鼠标点击右上角的搜索图标，弹出搜索框，搜索任何你想搜索的东西![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_034.png)

###### 4、结果集搜索

在查询结果集视图区域点击鼠标，按下`Ctrl+F`快捷键，弹出搜索框，输入搜索内容，支持正则表达式、过滤结果。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_035.png)

###### 5、导航到关联数据

表之间会有外检关联，查询的时候，能直接定位到关联数据，或者被关联数据，例如user1表有个外检字段classroom指向classroom表的主键id，在查询classroom表数据的时候，可以在id字段上右键，go to，referencing data。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_036.png)选择要显示第一条数据还是显示所有数据![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_037.png)会自动打开关联表的数据![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_038.png)相反，查询字表的数据时，也能自动定位到父表

###### 6、结果集数据过滤

对于使用`table edit`（对象树中选中表，右键->table editor）打开的结果集，可以使用条件继续过滤结果集，如下图所示，可以在结果集左上角输入款中输入where条件过滤。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_039.png)也可以对着需要过滤数据的列右键，filter by过滤![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_040.png)

###### 7、行转列

对于字段比较多的表，查看数据要左右推动，可以切换成列显示，在结果集视图区域使用`Ctrl+Q`快捷键。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_041.png)

###### 8、变量重命名

鼠标点击需要重命名的变量，按下`Shift+F6`快捷键，弹出重命名对话框，输入新的名称。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_042.png)

###### 9、自动检测无法解析的对象

如果表名、字段名不存在，datagrip会自动提示，此时对着有问题的表名或字段名，按下`Alt+Enter`，会自动提示是否创建表或添加字段。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_043.png)

###### 10、权限定字段名

对于查询使用表别名的，而字段中没有使用别名前缀的，datagrip能自动添加前缀，鼠标停留在需要添加别名前缀的字段上，使用`Alt+Enter`快捷键。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_044.png)

###### 11、* 通配符自动展开

查询的时候我们会使用select 查询所有列，这是不好的习惯，datagrip能快速展开列，光标定位到后面，按下`Alt+Enter`快捷键。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_045.png)

###### 12、大写自动转换

sql使用大写形式是个好的习惯，如果使用了小写，可以将光标停留在需要转换的字段或表名上，使用`Ctrl+shift+U`快捷键自动转换。

###### 13、sql格式化

选中需要格式化的sql代码，使用`Ctrl+Alt+L`快捷键

datagrip提供了一个功能强大的编辑器，实现了notpad++的列编辑模式。

###### 14、多光标模式

在编辑sql的时候，可能需要同时输入或同时删除一些字符，按下 `alt+shift`，同时鼠标在不同的位置点击，会出现多个光标。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_046.png)

###### 15、代码注释

选中要注释的代码，按下`Ctrl+/`或`Ctrl+shift+/`快捷键，能注释代码，或取消注释。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_047.png)

###### 16、列编辑

按住键盘Alt键，同时按下鼠标左键拖动，能选择多列，拷贝黏贴等操作![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_048.png)

###### 17、代码历史

在文本编辑器中，邮件，local history，show history，可以查看使用过的sql历史。![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_049.png)

###### 18、命令历史

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_050.png)

> *来源：cnblogs.com/zuge/p/7397255.html*

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_051.png)

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_052.png)

[5 款免费好用的在线画图工具！白嫖党的最爱](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534301&idx=1&sn=b269071a6a48ef15e34b18fb46b785bb&chksm=e91823c1de6faad77c371863534c57dcd4decd0c8331372f17f1d217d1920bc3c2dcf4305366&scene=21#wechat_redirect)

[Linux 磁盘空间被吃了？这样排查不背锅](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534272&idx=1&sn=0eaa668d0d5783f2e048f89efaf104b7&chksm=e91823dcde6faaca3901a8edb1167c54154f81b8f522472d0b2aa0ffc4efe25a26f7983b4166&scene=21#wechat_redirect)

[想不到吧？Docker 中也能跑 Mac OS 拉！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534246&idx=1&sn=b4f62e29043b2f066f5d887ead32da83&chksm=e91823bade6faaac57c3a8143749e6931ad20e995ed5c8b9f799f9d87b32b545ae5e206faedb&scene=21#wechat_redirect)

[一款超牛逼的 P2P 内网穿透神器（附安装、使用教程）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534233&idx=1&sn=4c2e7f5801bf6fe10ad4479219a541c5&chksm=e9182385de6faa9363adf4f327825a5c4b8d2847e48196f71ec35e9d5030c3dfaeca3a5b2c3a&scene=21#wechat_redirect)

[今年这情况。。。咱还是留个心眼吧](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534196&idx=1&sn=a46b8c78387d0cab3cc1c13b25f603d3&chksm=e9182368de6faa7e54118f0d33dca4bc8ffcb4c7b7203f673fd351aa6d3a3c40a5494261723a&scene=21#wechat_redirect)

[被骂了十年的国产软件，却成了世界之最...](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534186&idx=1&sn=b4a823b7a6fe0fc4d42b9e97b0f24825&chksm=e9182376de6faa60e72a5cfb2958db50431e1dff641603447b838416ff923f5f8a0ac0742046&scene=21#wechat_redirect)

[Facebook裁员 11000 人！马克·扎克伯格发给员工的信爆光](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534144&idx=1&sn=fc4939d1c376b1e304e5502a83a3d937&chksm=e918235cde6faa4ab65cc0acd1bee9912060b21d24f2bf9330b4d3fd9cd33574d344fb7db464&scene=21#wechat_redirect)

[比 Nginx 性能更强的下一代 Web 服务器](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247534132&idx=1&sn=5608c1ec5252ab364bdb7a1111a48100&chksm=e9182328de6faa3e8a21f9c5e205297f199e36184db4146572c86e01c654dfd3b62a44913ad0&scene=21#wechat_redirect)

![](170-DataGrip 真的牛逼 ，吊打 Navicat！只是你不会用而已。。。/img_053.png)

**转发 关注**

**点亮下方“在看”图标**

**更多人看到**
