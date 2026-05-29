# Layout — 布局组件

## 用途

提供网站整体布局结构，包含导航、页面主体、底部信息。

## 文件列表

| 文件 | 说明 |
|------|------|
| AppLayout.vue | 主页布局：全景背景 + 导航 + 底部备案 |
| SideNav.vue | 左侧导航栏：毛玻璃效果、hover 动画、移动端折叠 |
| FooterBar.vue | 底部备案信息占位 |
| readme.md | 本说明文件 |

## 设计要点

- `AppLayout.vue` 使用 `v-if` 显示在入场动画之后
- `SideNav.vue` 使用 `glass` 毛玻璃类实现半透明效果
- `FooterBar.vue` 预留 ICP/公安备案占位，部署时替换
- 所有布局组件保持白色/透明色系，不干扰全景背景
