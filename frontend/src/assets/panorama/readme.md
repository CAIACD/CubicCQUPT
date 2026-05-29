# Panorama — 全景图资源

## 用途

存放 DJI 无人机拍摄的 360° 全景图片，用于 Pannellum 全景展示。

## 文件要求

- 格式：JPEG (.jpg)
- 类型：equirectangular（等距柱状投影）
- 建议分辨率：不低于 4096×2048
- 文件命名：使用英文/拼音，如 `main-gate.jpg`, `library.jpg`

## 当前状态

此目录为空 — 请将 DJI 全景图放入此目录。

## 使用方式

全景图通过 `src/composables/usePanorama.ts` 中的 `imagePath` 参数引用：

```typescript
const panorama = usePanorama('container-id', '/panorama/your-image.jpg')
```

路径相对于 `public/panorama/` 或通过 Vite 静态资源处理。

## 注意事项

- 全景图体积较大，建议压缩后再放入
- 发布前检查全景图方向是否正确（地平线水平）
