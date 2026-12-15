---
title: "硬核干货｜你可能会忽略的 Git 提交规范"
author: "民工哥技术之路"
date: 2019-03-15
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488735&idx=1&sn=52362f2474d9f25c25d41224113f85ca&chksm=e91b71c3de6cf8d5ed887c64ebc4f4bc2b1a3a8f510ad522bbb2b97c650b340cf7aeec889fee#rd
tags: [wechat]
---
> # 来自：Jartto's blog

> 链接：http://jartto.wang/2018/07/08/git-commit/

### **一、为什么需要规范？**

无规矩不成方圆，编程也一样。

如果你有一个项目，从始至终都是自己写，那么你想怎么写都可以，没有人可以干预你。可是如果在团队协作中，大家都张扬个性，那么代码将会是一团糟，好好的项目就被糟践了。不管是开发还是日后维护，都将是灾难。

这时候，有人提出了何不统一标准，大家都按照这个标准来。于是 ESLint，JSHint 等代码工具如雨后春笋般涌现，成为了项目构建的必备良品。

Git Commit 规范可能并没有那么夸张，但如果你在版本回退的时候看到一大段糟心的 Commit，恐怕会懊恼不已吧。所以，严格遵守规范，利人利己。

### **二、具体规则**

**先来看看公式：**

```
<type>(<scope>): <subject>
```

- **type**

用于说明 commit 的类别，只允许使用下面7个标识。

```
feat：新功能（feature）
fix：修补bug
docs：文档（documentation）
style： 格式（不影响代码运行的变动）
refactor：重构（即不是新增功能，也不是修改bug的代码变动）
test：增加测试
chore：构建过程或辅助工具的变动
```

- **scope**

用于说明 commit 影响的范围，比如数据层、控制层、视图层等等，视项目不同而不同。

- **subject**

是 commit 目的的简短描述，不超过50个字符。

> 以动词开头，使用第一人称现在时，比如change，而不是changed或changes

> 第一个字母小写

> 结尾不加句号(.)

### **三、异常处理**

**我们先来看看这个异常提醒：**

```
INVALID COMMIT MSG: does not match "<type>(<scope>): <subject>" ! 
jartto:fix bug 
```

**这里之所以报出这个警告，是因为我的提交出现了两个问题：**

其一，使用了规范外的关键字;

其二，很细节的问题，jartto：后少了空格;

这时候我才回忆起来，当时提交一直失败，情急之下直接强制提交，所以以后的提交都会抱出这个异常。大致意思就是：

> 你的之前的 Commit 不合格～你的之前的 Commit 不合格～你的之前的 Commit 不合格

这时候就很烦了，我们只能去将之前的错误修正，那么如何操作呢?

### **四、如何修改之前的 commit 信息？**

其实并不复杂，我们只需要这样做:

1、将当前分支无关的工作状态进行暂存

```
git stash 
```

2、将 HEAD 移动到需要修改的 commit 上

```
git rebase 9633cf0919^ --interactive
```

3、找到需要修改的 commit ,将首行的 pick 改成 edit

4、开始着手解决你的 bug

5、 git add 将改动文件添加到暂存

6、 git commit –amend 追加改动到提交

7、git rebase –continue 移动 HEAD 回最新的 commit

8、恢复之前的工作状态

```
git stash pop
```

大功告成，是不是想把整个 Commit 都修改一遍，逃～

### **五、项目中使用**

这时候问题又来了，为什么我提交的时候会有警告，这个又是如何做到的呢?

这时候，我们需要一款 Node 插件 validate-commit-msg 来检查项目中 Commit message 是否规范。

1、首先，安装插件：

```
npm install --save-dev validate-commit-msg 
```

2、使用方式一，建立 .vcmrc 文件：

```
{ 
  "types": ["feat", "fix", "docs", "style", "refactor", "perf", "test", "build", "ci", "chore", "revert"], 
  "scope": { 
    "required": false, 
    "allowed": ["*"], 
    "validate": false, 
    "multiple": false 
  }, 
  "warnOnFail": false, 
  "maxSubjectLength": 100, 
  "subjectPattern": ".+", 
  "subjectPatternErrorMsg": "subject does not match subject pattern!", 
  "helpMessage": "", 
  "autoFix": false 
} 
```

3、使用方式二：写入 package.json

```
{ 
  "config": { 
    "validate-commit-msg": { 
      /* your config here */ 
    } 
  } 
}
```

4、可是我们如果想自动使用 ghooks 钩子函数呢？

```
{ 
  … 
  "config": { 
    "ghooks": { 
      "pre-commit": "gulp lint", 
      "commit-msg": "validate-commit-msg", 
      "pre-push": "make test", 
      "post-merge": "npm install", 
      "post-rewrite": "npm install", 
      … 
    } 
  } 
  … 
}
```

在 ghooks 中我们可以做很多事情，当然不只是 validate-commit-msg 哦。

更多细节请参考：https://github.com/conventional-changelog-archived-repos/validate-commit-msg

### **六、Commit 规范的作用**

- 1、提供更多的信息，方便排查与回退;
- 2、过滤关键字，迅速定位;
- 3、方便生成文档;

### **七、生成 Change log**

正如上文提到的生成文档，如果我们的提交都按照规范的话，那就很简单了。生成的文档包括以下三个部分：

- New features
- Bug fixes
- Breaking changes.

每个部分都会罗列相关的 commit ，并且有指向这些 commit 的链接。当然，生成的文档允许手动修改，所以发布前，你还可以添加其他内容。

这里需要使用工具 Conventional Changelog 生成 Change log ：

```
npm install -g conventional-changelog 
cd jartto-domo 
conventional-changelog -p angular -i CHANGELOG.md -w
```

为了方便使用，可以将其写入 package.json 的 scripts 字段。

```
{ 
  "scripts": { 
    "changelog": "conventional-changelog -p angular -i CHANGELOG.md -w -r 0" 
  } 
}
```

这样，使用起来就很简单了：

> npm run changelog

到这里，我们所有的问题都搞明白了，🍻 Cheers～

### **八、总结**

看完文章，你还会如此放荡不羁吗?你还会随心所欲的编写 Commit 吗?你还会如此 git commit -m "hello world"提交吗?

答案是否定的，因为使用了钩子函数，你没有机会了，否则将是无穷无尽的恢复 Commit。这倒可以养成良好的提交习惯~~

**- MORE | 往期精彩文章 -**

- [还真有这么渣渣的公司....](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488722&idx=1&sn=ea5b842ec3cec95a898b01d14f105c8a&chksm=e91b71cede6cf8d8b1b0cb8828c6d2f684f2a0ca976fa24b440e5dd5e4a7774bf9e88d3c369c&scene=21#wechat_redirect)
- [注意！Python开发最容易掉进去的10个坑！](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488722&idx=2&sn=7b0920a2923306dc4d83b5b95c9b7748&chksm=e91b71cede6cf8d87e4dfeb7ca41edd979b89570e8d2bcb6483da5cd5c6e21365b55fa1ba4c3&scene=21#wechat_redirect)
- [最易懂的数据库异地多活方案](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488704&idx=1&sn=0d0794626078ea95c79d04b43632052c&chksm=e91b71dcde6cf8ca0b18dafe50c8e8695dcd8bd6cb9aa6e1536de7b865ab11d00c0c6d8b1c8e&scene=21#wechat_redirect)
- [我们不再需要 Chrome 了？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488703&idx=1&sn=8475d4a337b8d24ec93e7caa6dc6474f&chksm=e91b71a3de6cf8b5235097a71749941ddf9257504cab48fcf7c6082bb282157b41bd971b44a8&scene=21#wechat_redirect)
- [“菜鸟”程序员和“大神”程序员的差别竟然这么大...](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488693&idx=1&sn=b97342a059c846a350d7c661f9341900&chksm=e91b71a9de6cf8bffee509f70ab51d8ba6c5ea17acf25cc42b9976399f9be9326afd46c6b631&scene=21#wechat_redirect)
- [跑路必备｜错误跳槽，何止是穷半年？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488687&idx=1&sn=59a2659a8a15be70d42ec8cfad138e2c&chksm=e91b71b3de6cf8a529218afe9dd5b2c5b66c696205f619e265ba5a0164dfadb4249fe75f65ec&scene=21#wechat_redirect)
- [全球最牛掰的 14 位大神，你知道几个？？](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247488702&idx=2&sn=36060b2dd13944656435d86ac12df433&chksm=e91b71a2de6cf8b428f6899b92a6fe72113858ceca86f2fe86ee0360d7690082d8cd7bb8fb64&scene=21#wechat_redirect)

**如果你喜欢本文**
