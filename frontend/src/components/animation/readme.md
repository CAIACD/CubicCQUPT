# Animation — 动画组件

## 用途

提供网站入场过渡动画，后续可扩展为 Lottie 或 GIF。

## 文件列表

| 文件 | 说明 |
|------|------|
| EntryAnimation.vue | CSS 渐入入场动画（主标题 + 副标题 + 加载指示器） |
| readme.md | 本说明文件 |

## 设计要点

- 使用纯 CSS animation 实现，无需额外依赖
- 标题逐字渐入，副标题延迟出现
- 预留接口：`useAnimation` composable 支持切换为 `lottie` 或 `gif` 类型
- 动画结束后 emit 'animation-end' 事件，由 App.vue 处理页面切换
