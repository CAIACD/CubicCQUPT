# Icons — 图标资源

## 用途

存放自定义图标文件（SVG/PNG 等）。

## 当前状态

此目录为空 — 当前使用 Element Plus 内置图标库。

## 现有图标来源

- 导航栏图标使用 `@element-plus/icons-vue`
- 其他地方使用 Unicode Emoji

## 扩展说明

如需添加自定义 SVG 图标：

1. 将 .svg 文件放入此目录
2. 在组件中按以下方式引用：

```vue
<template>
  <img src="@/assets/icons/custom-icon.svg" alt="icon" />
</template>
```

或使用 SVG 内联组件方式。
