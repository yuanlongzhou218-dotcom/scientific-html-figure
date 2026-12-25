# 高精度纯矢量精绘

先锁定画布比例和所有文本、信号关系、端点及图层顺序。对高复杂度区域制作局部样张，检查后再展开全图。避免改变科学含义。不要用机械描边或通用图标替代有特定结构的受体。

## 构建图层

- 只需标准库。把技能 scripts 目录加入 sys.path，导入 precision。按 SKILL.md 生成 mode 为 code 的 JSON。流程框、文字、抑制和箭头优先用普通节点与 edges。用 z 数值指定前后顺序，小的先画。背景可 locked、passThrough。父节点移动可用 parent 带动标签，缩放和隐藏按单个对象执行。
- 器官、细胞、膜、DNA 和独立纤维束各自用 shape 为 detail 的节点，w/h 为本体包围盒，x/y 为中心，parts 为相对中心的图元树。每个图元为 [标签,字符串属性字典,子图元数组]。一组可以独立拖动、缩放、调整透明度、整体调色，内部路径在源代码修改。需要独立改色的子结构单独建层。不要把整幅图压成一组。
- 用三次贝塞尔曲线画轮廓和分叉，内侧暗部沿轮廓缩进，主体用 3 至 5 站渐变，在受光面补半透明细高光。描边随部位调整。DNA 双链交替前后，膜重复单元适当顺应曲率。ECM 用疏密不等、交叉弧度不同的多束曲线，LTBP 覆盖于结合位置。胶原纤维用错开的起止点、渐变截面、斜向浅纹和不同深度，避免整齐的直条。
- 示例仅示范局部坐标，放入 nodes 后与其他组件组合。固定种子以便复现。

```python
from precision import fiber, parts
from xml.etree import ElementTree as ET
bundle = fiber([(-70,8),(-30,-16),(28,12),(70,-7)],10,5,.87)
bundle += fiber([(-68,-8),(-26,4),(25,-15),(66,8)],9,12)
ecm = dict(id="ecm",shape="detail",x=100,y=70,w=150,h=36,parts=bundle,fill="#ff9887",name="ECM")
# 胶原用 band=True。控制点数为 3k+1，避免相邻控制点重合和截面翻折。
defs = ET.fromstring('<defs><linearGradient id="shade" x2="0" y2="1"><stop offset="0" stop-color="#fff3ef"/><stop offset="1" stop-color="#dc6684"/></linearGradient></defs>')
geom = ET.fromstring('<g><path d="M-40 7 Q0 -26 40 -7 Q0 26 -40 7Z" fill="url(#shade)" stroke="#af3953"/><path d="M-22 0 Q0 -9 20 -6" stroke="#ffffff" fill="none" opacity=".6"/></g>')
cell = dict(id="cell",shape="detail",x=240,y=70,w=81,h=28,parts=parts([geom],defs),fill="#e78e99",name="细胞")
```

- parts() 仅封装自绘路径和当前组引用的渐变。颜色用六位十六进制、none、url(#本组渐变名)。不接受外链、脚本、位图或文本图元。已在绝对坐标绘制的组可套 translate(-x -y) 的 g。图元列表见 scripts/precision.py。保留原始绘制程序和 JSON。
- 文本用节点 text，独立标签用 shape 为 text 的节点。需逐行校准时给出 initialText、font、size、ink、weight 及 metrics，每行 [相对中心横坐标,相对中心基线纵坐标,文字宽度,字号,描边宽度]。修改文字后参考 dy、dx、w 自动排版，预留宽度。勿将文字画成路径。箭头用可编辑边，应用 from/to、points，转弯用 corner，必要时用 curve 或 followBend。
- 严禁 --image、asset、glyph、trace、reference、crop、bitmap 和原图底层。禁止把截图或整图放进 HTML 对照，另开窗口对比。只允许同尺寸、无图片的本编辑器 SVG 快照重载。

## 验收

分别检查整图与至少三处 300% 局部，核对节点/文字位置、遮挡、箭头和精细结构。以实际导出的 SVG 检查 image、foreignObject、data:image 均为零并检查文字仍为 text。测试图形换色、文本双击、移动与上下游跟随、撤销、保存 HTML 再打开、SVG 快照回载、PNG 导出。交付时说明哪些是组合编辑，未做过检测不能声称官方验证。
