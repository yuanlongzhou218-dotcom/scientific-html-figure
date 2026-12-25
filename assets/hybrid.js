// 两个等尺寸的透明画布，分别代表候选和参考。只比较前景，避免空白稀释误差。
const Hybrid=(()=>{
 function surface(w,h){let el=document.createElement('canvas');el.width=w;el.height=h;return el}
 function pixels(el){return el.getContext('2d',{willReadFrequently:true}).getImageData(0,0,el.width,el.height)}
 function compare(a,b){
  if(a.width!==b.width||a.height!==b.height)throw Error('轮廓尺寸不一致')
  const A=pixels(a).data,B=pixels(b).data,W=a.width,H=a.height
  let both=0,any=0,diff=0,boxes=[[W,H,-1,-1],[W,H,-1,-1]]
  for(let k=0;k<A.length;k+=4){
   const p=A[k+3]>=128,q=B[k+3]>=128
   if(!p&&!q)continue
   any++;if(p&&q)both++
   const x=(k/4)%W,y=Math.floor(k/4/W)
   for(let j=0;j<2;j++)if(j?q:p){let r=boxes[j];r[0]=Math.min(r[0],x);r[1]=Math.min(r[1],y);r[2]=Math.max(r[2],x);r[3]=Math.max(r[3],y)}
   for(let j=0;j<3;j++)diff+=Math.abs(A[k+j]*A[k+3]-B[k+j]*B[k+3])/255
  }
  if(boxes[1][2]<0)throw Error('空参考蒙版，请核对背景或裁片范围')
  return {iou:both/any,offset:Math.max(...boxes[0].map((v,j)=>Math.abs(v-boxes[1][j]))),mae:diff/(3*any)}
 }
 function pick(candidate,reference,mode='hybrid',limit=.98){
  let score=compare(candidate,reference)
  let fallback=mode==='faithful'||(mode==='hybrid'&&(score.iou<limit||score.offset>2||score.mae>10))
  return {canvas:fallback?reference:candidate,fallback,...score}
 }
 function cut(im,rect,bg,tolerance=9,mask){
  const [x,y,w,h]=rect,z=surface(w,h),u=z.getContext('2d',{willReadFrequently:true})
  if(mask){u.clip(new Path2D(mask),'evenodd')}
  u.drawImage(im,-x,-y)
  if(bg){
   const rgb=[1,3,5].map(i=>parseInt(bg.slice(i,i+2),16)),p=pixels(z)
   for(let k=0;k<p.data.length;k+=4){
    let dist=Math.max(...rgb.map((v,j)=>Math.abs(p.data[k+j]-v)))
    p.data[k+3]*=Math.min(1,Math.max(0,(dist-tolerance)/7))
   }
   u.putImageData(p,0,0)
  }
  return z
 }
 return {surface,pixels,compare,pick,cut}
})()

// 箭尖保持在目标位置。杆只进入三角形底部，避免方头穿出。
function drawScientificArrow(ctx,points,length,half,corner=0){
 const p=points.map(a=>a.slice()),[x,y]=p.pop()
 while(p.length&&Math.hypot(x-p.at(-1)[0],y-p.at(-1)[1])<.001)p.pop()
 if(!p.length)return
 let i=p.length-1
 const [a,b]=p[i],span=Math.hypot(x-a,y-b),ux=(x-a)/span,uy=(y-b)/span
 const L=Math.min(span,length),H=Math.max(ctx.lineWidth*.8,half*L/length)
 const overlap=Math.min(L*.18,.75)
 const bx=x-L*ux,by=y-L*uy
 p.push([bx+ux*overlap,by+uy*overlap])
 ctx.save();ctx.lineCap='butt';ctx.beginPath();ctx.moveTo(...p[0])
 for(let j=1;j<p.length-1;j++){
  let q=p[j],r=p[j+1],s=p[j-1]
  const radius=Math.min(corner,Math.hypot(q[0]-r[0],q[1]-r[1])*.8,Math.hypot(q[0]-s[0],q[1]-s[1])*.8)
  if(radius)ctx.arcTo(...q,...r,radius);else ctx.lineTo(...q)
 }
 ctx.lineTo(...p.at(-1));ctx.stroke()
 ctx.fillStyle=ctx.strokeStyle;ctx.beginPath();ctx.moveTo(x,y)
 ctx.lineTo(bx-uy*H,by+ux*H);ctx.lineTo(bx+uy*H,by-ux*H)
 ctx.closePath();ctx.fill();ctx.restore()
}
// 沿贝塞尔曲线从终点向前找箭头底边中心，保留前段原曲率。
function drawScientificCurve(ctx,pts,length,half){
 const [x,y]=pts.at(-1)
 function split(t){
  let row=pts,left=[row[0]]
  while(row.length>1){
   row=row.slice(1).map(([u,v],i)=>[u*t+row[i][0]*(1-t),v*t+row[i][1]*(1-t)])
   left.push(row[0])
  }
  return left
 }
 let lo=0,hi=1
 for(let i=0;i<18;i++){
  let mid=(lo+hi)/2,[a,b]=split(mid).at(-1)
  if(Math.hypot(a-x,b-y)>length)lo=mid;else hi=mid
 }
 const q=split(lo),[a,b]=q.at(-1),span=Math.hypot(x-a,y-b)
 if(span<.001)return
 ctx.save();ctx.lineCap='butt';ctx.beginPath();ctx.moveTo(...q[0])
 if(q.length===4)ctx.bezierCurveTo(...q.slice(1).flat())
 else ctx.quadraticCurveTo(...q.slice(1).flat())
 ctx.lineTo(a+.05*(x-a),b+.05*(y-b));ctx.stroke()
 ctx.fillStyle=ctx.strokeStyle;ctx.beginPath();ctx.moveTo(x,y)
 const dx=(x-a)*half/span,dy=(y-b)*half/span
 ctx.lineTo(a-dy,b+dx);ctx.lineTo(a+dy,b-dx);ctx.closePath();ctx.fill();ctx.restore()
}
