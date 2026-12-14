---
title: "超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志"
author: "民工哥技术之路"
date: 2020-06-11
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247494581&idx=1&sn=cea78b2ae58fdf4066d926dd104bfdcb&chksm=e9188ea9de6f07bf3494df490ed22388bb9a37e90d1f804b3387ce7317c0d735d9e04449d513#rd
tags: [wechat]
---
## **一、直接通过filebeat采集日志到ES**

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_002.png)

```
- type: log
# Change to true to enable this input configuration.
  enabled: true
# Paths that should be crawled and fetched. Glob based paths.
  paths:
#- /var/log/*.log
    - /usr/local/nginx/logs/*.log
#- c:\programdata\elasticsearch\logs\*
```

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_003.png)

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_004.png)

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_005.png)

```
./filebeat -e -c filebeat.yml -d "publish"
```

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_006.png)

可以看到nginx中的access.log和error.log的日志都已经上来了。

在kibana中通过filebeat-*过滤看filebeat的索引，可以看到通过filebeat采过来的数据。

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_007.png)

## **二、通过filebeat采集日志到logstash再送到ES**

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_008.png)

```
input {
    beats {
        port => "5044"
    }
}
output {
    elasticsearch { hosts => ["172.28.65.24:9200"] }
    stdout { codec => rubydebug}
}
```

```
bin/logstash -f filebeat-pipeline.conf --config.reload.automatic
```

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_009.png)

启动以后可以看到logstash的启动日志5044端口的服务已经起了，可以接受通过filebeat通过5044端口传过来的数据了。

**接下来配置filebeat：**

在filebeat的安装目录找到filebeat.yml 配置获取日志文件的路径及输出到logstash的配置。不直接输出到ES了。

**具体配置如下：**

将output.elasticsearch的配置屏蔽，配置output.logstash，配置正确的logstash的服务主机和端口。

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_010.png)

```
./filebeat -e -c filebeat.yml -d "publish"
```

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_011.png)

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_012.png)

## **三、直接通过rsyslog采集日志到logstash在送到ES**

在很多情况下你需要采集的web服务器并不是自己能够控制的，不是说你想装filebeat就可以让你装的，这时候就可以要求目标数据源通过 syslog 的方式将日志发出来。我们可以再通过 logstash送到ES或其他的日志存储处理平台。

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_013.png)
通过syslog往日志服务器上发nginx的日志有两种方式，一种就是利用nginx的配置往外发日志，一种就是通过配置linux的rsyslog的配置往外发日志。

**1、通过nginx配置发送syslog到logstash**

具体配置如下：

在nginx的配置文件nginx.conf中，在server下配置access_log和error_log的输出方式

```
access_log syslog:server=172.28.65.32:514,facility=local7,tag=nginx_access_log,severity=info;

error_log syslog:server=172.28.65.32:514,facility=local7,tag=nginx_error_log,severity=info;
```

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_014.png)

配置完成后执行 ./nginx -s reload 使配置生效。这样就通过linux的rsyslog服务将nginx的日志往外发了。

接着来配置logstash的syslog的服务接收配置 。在logstash的安装目录下新建vi syslog-pipeline.conf，syslog-pipeline.conf的具体配置如下：

```
input {
    syslog{
        type => "system-syslog"
        port => 514
    }
}
output {
    elasticsearch {
        hosts => ["172.28.65.24:9200"]
        index => "system-syslog-%{+YYYY.MM}"
    }
    stdout { codec => rubydebug}
}
```

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_015.png)

可以看到logstash启动以后开启了514端口的tcp和upd协议的侦听。

我们访问nginx服务提供的web服务http://172.28.65.32/，在logstash的控制台 可以看到相应的nginx访问access和error的日志

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_016.png)

同样通过Elasticsearch-head在ES 中也可以看到有相应的日志数据

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_017.png)

**2、通过配置rsyslog发送syslog日志到logstash**

有些老版本的nginx不支持配置syslog输出日志，或者说我想输出其他不是nginx的日志该怎么办呢？可以通过直接配置rsyslog的方式来往外发送日志。

在/etc/rsyslog.conf 中配置：

```
$IncludeConfig /etc/rsyslog.d/*.conf
```

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_018.png)

```
$ModLoad imfile
$InputFilePollInterval 1
$WorkDirectory /var/spool/rsyslog
$PrivDropToGroup adm

##Nginx访问日志文件路径，根据实际情况修改:
$InputFileName /usr/local/nginx/logs/access.log
$InputFileTag nginx-access:
$InputFileStateFile stat-nginx-access
$InputFileSeverity info
$InputFilePersistStateInterval 25000
$InputRunFileMonitor

##Nginx错误日志文件路径，根据实际情况修改:
$InputFileName /usr/local/nginx/logs/error.log
$InputFileTag nginx-error:
$InputFileStateFile stat-nginx-error
$InputFileSeverity error
$InputFilePersistStateInterval 25000
$InputRunFileMonitor

*.* @172.28.65:514
```

```
systemctl restart rsyslog
```

![](056-超强干货！通过filebeat、logstash、rsyslog 几种方式采集 nginx 日志/img_019.png)

> *作者：xiejava*

> *https://www.cnblogs.com/xiejava/p/12452434.html*

end

最新整理的 **2TB** 技术干货：包括**架构师实战教程、大数据、Docker容器、系统运维、数据库、redis、MongoDB、电子书、Java基础课程、Java实战项目、ELK Stack、机器学习、BAT面试精讲视频**等。只需在**「****民工哥技术之路」**微信公众号对话框回复关键字：**1024**即可获取全部资料。
