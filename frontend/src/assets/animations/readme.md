# Animations — 动画资源

## 用途

存放动画相关的静态资源文件。

## 当前状态

此目录为空 — 当前使用 CSS 动画（`EntryAnimation.vue`）。

## 预留接口

后续可替换为：

| 类型 | 文件格式 | 说明 |
|------|---------|------|
| Lottie | .json | 使用 lottie-web 播放，通过 useAnimation composable 切换 |
| GIF | .gif | 直接使用 img 标签播放 |
| MP4 | .mp4 | 使用 video 标签作为背景动画 |

## 使用方式

修改 `src/components/animation/EntryAnimation.vue` 中的 `animationType` 参数。
