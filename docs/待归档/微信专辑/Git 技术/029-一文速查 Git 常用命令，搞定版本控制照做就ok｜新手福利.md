---
title: "一文速查 Git 常用命令，搞定版本控制照做就ok｜新手福利"
author: "民工哥技术之路"
date: 2019-11-22
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490976&idx=2&sn=f2d1c9e39375c1235a7c96191e6cc8be&chksm=e91b78bcde6cf1aa82eab8c794b0b155bec7afdffe0fe354c8553c306e676e4ee560c0fc7c15#rd
tags: [wechat]
---
每天**10点**为你分享不一样的干货

![](029-一文速查 Git 常用命令，搞定版本控制照做就ok｜新手福利/img_002.png) [**读者福利！多达 2048G 各种资源免费赠送**](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247490223&idx=5&sn=ae26450d2006d7f086c729495b406b6a&chksm=e91b7fb3de6cf6a5b22940c673e0b5f57ae9c8c8aa7f3d753802fa278ecb07d218c0ac4d4bf4&scene=21#wechat_redirect)![](029-一文速查 Git 常用命令，搞定版本控制照做就ok｜新手福利/img_003.png)

## **分支操作：**

1. git branch 创建分支
2. git branch -b 创建并切换到新建的分支上
3. git checkout 切换分支
4. git branch 查看分支列表
5. git branch -v 查看所有分支的最后一次操作
6. git branch -vv 查看当前分支
7. git brabch -b 分支名 origin/分支名 创建远程分支到本地
8. git branch --merged 查看别的分支和当前分支合并过的分支
9. git branch --no-merged 查看未与当前分支合并的分支
10. git branch -d 分支名 删除本地分支
11. git branch -D 分支名 强行删除分支
12. git branch origin :分支名 删除远处仓库分支
13. git merge 分支名 合并分支到当前分支上

## **暂存操作：**

1. git stash 暂存当前修改
2. git stash apply 恢复最近的一次暂存
3. git stash pop 恢复暂存并删除暂存记录
4. git stash list 查看暂存列表
5. git stash drop 暂存名(例：stash@{0}) 移除某次暂存
6. git stash clear 清除暂存

## **![](029-一文速查 Git 常用命令，搞定版本控制照做就ok｜新手福利/img_004.jpeg)回退操作：**

1. git reset --hard HEAD^ 回退到上一个版本
2. git reset --hard ahdhs1(commit_id) 回退到某个版本
3. git checkout -- file撤销修改的文件(如果文件加入到了暂存区，则回退到暂存区的，如果文件加入到了版本库，则还原至加入版本库之后的状态)
4. git reset HEAD file 撤回暂存区的文件修改到工作区

## **标签操作：**

1. git tag 标签名 添加标签(默认对当前版本)
2. git tag 标签名 commit_id 对某一提交记录打标签
3. git tag -a 标签名 -m '描述' 创建新标签并增加备注
4. git tag 列出所有标签列表
5. git show 标签名 查看标签信息
6. git tag -d 标签名 删除本地标签
7. git push origin 标签名 推送标签到远程仓库
8. git push origin --tags 推送所有标签到远程仓库
9. git push origin :refs/tags/标签名 从远程仓库中删除标签

### **常规操作：**

1. git push origin test 推送本地分支到远程仓库
2. git rm -r --cached 文件/文件夹名字 取消文件被版本控制
3. git reflog 获取执行过的命令
4. git log --graph 查看分支合并图
5. git merge --no-ff -m '合并描述' 分支名 不使用Fast forward方式合并，采用这种方式合并可以看到合并记录
6. git check-ignore -v 文件名 查看忽略规则
7. git add -f 文件名 强制将文件提交

### **git创建项目仓库：**

1. git init 初始化
2. git remote add origin url 关联远程仓库
3. git pull
4. git fetch 获取远程仓库中所有的分支到本地

### **忽略已加入到版本库中的文件：**

1. git update-index --assume-unchanged file 忽略单个文件
2. git rm -r --cached 文件/文件夹名字 (. 忽略全部文件)

### **取消忽略文件：**

1. git update-index --no-assume-unchanged file

### **拉取、上传免密码：**

1. git config --global credential.helper store

作者：命中水

原文：http://h5ip.cn/96CR

关注 **民工哥技术之路**微信公众号对话框回复关键字：**1024**可以获取一份最新整理的技术干货：包括系统运维、数据库、redis、MogoDB、电子书、Java基础课程、Java实战项目、架构师综合教程、架构师实战项目、大数据、Docker容器、ELK Stack、机器学习、BAT面试精讲视频等。
