---
tags:
  - kvm
  - libvirt
  - openEuler
  - 虚拟化
  - 项目实战
---

# KVM 虚拟化平台 + WebVirtCloud 面板

> 本章在宿主机 **192.168.7.130**（openEuler 24.03 LTS-SP3）上操作。
> 目标：把一台机器变成"能开虚拟机、能用浏览器管"的小型 VPS 平台——底层 KVM，上层 WebVirtCloud 面板。
> 做完之后你手里会有：可用的 KVM 加速环境、`http://192.168.7.130/` 的 Web 控制台、一台能 SSH 登录的 KVM 虚拟机。

前几章用 Docker 容器冒充"虚拟主机"，内核共享、隔离弱。本章换成真虚拟化，每台 VM 有独立内核，才是 VPS 售卖平台该有的形态。部署完成后 LXC 那套已整体清退（见第 10 节）。

## 1 前置：确认硬件虚拟化可用

KVM 依赖 CPU 虚拟化指令集（Intel VT-x / AMD-V）。如果这台 openEuler 本身跑在 VMware Workstation 里，**必须在宿主机勾选"虚拟化 Intel VT-x/EPT"**，否则 `/dev/kvm` 不会出现。

```bash
grep -cE 'vmx|svm' /proc/cpuinfo     # 标志数应 > 0
ls -l /dev/kvm                        # 应为 crw-rw---- root kvm 10, 232
systemd-detect-virt                   # 本机环境返回 vmware
```

没有 `/dev/kvm` 先别往下走。VMware Workstation 处理方式：关机 → 虚拟机设置 → 处理器 → 勾选虚拟化 → 开机。

## 2 安装 KVM / libvirt 组件

```bash
dnf install -y libvirt libvirt-daemon-kvm libvirt-client \
               qemu qemu-system-x86_64 qemu-img \
               virt-install python3-pip genisoimage
```

**坑：包名不是 `qemu-system-x86`。** openEuler 上写这个名字会整条命令报"无匹配的软件包"全部失败，正确是 `qemu` + `qemu-system-x86_64`。

实测版本：

| 组件 | 版本 |
|---|---|
| libvirt | 9.10.0-47 |
| qemu | 8.2.0-94 |
| virt-install | 4.1.0 |

## 3 启动并验证 KVM 加速

```bash
systemctl enable --now libvirtd
virt-host-validate qemu        # 应全项 PASS

# 裸跑验证，不启动虚拟机定义
timeout 10 qemu-system-x86_64 -accel kvm -m 256 -display none
```

出现 `qmp cont is received and vm is started` 说明 KVM 加速真实生效（不是 TCG 软件模拟）。

默认 NAT 网络 `virbr0`（192.168.122.0/24），`virsh net-list` 应看到 `default` 活动且自启。

## 4 安装 WebVirtCloud 面板

选型理由：开源、仓库活跃、Django 5.2 LTS、官方安装器**明确支持 openEuler 24.03 LTS**。功能覆盖建 VM / 克隆 / 快照 / 迁移 / noVNC 与串口控制台 / 存储池 / 网络池 / 用户配额 / REST API。

先备份现有 nginx 二进制（本机 nginx 是自编译带 `stub_status` 的，安装器会动 nginx 配置）：

```bash
cp -a /usr/sbin/nginx /usr/sbin/nginx.pre-wvc.$(date +%Y%m%d%H%M%S)
```

安装（只有两处交互：是否配置 FQDN、noVNC 端口）：

```bash
printf 'n\n\n' | bash /tmp/install.sh
```

固定位置：

| 项 | 路径 / 值 |
|---|---|
| 代码目录 | `/srv/webvirtcloud`（venv 在其下 `venv/`） |
| 数据目录 | `/srv/webvirtcloud/data`（sqlite、`admin_password`） |
| 初始管理员 | `admin`，密码见 `cat /srv/webvirtcloud/data/admin_password` |
| 运行用户 | `nginx` |
| gunicorn | `127.0.0.1:8002` |
| noVNC / socketio | `127.0.0.1:6080` / `6081` |

## 5 两处必改的坑

### 5.1 端口 8000 被占用

`webvirt-cloud` 反复 `activating (auto-restart)`，日志报 `Address already in use ('127.0.0.1', 8000)`。

本机 8000 / 8001 已被 **mkdocs 文档站**占用（`mkdocs serve`、`mike serve`），绝不能杀。改面板端口：

```bash
sed -i 's/127.0.0.1:8000/127.0.0.1:8002/' /srv/webvirtcloud/gunicorn.conf.py
sed -i 's/127.0.0.1:8000/127.0.0.1:8002/' /etc/nginx/conf.d/webvirtcloud.conf
systemctl restart webvirt-cloud nginx
```

### 5.2 libvirtd 被安装器停掉

```bash
systemctl enable --now libvirtd
```

## 6 把本机 libvirt 接入面板

面板与 KVM 同机时用 **local socket**，不需要 SSH/TCP。连接类型常量在 `vrtManager/connection.py`：TCP=1、SSH=2、TLS=3、**本地 socket=4**。

```bash
cd /srv/webvirtcloud
./venv/bin/python manage.py shell -c "
from vrtManager.models import Compute
Compute.objects.create(name='local-kvm', hostname='localhost', login='', type=4)
"
```

验证面板运行用户能连：

```bash
sudo -u nginx ./venv/bin/python -c "
import libvirt
c=libvirt.open('qemu:///system')
print('VMs', [d.name() for d in c.listAllDomains()])
print('pools', [p.name() for p in c.listAllStoragePools()])
"
```

## 7 准备云镜像

VPS 平台不用 ISO 手装，直接上 cloud image（qcow2 + cloud-init）。

实测可用的源（2026-12）：

| 源 | 结果 |
|---|---|
| cirros 各镜像站 | 302/超时/404 |
| openEuler 官方 virtual 目录 | qcow2 全 404 |
| **mirrors.aliyun.com/rockylinux/9/images/x86_64/** | **可用**，649MB |
| mirrors.ustc / sjtug | 0 KB/s |

```bash
cd /var/lib/libvirt/images
curl -L -C - -o rocky9-base.qcow2 \
  https://mirrors.aliyun.com/rockylinux/9/images/x86_64/Rocky-9-GenericCloud-Base.latest.x86_64.qcow2
```

速度只有 0.3～0.5MB/s，前台跑会被 SSH 断开杀掉。用 systemd 托管 + 循环续传脚本 `/usr/local/bin/rocky-dl.sh`：

```bash
systemd-run --unit=rocky-dl --no-block /bin/bash /usr/local/bin/rocky-dl.sh
ls -l /var/lib/libvirt/images/rocky9-base.qcow2   # 完整应为 649199616 字节
```

镜像信息：虚拟大小 **10 GiB**，实际占用 619 MiB。

## 8 创建第一台 KVM 虚拟机

### 8.1 做 overlay 磁盘（大小必须等于模板）

```bash
cd /var/lib/libvirt/images
qemu-img create -f qcow2 -b /var/lib/libvirt/images/rocky9-base.qcow2 \
  -F qcow2 /var/lib/libvirt/images/vps-kvm01.qcow2
qemu-img info vps-kvm01.qcow2 | grep "virtual size"   # 必须 10 GiB
```

**这里是最容易翻车的一步**：如果写成 `... vps-kvm01.qcow2 8G`，overlay 虚拟大小 8G 小于模板的 10G，分区表和文件系统尾部被截断，开机后 dracut 直接进 `emergency mode`，根分区挂不上。**不带 size 参数，让它继承 backing 的大小**。

### 8.2 生成 cloud-init seed

virt-install 4.1 的 `--cloud-init` 不支持 `root-password=` 键（会报"未知 --cloud-init 选项"），改用标准 seed ISO：

```bash
mkdir -p /tmp/vpsseed && cd /tmp/vpsseed
cat > user-data << "EOF"
#cloud-config
hostname: vps-kvm01
preserve_hostname: false
ssh_pwauth: true
disable_root: false
chpasswd:
  expire: false
  list: |
    root:改成你的密码
users:
  - name: root
    lock_passwd: false
runcmd:
  - [ sh, -c, "echo 'PermitRootLogin yes' >> /etc/ssh/sshd_config" ]
  - [ systemctl, restart, sshd ]
EOF
cat > meta-data << "EOF"
instance-id: vps-kvm01-01
local-hostname: vps-kvm01
EOF
genisoimage -output seed.iso -volid cidata -joliet -rock user-data meta-data
```

### 8.3 创建（CPU 必须 host-passthrough 且关闭迁移过滤）

```bash
virt-install --name vps-kvm01 --memory 1536 --vcpus 2 \
  --cpu host-passthrough,check=none \
  --disk path=/var/lib/libvirt/images/vps-kvm01.qcow2,format=qcow2,bus=virtio \
  --disk path=/tmp/vpsseed/seed.iso,device=cdrom \
  --network network=default,model=virtio \
  --os-variant rocky9.0 \
  --graphics vnc,listen=127.0.0.1 \
  --console pty,target_type=serial \
  --noautoconsole --import
```

**第二个必翻车的点**：`--cpu host-passthrough` 建出来的 XML 带 `migratable='on'`，libvirt 会把它传给 qemu 成 `-cpu host,migratable=on`，**过滤掉不可迁移的 CPU 特性**，guest 内 glibc 启动时报：

```
Fatal glibc error: CPU does not support x86-64-v2
```

现象是 VNC 黑屏卡在 `Probing EDD (edd=off to disable)... ok`、没有 DHCP、CPU 时间不涨。修复：

```bash
virsh destroy vps-kvm01
virsh dumpxml vps-kvm01 > /tmp/vps.xml
python3 - << "PY"
import re
p='/tmp/vps.xml'
s=open(p).read()
s=re.sub(r"<cpu mode='host-passthrough' check='none'[^>]*/>",
         "<cpu mode='host-passthrough' check='none' migratable='off'/>", s)
open(p,'w').write(s)
PY
virsh define /tmp/vps.xml
virsh start vps-kvm01
ps -ef | grep "[q]emu-system-x86_64" | head -1 | tr ' ' '\n' | grep -A1 "^-cpu$"
# 必须看到 host,migratable=off
```

### 8.4 验证

```bash
virsh list --all
virsh domifaddr vps-kvm01 --source lease
ssh root@192.168.122.x
```

本机实测：

| 项 | 值 |
|---|---|
| 名称 | vps-kvm01 |
| 规格 | 2 vCPU / 1536MB / 10G overlay（根分区 8.9G） |
| 系统 | Rocky Linux 9.9 (Blue Onyx) |
| 网络 | virbr0 NAT，IP 192.168.122.97 |
| 密码 | 见 seed 的 user-data |
| 控制台 | 面板 → 实例 → 控制台（noVNC） |

## 9 面板使用流程

1. 浏览器打开 `http://192.168.7.130/`，`admin` + `admin_password` 登录。
2. 首次登录强制跳改密页（`UserAttributes.must_change_password=True`），改一次即可。
3. 左侧"实例"能看到 `vps-kvm01`，可开机 / 关机 / 重启 / 挂起，点"控制台"进 noVNC。
4. 新建 VM：选 `local-kvm`、存储池 `images`、填 CPU/内存/磁盘。
5. 快照、克隆、迁移、存储池、网络池都在实例与计算节点页。

## 10 清退 LXC 平台（已执行）

KVM 与 LXC 并存会有两套网桥（`lxcbr0` 10.0.3.x、`virbr0` 192.168.122.x）各管一套 NAT，排障容易串。确定走 KVM 后按下序清理，**先停实例再删，避免删到一半还在跑**：

```bash
# 0) 先备份，出事能回滚
tar czf /root/oe-backup/lxc-last-$(date +%Y%m%d%H%M).tar.gz \
  /usr/local/bin/lxc-vps-*.sh /usr/local/sbin/lxc-vps-nat.sh \
  /etc/systemd/system/lxc-vps-nat.service /etc/lxc

# 1) 停实例
lxc-stop -n vps01 --kill
lxc-stop -n vps02 --kill
lxc-destroy -n vps01 -f
lxc-destroy -n vps02 -f

# 2) 停并禁用服务
systemctl disable --now lxc-vps-nat.service lxc.service lxcfs.service lxc-net.service

# 3) 删自定义资产
rm -f /usr/local/bin/lxc-vps-create.sh /usr/local/bin/lxc-vps-list.sh \
      /usr/local/sbin/lxc-vps-nat.sh /etc/systemd/system/lxc-vps-nat.service
rm -rf /etc/lxc
systemctl daemon-reload

# 4) 卸载软件包
dnf remove -y lxc lxc-libs lxcfs

# 5) 清目录与网桥
umount /var/lib/lxcfs 2>/dev/null; umount /var/lib/lxc/lxcfs 2>/dev/null
rm -rf /var/lib/lxc /var/lib/lxcfs /usr/share/lxc /var/log/lxc
ip link del lxcbr0 2>/dev/null
```

验收（本机实测结果）：

```bash
rpm -qa | grep -i lxc          # 0 条
ip -br link | grep lxcbr0      # 无
systemctl list-unit-files | grep -i lxc   # 0 条
virsh list --all               # vps-kvm01 仍在运行
free -m                        # 可用内存回到 4.6G
```

## 11 踩坑清单

| # | 现象 | 原因 | 处理 |
|---|---|---|---|
| 1 | `dnf install qemu-system-x86` 全条失败 | openEuler 无此包名 | 用 `qemu` + `qemu-system-x86_64` |
| 2 | `/dev/kvm` 不存在 | VMware 未开嵌套虚拟化 | 关机勾 VT-x/EPT 后开机 |
| 3 | `webvirt-cloud` 反复重启 | 8000 被 mkdocs 占用 | gunicorn 与 nginx 反代一起改 8002 |
| 4 | 面板连不上宿主 | 安装器停了 libvirtd | `systemctl enable --now libvirtd` |
| 5 | 首次登录被强制改密 | `must_change_password` | 正常安全设计，改一次 |
| 6 | cirros/openEuler 镜像 404 | 源失效或被墙 | 用阿里云 Rocky 9 cloud image |
| 7 | 前台 curl 下载中断 | SSH 断开杀进程 | systemd-run + `curl -C -` 循环续传 |
| 8 | 黑屏卡 `Probing EDD`、无 DHCP | `-cpu host,migratable=on` 剪掉 x86-64-v2 | XML 设 `migratable='off'` |
| 9 | dracut 进 emergency mode | overlay 8G < 模板 10G，分区被截断 | `qemu-img create` 不带 size |
| 10 | `--cloud-init root-password` 报未知选项 | virt-install 4.1 不支持该键 | 用 genisoimage 做 seed ISO |
| 11 | 建盘报 `Size must be specified for non existent volume` | 目标盘不存在也没给大小 | 上一步显式创建 |

## 12 日常运维命令

```bash
virsh list --all
virsh dominfo vps-kvm01
virsh start|shutdown|reboot vps-kvm01
virsh domifaddr vps-kvm01 --source lease
virsh snapshot-create-as vps-kvm01 snap1
virsh console vps-kvm01          # 串口控制台，退出 Ctrl+]
virsh pool-list --all
virsh net-list --all

systemctl status webvirt-cloud webvirt-novncd webvirt-socketiod
journalctl -u webvirt-cloud -n 30 --no-pager
tail -30 /var/log/libvirt/qemu/vps-kvm01.log
```

## 13 风险与后续

- **不要 `dnf update nginx`**：本机 nginx 自编译带 `stub_status`，升级会被官方包覆盖，监控立刻失效。
- 面板当前是 HTTP 明文，对外暴露前应加 HTTPS 并限制访问来源。
- 容量按"各 VM 内存之和 + 2G 宿主余量"估：本机 7.4G，跑 4～5 台 1G 小机就到顶。
- 新开机器复用流程：`qemu-img create`（不带 size）→ 拷贝 seed ISO → `virt-install`（host-passthrough）→ 改 `migratable='off'` → 开机。
- 可继续加：把模板注册成面板镜像池、用户配额、定时备份到独立磁盘。
