---
tags:
  - kylin
  - v10
  - jf2152
---

# 第14课 Tomcat与JVM基础

!!! note "实验环境"
    银河麒麟高级服务器操作系统 V10 SP3；节点 IP 从 192.168.7.50 开始（见首页节点规划表）。

> —— JDK/Tomcat 关系 → 部署 → server.xml → 连接器 → JVM 内存（第 14 课 / 全系列 47 课）

> 京峰教育 JF2152 班 · 课件2《Linux云计算基础服务篇》

## 一、概念篇：JDK 与 Tomcat 的关系

- Java 程序不能直接跑在操作系统上，必须请“翻译+运行环境”JVM 帮忙。JDK = JVM + 编译器 + 工具包（开发用）；JRE = 只有运行环境。Tomcat 是用 Java 写的 Web 容器——专门伺候 Java Web 程序（JSP/Servlet）的服务器。

| 对比 Nginx | Nginx | Tomcat |
| --- | --- | --- |
| 擅长 | 静态文件、反向代理、超高并发 | 运行动态 Java 应用 |
| 类比 | 前台+传菜员 | 后厨（Java 菜只归它做） |
| 组合 | 生产经典：Nginx 在前收请求，Tomcat 在后干活 | 同左——动静分离的 Java 版 |

- 版本现状：Tomcat 9.0.x（javax.* 包，兼容存量 Java EE 应用）仍在维护但官方已宣布 2027 年 3 月停止支持；Tomcat 10.1/11（jakarta.* 包）是新标准。老项目用 9，新项目直接 10+，两者包名不兼容不能混。JDK 建议用当前 LTS：17 或 21。

## 二、安装部署篇

```bash
# 1) 装 JDK（LTS 17）
dnf install -y java-17-openjdk java-17-openjdk-devel
java -version                    # 确认版本

# 2) Tomcat 9 官方二进制包（解压即用，无需编译）
wget https://dlcdn.apache.org/tomcat/tomcat-9/v9.0.123/bin/apache-tomcat-9.0.123.tar.gz
tar xzf apache-tomcat-9.0.123.tar.gz -C /usr/local/
ln -s /usr/local/apache-tomcat-9.0.123 /usr/local/tomcat   # 软链接方便升级

# 3) 启停
/usr/local/tomcat/bin/startup.sh    # 启动
/usr/local/tomcat/bin/shutdown.sh   # 停止
curl -I http://127.0.0.1:8080       # HTTP/1.1 200 = 活了
```

| Tomcat 目录速查 | 放什么 |
| --- | --- |
| bin/ | 启停脚本（startup/shutdown） |
| conf/server.xml | 主配置（端口/连接器） |
| webapps/ | 应用部署目录（放 war 包或目录） |
| logs/catalina.out | 控制台日志，排错第一现场 |

## 三、原理篇：server.xml 与连接器

<Server port=8005 shutdown=SHUTDOWN>   <!-- 8005:管理口,发SHUTDOWN就停机(生产改掉!) -->   <Connector port=8080 protocol=HTTP/1.1  <!-- 对外服务口 -->              connectionTimeout=20000 />   <Connector port=8009 protocol=AJP/1.3 />  <!-- 与Apache协作用,现在少用可注释 -->   <Engine name=Catalina defaultHost=localhost>     <Host name=localhost appBase=webapps />   <!-- 应用根 -->

| 连接器三种 IO 模式 | 特点 | 现状 |
| --- | --- | --- |
| BIO（阻塞式） | 一个请求占一个线程，并发差 | 早已淘汰 |
| NIO（非阻塞） | 少量线程扛大量连接（epoll 思路） | 8.5+ 默认，选它 |
| APR | 调底层 C 库，性能略优 | 要装原生库，收益有限 |

## 四、使用篇：JVM 内存模型与调优入门

| JVM 内存区 | 干什么 | 调优关注 |
| --- | --- | --- |
| 堆（Heap） | 所有对象的家，分新生代+老年代 | -Xms/-Xmx 设初始和最大堆（两者设相等防抖动） |
| 元空间 | 类信息 | 一般不动 |
| 线程栈 | 每个线程的调用记录 | -Xss512k 可调 |

```bash
# 设 JVM 堆：改 bin/catalina.sh 开头加一行（2G 内存的机器给 1G 堆）
export JAVA_OPTS="-Xms1g -Xmx1g -XX:+HeapDumpOnOutOfMemoryError"
# 重启后验证：
ps -ef | grep java | grep Xmx      # 看到参数生效
```

- -XX:+HeapDumpOnOutOfMemoryError：内存溢出瞬间自动拍“现场照片”（dump 文件），事后能查是谁吃光了内存——生产必开。

## 五、故障排查篇（现象→原因→解决）

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| startup 后 8080 不通 | JDK 没装/端口占用 | java -version；ss -lntp \| grep 8080 |
| 启动慢卡很久 | 熵源不足（SecureRandom） | catalina.sh 加 -Djava.security.egd=file:/dev/./urandom |
| Out of Memory 崩溃 | 堆太小或程序泄漏 | 加大 -Xmx 并开 dump；分析 dump 定位 |
| catalina.out 涨到几十G | 日志没切割 | cron 每日切割压缩，或用 logrotate |

## 进阶篇：部署 war 实战 / 虚拟主机 / JVM 调优工具

### 部署第一个 Java 应用（war 包丢进去就跑）

```bash
# 把应用 war 包放 webapps 下，Tomcat 启动时自动解压部署
cp demo.war /usr/local/tomcat/webapps/
ls /usr/local/tomcat/webapps/      # 出现 demo/ 目录 = 自动解压完成
curl -I http://127.0.0.1:8080/demo/    # 200 = 应用活了
# 应用配置文件一般在 demo/WEB-INF/classes 或 conf/Catalina/localhost
```

### server.xml 配虚拟主机（一台跑两个 Java 站）

<Host name=www.a.com appBase=/data/webapps/a unpackWARs=true autoDeploy=true>   <Context path= docBase=/data/webapps/a/>   # path=空 即根路径 </Host> # DNS/hosts 指过来后按域名分别访问；日志在 Host 内加 <Valve className=AccessLogValve .../>

### JVM 垃圾回收基础（知道原理才能调优）

| 堆分区 | 放什么 | 回收方式 |
| --- | --- | --- |
| 新生代（Eden+2个Survivor） | 新创建的对象（朝生夕死） | Minor GC 频繁但极快 |
| 老年代 | 熬过多次 GC 的长寿对象 | Major/Full GC 慢，停顿长 |
| 元空间 | 类信息 | 一般不用管 |

- 调优核心目标：减少 Full GC 频率和时长。参数组合 -Xms=-Xmx 防堆抖动 + -XX:+UseG1GC（JDK9+ 默认，大堆友好）+ 开 OOM dump。

### JVM 排查三件工具（jps/jstat/jmap）

jps -l                    # 列出本机 Java 进程（等价 ps + 过滤） jstat -gcutil <pid> 1000  # 每秒打印 GC 情况： #   O=老年代占用%  FGC=Full GC次数  FGCT=Full GC总耗时 #   O 长期 90%+ 且 FGC 频繁飙升 = 堆不够或有泄漏 jmap -heap <pid>          # 看堆配置与使用 jmap -dump:live,format=b,file=/tmp/heap.hprof <pid>   # 手动拍堆快照

### 用 systemd 托管 Tomcat（开机自启+崩溃自动拉起）

```bash
cat > /etc/systemd/system/tomcat.service <<'EOF'
[Unit]
Description=Tomcat 9
After=network.target
[Service]
Type=forking
Environment=JAVA_HOME=/usr/lib/jvm/java-17
Environment=CATALINA_PID=/usr/local/tomcat/tomcat.pid
ExecStart=/usr/local/tomcat/bin/startup.sh
ExecStop=/usr/local/tomcat/bin/shutdown.sh
Restart=on-failure
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload && systemctl enable --now tomcat
```

| 再补三个高频坑 | 原因 | 解决 |
| --- | --- | --- |
| 访问 404 但 war 在 | appBase 与 docBase 路径重叠冲突 | 二选一：要么放 webapps 自动部署，要么 Context 指外部目录 |
| 乱码（日志/页面） | file.encoding 不一致 | JAVA_OPTS 加 -Dfile.encoding=UTF-8 |
| OutOfMemoryError: Metaspace | 类加载器泄漏/元空间太小 | -XX:MaxMetaspaceSize=256m 起步并查重复部署 |

## 六、目录结构逐个讲（知道东西放哪才会排错）

| 目录 | 放什么 | 排错/使用要点 |
| --- | --- | --- |
| bin/ | 启停脚本 startup.sh/shutdown.sh、catalina.sh | JVM 参数就写在 catalina.sh 里 |
| conf/ | server.xml、web.xml、tomcat-users.xml | 主配置区；web.xml 是全站默认配置 |
| lib/ | Tomcat 自身和全局 jar 包 | 放 JDBC 驱动（数据源连接池要用） |
| logs/ | 各种日志 | catalina.out 是排错第一现场 |
| temp/ | 运行临时文件 | 磁盘满时它的临时文件也会让应用卡死 |
| webapps/ | 应用部署目录 | 一个子目录（或 war 解压后）就是一个应用 |
| work/ | JSP 编译产物（class 缓存） | JSP 改了不生效就清它：rm -rf work/Catalina |

| logs 下五个日志文件分工 | 记什么 |
| --- | --- |
| catalina.out | 控制台全部输出（含启动报错、System.out 打印） |
| catalina.YYYY-MM-DD.log | Tomcat 引擎自身的运行日志 |
| localhost.YYYY-MM-DD.log | 应用初始化/加载报错（class 找不到常在这） |
| localhost_access_log.YYYY-MM-DD.txt | 访问日志（类似 Nginx access.log） |
| manager.log | 管理后台操作日志 |

## 七、server.xml 逐段精讲（完整版）

<Server port="8005" shutdown="SHUTDOWN">   <!-- 顶层：telnet 连 8005 发字符串 SHUTDOWN 即停机——生产必须改成随机口令并换端口 -->   <Service name="Catalina">     <Connector port="8080" protocol="HTTP/1.1"                connectionTimeout="20000"      <!-- 等客户端发完请求 20 秒 -->                maxThreads="200"               <!-- 工作线程上限：同时最多处理200个请求 -->                acceptCount="100"              <!-- 线程满后排队数，超出拒绝 -->                URIEncoding="UTF-8"            <!-- URL 中文不乱码（9.0默认UTF-8） -->                compression="on" />            <!-- gzip 压缩，与 Nginx gzip 二选一 -->     <Connector port="8009" protocol="AJP/1.3" />  <!-- 配老 Apache 用，纯 Nginx 架构可注释 -->     <Engine name="Catalina" defaultHost="localhost">       <!-- 引擎：把请求按域名分给下面哪个 Host -->       <Host name="localhost" appBase="webapps" unpackWARs="true" autoDeploy="true">         <!-- unpackWARs=自动解压war包  autoDeploy=热部署 -->         <Valve className="org.apache.catalina.valves.AccessLogValve" ... />       </Host>     </Engine>   </Service> </Server>

| Connector 关键参数调优卡 | 默认 | 建议 |
| --- | --- | --- |
| maxThreads | 200 | CPU 核数×100 起步，压测找拐点，线程多了切换反而慢 |
| acceptCount | 100 | 突发排队容量，太小高并发直接拒连 |
| connectionTimeout | 20s | 够用，别改太大占着线程 |
| maxConnections | 8192(NIO) | 同时持有的连接数上限 |

- 三层定位口诀：Connector 管“接客”（网络层），Engine/Host 管“找店”（域名路由），Context/应用管“做菜”（业务层）。8080 不通查 Connector，域名走错查 Host，应用 404 查 webapps。

## 八、JVM 内存模型深挖（生活类比版）

把 JVM 想成一家工厂：堆是车间+仓库（所有产品=对象在这里造、在这里堆）；每个线程是一名单独的工人，他手上的操作手册是线程栈（方法调用、局部变量，私有的）；元空间是图纸档案室（类定义、方法字节码，几乎不随业务涨）；程序计数器是工人手里的进度条（记住执行到哪一行）。

| 五大内存区 | 线程私有？ | 放什么 | 常见报错 |
| --- | --- | --- | --- |
| 堆 Heap | 共享 | 所有 new 出来的对象；分新生代+老年代 | OutOfMemoryError: Java heap space |
| 虚拟机栈 | 私有 | 方法调用的栈帧、局部变量 | StackOverflowError（递归太深） |
| 本地方法栈 | 私有 | native 方法的调用栈 | 同上 |
| 元空间 Metaspace | 共享 | 类元信息（1.8 起取代永久代，用本地内存） | OutOfMemoryError: Metaspace |
| 程序计数器 | 私有 | 当前执行字节码的行号 | 唯一不 OOM 的区 |

| 堆内部比例（背下来） | 占比 | 说明 |
| --- | --- | --- |
| 新生代 = Eden + S0 + S1 | 堆的 1/3 | 新对象先在 Eden，比例 8:1:1 |
| 老年代 | 堆的 2/3 | 熬过 15 次 Minor GC 的对象晋升到这里 |
| 大对象 | 直接进老年代 | 超大数组不进 Eden 免得来回搬 |

```bash
# JDK 17 用统一日志看 GC 动作（启动参数加）
-Xlog:gc*:file=/usr/local/tomcat/logs/gc.log:time,uptime:filecount=5,filesize=20m
# gc.log 关键输出解读：
#   [info][gc] GC(12) Pause Young (G1 Evacuation Pause) 1024M->256M(2048M) 25.3ms
#   GC(12)=第12次回收；Pause Young=年轻代GC；1024M->256M=回收后从1G降到256M；
#   (2048M)=堆总量；25.3ms=停顿时长——用户请求在这 25ms 里被暂停（STW）
```

## 九、GC 基础与常用 JVM 参数表

| 必会参数 | 作用 | 建议 |
| --- | --- | --- |
| -Xms / -Xmx | 初始堆 / 最大堆 | 两者相等，避免堆来回伸缩 |
| -Xmn | 新生代大小 | G1 下不用手设 |
| -Xss | 单线程栈大小 | 512k 默认够用 |
| -XX:MaxMetaspaceSize | 元空间上限 | 256m 起步，防类加载泄漏吃光内存 |
| -XX:+UseG1GC | G1 收集器 | JDK9+ 默认，大堆友好 |
| -XX:MaxGCPauseMillis | G1 目标停顿毫秒数 | 200 左右，别贪小 |
| -XX:+HeapDumpOnOutOfMemoryError | OOM 自动拍堆快照 | 生产必开 |
| -XX:HeapDumpPath | dump 文件落盘目录 | 指向大盘分区 |

| 垃圾收集器演进一览 | 特点 | 时代 |
| --- | --- | --- |
| Serial | 单线程，全停顿 | 上古，客户端小内存 |
| Parallel | 多线程回收，吞吐优先 | JDK8 默认，停顿较长 |
| CMS | 并发回收降停顿（已移除） | JDK9 弃用 14 移除 |
| G1 | 分区域回收，可控停顿 | JDK9+ 默认，当前主流 |
| ZGC | 亚毫秒级停顿，超大堆 | JDK17+ 渐成熟，新趋势 |

- Full GC 触发三条件：老年代满、元空间满、System.gc() 被显式调用。Full GC 是全堆大扫除，停顿最痛——调优核心就是少触发 Full GC。

## 十、OOM 排查实战案例（jmap/jstat 输出逐行读）

场景：Tomcat 每天凌晨变卡，最终 OutOfMemoryError 崩溃。按四步走：

```bash
# 第1步 找进程：
jps -l
# 1567 org.apache.catalina.startup.Bootstrap   <- Tomcat 主类，pid=1567

# 第2步 jstat 持续观察 GC（每秒1次共10次）
[root@jfedu ~]# jstat -gcutil 1567 1000 10
#   S0     S1     E      O      M     YGC    YGCT   FGC   FGCT
#   0.00  45.20  98.10  96.50  92.30  420   8.301    15  60.442
# 逐列读：E=Eden 98%快满；O=老年代 96.5%且回收不下来（危险）；
# M=元空间92%；FGC=Full GC 已15次、累计耗时 60 秒——每分多钟卡一次，典型堆不够或泄漏

# 第3步 看是谁占的堆：按类型统计大对象 Top10
jmap -histo:live 1567 | head -15
#  num  #instances  #bytes  class name
#   1:     215000  50230000  byte[]        <- 某种数据在疯狂堆byte数组
#   2:      98000  23520000  java.util.HashMap$Node   <- Map 没清理

# 第4步 抓完整堆快照离线分析（MAT/VisualVM 打开看支配树）
jmap -dump:live,format=b,file=/tmp/heap.hprof 1567
```

- 内存泄漏四大惯犯：① static 集合只加不清；② 数据库/HTTP 连接用完没 close；③ ThreadLocal 用完没 remove（线程池复用线程时积攒）；④ 大查询一次性加载百万行进 List。代码修复之外，pm.max_requests 式的兜底是调大 -Xmx + 定时重启应急，但根治必须改代码。

## 十一、面试题篇：Tomcat/JVM 八问速答

| 面试题 | 参考答法 |
| --- | --- |
| JDK/JRE/JVM 关系？ | JDK=JRE+开发工具，JRE=JVM+核心类库，三层包含 |
| Tomcat 三个端口？ | 8080 HTTP 服务 / 8005 SHUTDOWN 管理 / 8009 AJP |
| BIO/NIO 区别？ | BIO 一连接一线程；NIO 多路复用少量线程扛大量连接，8.5+ 默认 NIO |
| JVM 内存分区？ | 堆（新生代+老年代）、线程栈、元空间、程序计数器、本地方法栈 |
| -Xms 和 -Xmx 为什么设相等？ | 避免堆频繁扩容/收缩带来的抖动与额外 GC |
| Full GC 频繁怎么查？ | jstat -gcutil 看老年代回收率，jmap -histo 找大对象，dump 用 MAT 分析 |
| OOM 排查流程？ | 开 HeapDumpOnOutOfMemoryError -> 拿 dump -> MAT 看支配树定位泄漏类 |
| JSP 改了不生效？ | 清 work/Catalina 编译缓存重启 |
| Tomcat 和 Nginx 谁做 gzip？ | 有 Nginx 前置时由 Nginx 统一压缩，Tomcat 关闭省 CPU |
| 堆 dump 文件怎么分析？ | MAT/VisualVM 打开 hprof，看支配树和 Leak Suspects 报告 |

## 十四、Tomcat 性能优化全景（连接器 + 线程池 + 压缩）

```bash
# server.xml：先用共享线程池，再让连接器引用（比每连接器独立线程池好管理）
<Service name="Catalina">
  <Executor name="tomcatThreadPool"
            namePrefix="catalina-exec-"
            maxThreads="200"          <!-- 最大工作线程=最大并发处理能力 -->
            minSpareThreads="20"/>    <!-- 常备空闲线程，避免高峰现拉人 -->
  <Connector port="8080" protocol="org.apache.coyote.http11.Http11NioProtocol"
             executor="tomcatThreadPool"
             connectionTimeout="20000"
             maxConnections="8192"       <!-- NIO 下同时持有的连接上限 -->
             acceptCount="100"
             compression="on"            <!-- 响应 gzip 压缩 -->
             compressionMinSize="2048"   <!-- 超过2K才压，小响应压了白费 -->
             compressibleMimeType="text/html,text/css,application/javascript" />
</Service>
```

| 容量估算公式（面试可用） | 说明 |
| --- | --- |
| maxThreads ≈ 预估并发峰值 | JVM 堆 2G、单请求平均 50ms，200 线程理论 4000 QPS 量级 |
| acceptCount = 排队缓冲 | 线程打满时先排队，超过即拒绝——高峰拒绝好过全员卡死 |
| maxConnections | NIO 8192 默认够用；反代场景 Nginx keepalive 会占连接 |
| 压缩与 Nginx 二选一 | 前面有 Nginx 时通常由 Nginx 统一 gzip，Tomcat 关压缩省 CPU |

- 压测验证闭环：ab -n 5000 -c 200 http://127.0.0.1:8080/ 对比调参前后的 Requests per second 与 Failed requests；同时 top 看 CPU 是否先于吞吐饱和——数据说话，不玄学调优。

## 十五、manager 管理应用与热部署（网页上发 war 包）

```bash
# 1) 配管理员账号（conf/tomcat-users.xml；默认为空即无权访问）
<role rolename="manager-gui"/>
<role rolename="manager-script"/>          <!-- 给 CI 工具用脚本通道 -->
<user username="admin" password="Tm@123456"
      roles="manager-gui,manager-script"/>
# 2) 重启后访问 http://IP:8080/manager/html：网页上可上传 war、启停/重载应用
# 3) 脚本化发布（CI/CD 常用一行命令完成上线）：
curl -u admin:Tm@123456 -T demo.war \
  "http://127.0.0.1:8080/manager/text/deploy?path=/demo&update=true"
# update=true：覆盖旧版本；返回 OK 即部署完成
```

| manager 相关要点 | 说明 |
| --- | --- |
| 403 Access Denied | roles 少配了 manager-gui，或来源 IP 不在白名单 |
| manager 应用必须加固 | 改强密码 + 限内网 allow，否则等于把部署权暴露公网 |
| 热部署 vs 重启 | autoDeploy 适合小更新；改 JVM 参数必须重启才生效 |

## 十六、Nginx + Tomcat 动静分离整合（Java 版收官实战）

```bash
# Nginx 在前 80 收客：静态自己发，jsp/do 转给 Tomcat 8080
upstream tomcat_pool {
    server 127.0.0.1:8080;
}
server {
    listen 80;  server_name app.jfedu.net;
    location ~* \.(html|css|js|png|jpg|gif|ico)$ {
        root /data/app/static;       # 静态资源剥离到 Nginx 本地
        expires 7d;
    }
    location / {
        proxy_pass http://tomcat_pool;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
# 验证：curl 静态图 200 且响应头 Server: nginx；
# curl /index.jsp 由 Tomcat 返回——动静分离 Java 版完成
```

- 这套架构就是课程开头“Nginx 前台 + Tomcat 后厨”的最终形态：Nginx 用 epoll 抗住全部连接，静态资源秒回，动态请求排队转给 Tomcat；再往后就是第 21 课给 Nginx 做 Keepalived 双机热备，形成完整企业接入层。

## 十七、新手练习清单（本课作业）

| 8 道练习 | 考核点 |
| --- | --- |
| 1. 装 JDK17 + Tomcat9 并 curl 8080 验证 | 部署基本功 |
| 2. 用 systemd 托管并开机自启 | 服务管理 |
| 3. 部署一个 war 包并访问 | 应用上线 |
| 4. 改 catalina.sh 设 -Xms1g -Xmx1g 并 ps 验证 | JVM 参数 |
| 5. jps/jstat 观察一次 GC 并抄下输出解读 | 排错工具 |
| 6. 配 manager 账号从浏览器发布应用 | 管理界面 |
| 7. Nginx 反代 Tomcat 并做动静分离 | 架构整合 |
| 8. 制造 StackOverflowError（写个死递归）并从 catalina.out 定位 | 日志排错 |

## 十八、速查小结

| 要点 | 一句话记忆 |
| --- | --- |
| 关系链 | JDK 装 → Tomcat 解压即用 → war 丢 webapps |
| 端口三件套 | 8080 服务 / 8005 管理 / 8009 AJP |
| 调优两抓手 | 连接器用 NIO，堆用 -Xms=-Xmx |
| 排错 | catalina.out 是第一现场 |

口诀：Java 程序 JVM 装，Tomcat 解压就能跑；8080 对外 8005 管，NIO 连接并发强；堆大小心 OOM 崩，dump 现场要开好；动静分离 Nginx 前，catalina 日志找。

> —— 京峰教育 JF2152 班课程笔记，配套命令均可在实验环境直接复制执行 ——
