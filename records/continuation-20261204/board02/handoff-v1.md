# 桃溪渡四层美术候选接续

本批实际内置生图3次，完成独立table/foreground/props原图，均1672×941真RGBA；沿用本棋盘原有1672×941不透明背景，不复制棋盘01美术。原图在 art/scenes/sources/board-02-*-v1-native.png，真实prompt/call/receipt/ref与capture修正记录在本目录。table首次捕获解析hint目录前缀失败，下一exec捕获了同一次实际返回，captureSameExec=false已如实保留；foreground/props在原调用exec内捕获。三份C原图只复制E，全部hold，未删除。

以1:1原生定位导出1920×1080：背景和桌面offset[124,69]；前景[116,69]；道具[124,0]。只清alpha≤8微弱余量，不改RGB、不缩放、不重画源像素。前景单层左移8px、道具层上移69px是场景图层排布，不是角色脚位注册。background外侧透明留边[124,69,124,70]保留；QA仅在中性纸色上显示留边，不程序绘画环境。四层完整候选及composite：delivery/boards/board-02/candidates/complete-20261204-v1/。

完整离线美术预览：previews/continuation-20261204/board02/index.html，包含14灵侍、上下英雄、10张手牌/10张牌背、资源回合HUD、点击手牌放大与真实青竹剑客攻击640ms原速预览。攻击GIF在同目录gameplay-attack-original-timing-960.gif。全部只是离线美术／坐标演示，不提供客户端代码。

QA：前景/道具在固定净空rect[325,248,1595,887]内alpha像素0；14位置静态遮挡0，25目标框冲突0；95个已有动作包在14位置共1330次固定display scale/root包围盒探测无越界/前景/props警告。四图层1920坐标与原生源裁切/偏移已记录，prop-source-rects-v1.json给出泊桩/纸舟的半开整数原生矩形。原生透明与导出RGB逐字节保持已核对，JS语法与24动态图像链接检查通过。

仍需整套美术目验：原背景外栏与新石面薄边的层级、上角泊桩/玉纸舟落位、桃枝/芦苇比例和透明边缘观感。旧表面253左右的部分alpha不被伪称全255；原数据不被程序涂抹。未给予棋盘视觉通过。客户端由用户另一台电脑pull接入，不把等待Unity联调作为本美术候选完成条件。

逐图实际参考绝对路径/用途/SHA见reference-list-v1.md/json。native-assembly-v1.json、package-v1.json、layout-v1.json和qa/continuation-20261204/board02/technical-v1.json供root登记与提交；本代理未改全局清单或Git。
