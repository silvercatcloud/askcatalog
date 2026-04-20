# 04 Web Output

## 目标输出
- `website_out/index.html`
  - 产品卡片列表
  - 搜索和过滤功能
  - 参数矩阵过滤入口
  - RFQ 侧栏
  - FFF 分析 modal
- `website_out/product-detail.html`
  - 单产品详情页
  - 规格、工程数据、FFF 对比表
  - 来源文件与推荐应用场景

## 静态页面规范
- 页面应从 `processed/*.json` 自动加载数据
- 目录结构建议：
  - `website_out/index.html`
  - `website_out/product-detail.html`
  - `website_out/styles-viasurg.css`
  - `website_out/scripts.js`（可选）

## 组件定义
- 产品卡片
  - 名称、型号、制造商
  - 关键参数摘要
  - FFF 分析按钮
- 参数矩阵过滤
  - 支持按 `尺寸规格`、`材质`、`认证` 等筛选
  - 勾选后直接缩小产品列表
- FFF Modal
  - 对比竞品参数与我们的优势
  - 显示数据来源

## 说明
- `docs/` 不是放 PDF 的地方
- `raw_md/` 仍保留原始文本输入
- `docs/` 放的是“生成规则、数据规范、agent 参考文本”
