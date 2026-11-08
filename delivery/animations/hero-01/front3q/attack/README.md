# 沈青岚 · 标准2D六帧普通攻击

本动作已通过本阶段逐帧、透明边缘、明暗底、导出及原速播放检查；未在Unity中接入验证。其余角色/动作不因此视为完成。

- `frames/frame-00.png` 至 `frame-05.png`：6张真实RGBA序列，统一1344×1344，不逐帧裁边，不镜像。
- `atlas.png`：4096×2736打包图，3列2行，非原生4K生成；`atlas.json`含左上与Unity左下Rect。
- `animation.json`：帧时长 `[100,120,70,100,120,140]` 毫秒，总650毫秒，`loop=false`，`impact`事件位于290毫秒。
- `previews/attack-light-512.gif`、`attack-dark-512.gif`：按同一650毫秒时序循环展示；GIF循环仅供观察，游戏动作仍为单次播放。
- `previews/player.html`：本地打开，原速播放一次、逐帧拖动及切换明暗底。
- `previews/contact-light.png`、`contact-dark.png`：6帧及对应时长。
- `delivery-manifest.json`：正式文件与逐帧生成来源索引，各输出旁有加工记录。

源画稿为6张独立模型绘制的1254×1254图。1344画布来自四周补45像素透明边，细节未放大。采用第4帧v2，针对后脚位置返修；未把两个版本当作两帧使用。

本动作没有跳跃。依据实际可见靴面作Y配准来修正独立生成的构图漂移，统一身体缩放为1，不按Alpha边界裁切或缩放。左上根点为 `(715,1252)`，Unity左下归一化Pivot为 `(715/1344, 1-1252/1344)`。坐标单位为像素，+X右、+Y下；朝向为正面略3/4，攻击朝屏幕左。

Unity导入建议：PNG序列为Single Sprite，图集为Multiple Sprite；Full Rect、Bilinear、Clamp、关闭Mipmap、PPU100作为起点。使用机器Rect与Pivot，不自动Trim/旋转。此处只提供美术和导入数据，没有Animator、Prefab、C#或业务实现。

实际型号/质量沿每张生成来源查询；内置工具未披露时为未确认，不把项目配置目标当作实际返回。
