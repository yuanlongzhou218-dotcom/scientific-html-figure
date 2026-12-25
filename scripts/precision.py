"""精绘模式。仅需 Python 标准库。将自绘的 SVG 几何图元转换为受限图层。"""
import math
import re


TAGS = set("g path rect ellipse circle polygon polyline line defs linearGradient radialGradient stop".split())
ATTR = set(("id d points x y width height rx ry r cx cy x1 y1 x2 y2 fx fy transform "
            "fill stroke stroke-width opacity stroke-linecap stroke-linejoin fill-rule "
            "fill-opacity stroke-opacity stroke-dasharray offset stop-color stop-opacity gradientUnits gradientTransform").split())

def primitive(element):
    tag = element.tag.rsplit('}',1)[-1]
    if tag not in TAGS or (element.text or '').strip():
        raise ValueError('精绘图形仅接受几何图元与渐变，文本需单独建层 '+tag)
    attrs = dict(element.attrib)
    if tag not in ('radialGradient','linearGradient'):
        attrs.pop('id',None)
    return [tag,attrs,[primitive(e) for e in element]]

def parts(elements, definitions=()):
    """elements 使用节点局部坐标。仅复制实际引用的渐变。"""
    elements=list(elements)
    refs={v[5:-1] for el in elements for e in el.iter() for v in e.attrib.values() if v.startswith('url(#')}
    defs=[primitive(e) for e in definitions if e.get('id') in refs]
    result=([['defs',{},defs]] if defs else [])+[primitive(el) for el in elements]
    validate(result)
    return result

def validate(tree):
    ids=set()
    refs=set()
    def visit(el):
        if not isinstance(el,list) or len(el)!=3: raise ValueError('图元格式错误')
        tag,attrs,children=el
        if tag not in TAGS or not isinstance(attrs,dict) or not isinstance(children,list):
            raise ValueError('未知矢量图元')
        for k,v in attrs.items():
            if k not in ATTR or not isinstance(v,str): raise ValueError('图元属性无效 '+k)
            if k=='id':
                if not re.fullmatch(r'[a-zA-Z_][\w.-]*',v) or v in ids: raise ValueError('渐变 ID 重复或非法')
                ids.add(v)
            elif k in ('fill','stroke','stop-color'):
                if re.fullmatch(r'url\(#[a-zA-Z_][\w.-]*\)',v): refs.add(v[5:-1])
                elif not re.fullmatch(r'none|#[0-9a-fA-F]{6}',v): raise ValueError('仅允许本组渐变或六位颜色 '+v)
            elif not re.fullmatch(r'[a-zA-Z0-9 .,()%+\-]+',v): raise ValueError('几何参数不合法')
        for child in children:visit(child)
    if not isinstance(tree,list) or not tree:raise ValueError('精绘图层不能为空')
    for el in tree:visit(el)
    if refs-ids:raise ValueError('缺少渐变定义 '+str(refs-ids))

def check_code(d):
    """拒绝原图、裁片、字迹、旧快照和伪装成矢量的图片。"""
    def walk(v):
        if isinstance(v,dict):
            for k,val in v.items():
                if k in ('source','asset','reference','glyph','trace','crop','current','initial','canva','src','href') or (k=='shape' and val in ('crop','bitmap')):
                    raise ValueError('纯代码模式禁止 '+k+'，请重绘或切换保真模式')
                walk(val)
        elif isinstance(v,list):
            for x in v: walk(x)
        elif isinstance(v,str) and re.search(r'data\s*:\s*image|<\s*(image|foreignObject)\b',v,re.I):
            raise ValueError('发现嵌入图片')
    walk(d)

def ask_mode():
    """CLI 模式选择。关闭、取消、无图形环境均不默认进入任何分支。"""
    try:
        import tkinter as tk
        from tkinter import ttk
        root=tk.Tk()
        root.withdraw()
        root.title('科研图编辑室 · 请选择绘图模式')
        root.resizable(False,False)
        result=[]
        def select(mode):
            result.append(mode)
            root.destroy()
        body=ttk.Frame(root,padding=20)
        body.pack()
        for mode,title,desc in [
            ('code','无水印纯代码模式','高精度矢量重绘，不嵌入原图、不主动添加水印。外观可能不同，未检测不代表已验证。'),
            ('faithful','有水印保真模式','优先保留原图细节，可能继承原图的 AI 隐形水印，具体取决于图源。')]:
            ttk.Button(body,text=title,command=lambda m=mode:select(m)).pack(fill='x')
            ttk.Label(body,text=desc,wraplength=410).pack(anchor='w',pady=(5,18))
        ttk.Button(body,text='取消',command=root.destroy).pack(anchor='e')
        root.bind('<Escape>',lambda event:root.destroy())
        root.update_idletasks()
        x=max(0,(root.winfo_screenwidth()-root.winfo_reqwidth())//2)
        y=max(0,(root.winfo_screenheight()-root.winfo_reqheight())//2)
        root.geometry(f'+{x}+{y}')
        root.deiconify()
        root.lift()
        root.mainloop()
    except Exception as exc:
        raise SystemExit('无法弹窗，请先在对话中询问模式，确认后用 --mode code 或 --mode faithful。') from exc
    if not result:raise SystemExit('已取消，未生成文件')
    return result[0]

def fiber(pts,width,seed,depth=1,band=False):
 """由 3k+1 个控制点构建可缩放的纤维，返回局部图元列表。"""
 import random
 if len(pts)<4 or (len(pts)-1)%3 or width<=0: raise ValueError('连续三次曲线应有 3k+1 个点，宽度为正')
 W='ffffff'
 group=['g',{'opacity':str(depth)},[]]
 def p(d,fill,stroke,w,op):
  group[2].append(['path',{'d':d,'fill':'#'+fill,'stroke':'none','opacity':str(op)},[]])
 def l(d,color,w,op):
  group[2].append(['path',{'d':d,'stroke':'#'+color,'fill':'none','stroke-width':str(w),'opacity':str(op)},[]])
 rng=random.Random(seed)
 count=(len(pts)-1)//3
 def pos(q,h):
  q=max(0,min(1,q)); k=min(count-1,int(q*count)); u=q*count-k; v=1-u
  P=pts[k*3:k*3+4]
  def comp(i):
   a,b,c,d=[z[i] for z in P]
   return a*v**3+3*b*v*v*u+3*c*v*u*u+d*u**3, (b-a)*v*v+2*(c-b)*v*u+(d-c)*u*u
  x,dx=comp(0);y,dy=comp(1)
  R=width*.5*(.38+.62*math.sin(math.pi*q)**.48)*(1+.075*math.sin(16*q+seed)+.06*math.cos(25*q+seed))
  if band:
   R=width*.5*(.84+.16*math.sin(math.pi*q)**.5)*(1+.055*math.sin(16*q+seed)+.038*math.cos(25*q+seed))
   z0=min(q,1-q)*43
   if z0<1:R*=.09+.91*math.sqrt(1-(1-z0)**2)
  z=h*R/math.hypot(dx,dy)
  return f'{x-dy*z:.2f} {y+dx*z:.2f}'
 def curve(lo,hi,h,n=17):
  def point(q):return pos(q,h(q) if callable(h) else h)
  r=[point(lo)]
  if band:
   vals=[lo,hi]+[v for v in [.001,.003,.007,.013,.022,.978,.987,.993,.997,.999] if min(lo,hi)<v<max(lo,hi)]
   vals.extend(lo+(hi-lo)*i/60 for i in range(1,60))
   return ' L'.join(point(v) for v in sorted(vals,reverse=hi<lo))
  for i in range(n):
   u=lo+(hi-lo)*i/n;v=lo+(hi-lo)*(i+1)/n
   r.append('Q'+point((u+v)/2)+' '+point(v))
  return ' '.join(r)
 def strip(upper,lower,fill,opacity,lo=0,hi=1):
  p('M'+curve(lo,hi,upper)+'L'+curve(hi,lo,lower)+'Z',fill,'none',0,opacity)
 dark,base,mid,light=('ad304d','de5368','fb98a2','ffd9d8') if band else ('c64a4a','f77369','ffa394','ffe1cf')
 strip(-.65,1.24,dark,.23,.015,.985)
 strip(-1,1,base,1)
 strip(-.91,.77,mid,.97)
 strip(-.80,.44,light,.48)
 strip(-.72,-.14,light,.51)
 strip(-.55,-.36,W,.28,.04,.94)
 strip(.69,.84,dark,.18)
 for h in [-.12,.23,.51]:
  phi=rng.uniform(0,6.28)
  l('M'+curve(.025,.97,lambda q:h+.105*math.sin(18*q+phi)),light if h!=.23 else dark,.48,.52 if h!=.23 else .24)
 if band:
  q=.052
  while q<.96:
   tilt=rng.uniform(.026,.050)
   for offset,col,op in [(0,dark,.26),(.007,W,.26)]:
    u=q+offset
    l('M'+pos(u+tilt,-.87)+'Q'+pos(u,-.22)+' '+pos(u-.004,.81),col,rng.uniform(1,1.65),op)
   q+=rng.uniform(.046,.088)
 return [group]
