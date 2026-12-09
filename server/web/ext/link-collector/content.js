/* 知识库链接采集器 · 就绪探针
 * 只做一件事：在页面根节点打一个标记，让知识库面板知道扩展已装。
 * 不读取页面内容、不发请求、不注入 UI。
 */
(function () {
  try {
    document.documentElement.setAttribute("data-kb-link-collector", "1");
  } catch (e) {}
})();