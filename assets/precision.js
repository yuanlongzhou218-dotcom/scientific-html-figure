// 精绘组只接收白名单结构，不插入外部 SVG 字符串。渐变 ID 在每个图层独立。
const precisionCache=new Map()
function precisionShape(n,idx){
 const key=[idx,n.fill,n.stroke,n.width,!!n.tint,!!n.outline].join('|')
 const cached=precisionCache.get(n.parts)
 if(cached?.key===key)return cached.html
 const prefix='detail'+idx+'-'
 const tags=new Set('g path rect ellipse circle polygon polyline line defs linearGradient radialGradient stop'.split(' '))
 const attrs=new Set('id d points x y width height rx ry r cx cy x1 y1 x2 y2 fx fy transform fill stroke stroke-width opacity stroke-linecap stroke-linejoin fill-rule fill-opacity stroke-opacity stroke-dasharray offset stop-color stop-opacity gradientUnits gradientTransform'.split(' '))
 function tint(v){
   if(!n.tint||v.toLowerCase()==='#ffffff')return v
   const rgb=x=>[1,3,5].map(i=>parseInt(x.slice(i,i+2),16))
   const [r,g,b]=rgb(v),lum=(.3*r+.59*g+.11*b)/255
   const q=lum-(n.lightness??.68)
   return '#'+rgb(hex(n.fill,'#557799')).map(x=>Math.round(cap(q>0?x+(255-x)*q*2.15:x*(1+q*1.28),0,255)).toString(16).padStart(2,'0')).join('')
 }
 function draw([tag,props,kids]){
   if(!tags.has(tag))throw Error('不支持的图元')
   const attr={...props}
   if(n.outline&&attr.stroke&&attr.stroke!=='none'){
     attr.stroke=hex(n.stroke,'#315177');attr['stroke-width']=String(+n.width)
   }
   let s='<'+tag
   for(let [k,v] of Object.entries(attr)){
     if(!attrs.has(k)||typeof v!=='string')throw Error('非法图元属性')
     if(k==='id')v=prefix+v
     else if(['fill','stroke','stop-color'].includes(k)){
       if(/^url\(#[\w.-]+\)$/.test(v))v='url(#'+prefix+v.slice(5)
       else if(/^#[a-f\d]{6}$/i.test(v)){if(k!=='stroke'||!n.outline)v=tint(v)}
       else if(v!=='none')throw Error('只允许本地颜色')
     }else if(!/^[a-zA-Z0-9 .,()%+\-]+$/.test(v))throw Error('非法参数')
     s+=' '+k+'="'+escapeXML(v)+'"'
   }
   return s+'>'+kids.map(draw).join('')+'</'+tag+'>'
 }
 const html='<g stroke-linecap="round" stroke-linejoin="round">'+n.parts.map(draw).join('')+'</g>'
 if(precisionCache.size>350)precisionCache.clear()
 precisionCache.set(n.parts,{key,html})
 return html
}
function checkCodeSnapshot(arr){
 if(/data\s*:\s*image/i.test(JSON.stringify(arr)))throw Error('纯代码页不接受位图')
 for(const [i,n] of arr.entries()){
  if(n.asset||n.glyph||n.trace||n.reference||n.source||['bitmap','crop'].includes(n.shape))throw Error()
  if(n.shape==='detail')precisionShape(n,i)
 }
}
