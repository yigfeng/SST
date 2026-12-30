// Three related views of the latent space. The particle positions are schematic.
(()=>{
const $=s=>document.querySelector(s),tau=2*Math.PI,{cos,sin,abs,sqrt,min,max,pow,exp,PI}=Math
let seed=78413
const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296),normal=()=>sqrt(-2*Math.log(1-random()))*cos(tau*random()),clip=n=>min(1,max(0,n))
const palette=['#557dff','#729aff','#94acff','#ac9cfe','#e69cb3','#ffb46e','#ffdb9e','#ffb779','#65e5dc','#35e4d1','#21d5bd','#27e7c4','#27e5c4']
let motion=!matchMedia('(prefers-reduced-motion: reduce)').matches
let els=['beam','cloud','transform'].map((id,i)=>{
 const canvas=$('#'+id),ctx=canvas.getContext('2d'),view={canvas,ctx,i,show:false,w:0,h:0,bg:null}
 new ResizeObserver(()=>{resize(view)}).observe(canvas)
 new IntersectionObserver(([e])=>{view.show=e.isIntersecting;view.dirty=true}).observe(canvas)
 return view
})
function resize(v){
 let {canvas:c,ctx:g}=v,d=min(window.devicePixelRatio||1,2),w=c.clientWidth,h=c.clientHeight
 if(w<1||h<1)return
 c.width=Math.round(w*d);c.height=Math.round(h*d);g.setTransform(d,0,0,d,0,0);Object.assign(v,{d,w,h,dirty:true})
 if(v.i===0){v.bg=document.createElement('canvas');v.bg.width=c.width;v.bg.height=c.height;let z=v.bg.getContext('2d');z.scale(d,d);drawFabric(z,w,h)}
}
function segment(g,p,c,w,a){g.globalAlpha=clip(a);g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(...p[0]);for(let i=1;i<p.length;i++)g.lineTo(...p[i]);g.stroke()}
function glow(g,x,y,r,c,a,h=1){
 g.save();g.translate(x,y);g.scale(1,h);let f=g.createRadialGradient(0,0,0,0,0,r);f.addColorStop(0,c);f.addColorStop(.42,c+'65');f.addColorStop(1,c+'00');g.globalAlpha=clip(a);g.fillStyle=f;g.fillRect(-r,-r,2*r,2*r);g.restore()
}
function pt(g,x,y,r,c,a){g.globalAlpha=clip(a);g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,tau);g.fill()}
const P=Array.from({length:2900},()=>({u:random(),v:random(),a:tau*random(),r:random(),p:random(),k:random(),n:normal(),b:normal(),l:random()}))
function profile(w,h){
 let mid=h*.454,span=w*.359,ry=min(h*.345,w*.132),rx=min(ry*.45,w*.045),sc=min(1,w/980)
 const point=(u,a,r=1,t=0)=>{
   let k=abs(u),q=sin(PI/2*pow(k,1.14))**1.56,q2=(.046+.954*q)*r
   let A=a+.88*sin(u*2.9)+t,c=cos(A)*q2,s=sin(A)*q2
   return [w*.5+span*u+rx*(s+.37*c),mid+ry*c+ry*.034*sin(4.8*u)*u*u]
 }
 let gr=g=>{let gr=g.createLinearGradient(w*.08,0,w*.92,0);palette.forEach((c,j)=>gr.addColorStop(j/12,c));return gr}
 return {mid,span,ry,rx,sc,point,gr}
}
function drawFabric(g,w,h){
 let {mid,span,ry,rx,sc,point,gr}=profile(w,h),color=gr(g)
 g.globalCompositeOperation='lighter'
 for(let k of [-1,1]){
  glow(g,w*.5+k*span*.83,mid,span*.87,k<0?'#204AB4':'#007F86',.28,.63)
  glow(g,w*.5+k*span,mid,ry*1.33,k<0?'#6380FF':'#00C6B2',.104)
 }
 glow(g,w*.5,mid,span*.54,'#e2662f',.135,.62)
 glow(g,w*.5,mid,span*.44,'#ffc562',.23,.135)
 for(let s of P.slice(0,1120)){
  let x=w*s.p,k=abs(2*s.p-1)
  pt(g,x,mid+h*s.n*.36*k,(.22+s.l*.73)*(.6+.4*sc),palette[Math.floor(s.p*13)],s.k*.39*clip(k*3))
 }
 // Nested elliptical sections thread through a single narrow waist.
 for(let i=-8;i<=8;i++){
  let u=Math.sign(i)*pow(abs(i/8),.81),p=[]
  for(let j=0;j<=112;j++)p.push(point(u,tau*j/112))
  segment(g,p,color,(i%8==0?1.5:.8)*(.45+.55*sc),abs(i)===8?.87:i?.29:.52)
 }
 for(let i=0;i<205;i++){
  let s=P[i],p=[],r=i<36?1:pow(s.r,.37)
  for(let j=0;j<=114;j++){
   let u=j/57-1,a=s.a+u*(s.n*.84)+s.b*.3*sin(4*u)
   p.push(point(u,a,r*(1+.027*sin(u*6+s.a))))
  }
  segment(g,p,color,(.37+s.l*.68)*(.5+.5*sc),(.09+s.k*.41)*(r*.77+.23))
 }
 for(let k of [-1,1])for(let i=0;i<1760;i++){
   let s=P[(i+(k==1?570:0))%P.length],u=k*(1-pow(s.v,2.35)*.985)
   let [x,y]=point(u,s.a,sqrt(s.r)*(1+.21*s.n))
   pt(g,x+rx*s.b*.33,y+ry*.077*s.n,(.27+s.k*1.10)*(.45+.55*sc),palette[Math.round((u+1)*6)],.22+s.p*.57)
 }
 for(let s of P.slice(0,700)){
   let u=s.u*2-1,[x,y]=point(u,s.a,s.v)
   pt(g,x,y,.3+s.l*.65,palette[Math.round((u+1)*6)],.35+s.p*.63)
 }
}
function beam(v,t){
 const {ctx:g,w,h}=v,{point,sc,mid,span,gr}=profile(w,h),color=gr(g)
 g.drawImage(v.bg,0,0,w,h)
 g.globalCompositeOperation='lighter'
 for(let i=0;i<23;i++){
  let s=P[i],p=[]
  for(let j=0;j<=94;j++){
   let u=j/47-1;p.push(point(u,s.a+u*s.n*1.37,.47+.56*s.k,t*.19))
  }
  segment(g,p,color,.49+.52*s.v,.19+s.p*.31)
 }
 for(let s of P.slice(0,w>650?670:360)){
  let u=((s.u+t*(.021+.093*s.l))%1)*2-1,a=clip((1-abs(u))*16),r=.19+.86*sqrt(s.v),pos=k=>point(k,s.a+k*s.n*.7,r,t*.16)
  let [x,y]=pos(u),c=palette[Math.round((u+1)*6)]
  if(s.r<.11)segment(g,[pos(u-.038),pos(u-.018),[x,y]],c,.45+s.k*.7,a*.44)
  if(s.r>.92)glow(g,x,y,5+s.p*4,c,a*.57)
  pt(g,x,y,(.43+1.06*s.k)*(.52+sc*.48),s.k>.74?'#faffff':c,a*(.42+.55*s.r))
 }
 glow(g,w/2+cos(.85*t)*span*.081,mid,.115*span,'#ffb56a',.30,.34)
}
let rot=0,tilt=-.34,drag=null,model=study.spectra[2].eigen.slice(),target=model.slice()
function cloud(v,t){
 let {w,h,ctx:g}=v,r=min(w*.201,h*.354),[a,b,,c]=model.map(n=>sqrt(n)*r)
 let A=tilt,B=rot+t*.18
 function pose(x,y,z){
  let Y=y*b*cos(B)-z*c*sin(B),X=x*a*.96+(y*b*sin(B)+z*c*cos(B))*.28
  return [w/2+X*cos(A)-Y*sin(A),h/2+X*sin(A)+Y*cos(A)]
 }
 glow(g,w/2,h/2,w*.4,'#4e87ff',.12,.75);g.globalCompositeOperation='lighter'
 for(let i=0;i<16;i++){
   let p=[],q=[],a=i*PI/16
   for(let j=0;j<=64;j++){
    let b=tau*j/64
    p.push(pose(cos(b),sin(b)*cos(a),sin(b)*sin(a)))
    q.push(pose(cos(a),sin(a)*cos(b),sin(a)*sin(b)))
   }
   segment(g,p,'#80b0ff',.9,.35);segment(g,q,'#7cb8ff',.8,.26)
 }
 for(let s of P.slice(0,1450)){
  let x=s.n,y=s.b,z=s.r*3.56-1.78,k=min(.43,1.12/Math.hypot(x,y,z))
  let p=pose(x*k,y*k,z*k)
  pt(g,...p,.56+s.p*1.32,s.p>.76?'#8bddff':'#789aff',.29+s.l*.57)
 }
}
function transform(v,t){
 let {w,h,ctx:g}=v
 let gr=g.createLinearGradient(w*.18,0,w*.82,0);['#ff9c6c','#dc82a3','#8d9edd','#4ae4d3'].forEach((c,i)=>gr.addColorStop(i/3,c))
 let pos=(u,s,r)=>{
   let p=u*u*(3-2*u),a=s.a+3.5*p+.36*t,R=h*(.034+p*.328)*r
   return [w*(.195+.61*u)+R*sin(a)*.36,h/2+R*cos(a)-R*sin(a)*.19]
 }
 g.globalCompositeOperation='lighter'
 for(let s of P.slice(0,76)){
  let p=[]
  for(let j=0;j<=77;j++)p.push(pos(j/77,s,sqrt(s.u)))
  segment(g,p,gr,.88,.12+.3*s.k)
 }
 for(let s of P.slice(0,600)){
  let u=(s.p+t*.182)%1
  pt(g,...pos(u,s,sqrt(s.u)),.45+.86*s.l,gr,s.v)
 }
 for(let n of [0,1]){
  let col=n?'#43e4ca':'#ff9b6b',r=min(h*.38,w*.135)
  let project=(x,y,z)=>[w*(n?.805:.195)+r*(x+.15*z),h*.5+r*(y*(n?.83:.075)-.28*x)]
  glow(g,w*(n?.805:.195),h*.5,r*1.21,col,.12)
  for(let s of P.slice(0,1120)){
   let x=s.n,y=s.b,z=s.r*3.46-1.73,k=min(.44,1.15/Math.hypot(x,y,z)),u=t*.33
   pt(g,...project(k*x,k*(y*cos(u)-z*sin(u)),k*(z*cos(u)+y*sin(u))),(.31+.88*s.v)*(.56+.5*min(1,w/600)),col,.29+.55*s.p)
  }
  for(let i=0;i<12;i++){
   let p=[],a=i*PI/12+t*.23
   for(let j=0;j<=64;j++){let b=j*PI/32;p.push(project(cos(b),sin(b)*cos(a),sin(b)*sin(a)))}
   segment(g,p,col,1,.31)
  }
 }
}
const cloudC=$('#cloud')
cloudC.onpointerdown=e=>{cloudC.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,tilt,rot]}
cloudC.onpointermove=e=>{if(drag){rot=drag[3]+(e.clientX-drag[0])*.017;tilt=drag[2]+(e.clientY-drag[1])*.013;els[1].dirty=true}}
cloudC.onlostpointercapture=()=>drag=null
$('.reset').onclick=()=>{tilt=-.34;rot=-clock*.18;els[1].dirty=true}
window.changeSpectrum=i=>{target=study.spectra[i].eigen;els[1].dirty=true}
const button=$('.motion')
function update(){let cn=document.documentElement.lang==='zh',msg=motion?(cn?'暂停动画':'Pause motion'):(cn?'播放动画':'Play motion')
 button.querySelector('use').setAttribute('href',motion?'#pause':'#play');button.setAttribute('aria-label',msg);button.title=msg}
window.updateMotion=update
button.onclick=()=>{motion=!motion;update()};update()
let last=0,clock=0
function frame(now){
 if(now-last>=32&&!document.hidden){
  if(motion)clock+=Math.min(.08,(now-last)*.001)
  last=now
  for(let v of els){
    if(!v.show||!v.w||(!motion&&!v.dirty))continue
    if(v.i===1)model=model.map((x,i)=>motion?x+.18*(target[i]-x):target[i])
    const {ctx:g}=v;g.save();g.clearRect(0,0,v.w,v.h);[beam,cloud,transform][v.i](v,clock);g.restore();v.dirty=false
  }
 }
 requestAnimationFrame(frame)
}
requestAnimationFrame(frame)
})()
