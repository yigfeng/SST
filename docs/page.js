(()=>{
const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s))
const txt=(el,s)=>$(el).textContent=s
let zh=false,metric='loss',intensity='full',series='shares',mode='film'
const t=(en,cn)=>zh?cn:en
const movie=$('#movie'),ids=['overview','film','geometry','method','results','citation']
const named=all('[data-zh]').map(e=>[e,e.textContent])
const color=['#8eaaff','#ffad7e','#51e5cf']
let labels=()=>[t('Stop-gradient','停止梯度'),intensity==='full'?t('Full feedback','全量反馈'):t('Mild feedback','弱反馈'),t('Recolored','重着色')]
const chapters=[['The paradox','损失与质量'],['Encoder feedback','编码器反馈'],['Two metrics','两个指标'],['The spectrum','谱塌缩'],['Recoloring','重着色'],['The intervention','干预结果'],['Across datasets','跨数据集'],['The takeaway','结论']]
const teasers=[['The paradox','损失与质量'],['Spectral collapse','谱塌缩'],['Information or geometry?','信息还是几何？'],['Recoloring','重着色'],['The FID gap','FID 差距'],['Across datasets','跨数据集'],['The takeaway','结论']]
let jumps=[0,16,32,48,64,80,96,112]
function setPressed(id,m){all('#'+id+' button').forEach(e=>e.setAttribute('aria-pressed',e.dataset.mode===m))}
function handle(id,fn){$('#'+id).onclick=e=>{const el=e.target.closest('[data-mode]');if(el){setPressed(id,el.dataset.mode);fn(el.dataset.mode)}}}
const clock=x=>Math.floor(x/60)+':'+String(x%60).padStart(2,'0')
function chapterList(){
 jumps=mode==='film'?[0,16,32,48,64,80,96,112]:[0,7,12,16,21,25,29.5]
 $('#chapters').innerHTML=(mode==='film'?chapters:teasers).map((a,i)=>'<button class="jump"><span>'+clock(Math.floor(jumps[i]))+'</span>'+t(...a)+'</button>').join('')
 all('.jump').forEach((e,i)=>e.onclick=()=>{movie.currentTime=jumps[i]+.05;play()})
 txt('#edition',mode==='film'?t('English narration · English and Chinese subtitles','英文旁白 · 中英文字幕'):t('Visual summary · Music only','研究速览 · 纯音乐'))
 selection()
}
function selection(){let active=jumps.filter(x=>x<=movie.currentTime).length-1
 all('.jump').forEach((e,i)=>{if(i===active&&e.getAttribute('aria-current')!=='true'&&$('#chapters').scrollWidth>$('#chapters').clientWidth){$('#chapters').scrollLeft=e.offsetLeft-12}
 e.setAttribute('aria-current',active===i)})}
movie.ontimeupdate=selection
const cover=$('#bigplay')
function poster(on){
 cover.hidden=!on
 movie.controls=!on
}
poster(true)
cover.onclick=()=>play()
movie.addEventListener('play',()=>poster(false))
movie.addEventListener('ended',()=>{movie.currentTime=0;movie.load();poster(true)})
movie.addEventListener('error',()=>poster(false))
const localSubs={"en": "WEBVTT\n\n00:00:00.800 --> 00:00:03.983\nImagine training a model to generate images.\n\n00:00:04.490 --> 00:00:07.124\nThe loss falls by a factor of seven.\n\n00:00:08.280 --> 00:00:10.458\nSo why do the images get worse?\n\n00:00:11.590 --> 00:00:14.064\nWe call this the spectral shortcut trap.\n\n00:00:16.440 --> 00:00:20.445\nAn encoder turns each image\ninto a set of coordinates.\n\n00:00:20.500 --> 00:00:23.444\nA diffusion model learns to generate them.\n\n00:00:23.880 --> 00:00:27.408\nNormally, its gradients stop at the encoder.\n\n00:00:27.910 --> 00:00:30.739\nWhat happens if we let that feedback through?\n\n00:00:32.420 --> 00:00:35.834\nWe trained on ImageNet for 400,000 steps.\n\n00:00:36.170 --> 00:00:40.411\nWith feedback, the flow loss fell by 86%.\n\n00:00:40.500 --> 00:00:43.447\nBut FID, where lower is better,\n\n00:00:43.860 --> 00:00:46.766\njumped from 38 to 68.\n\n00:00:48.350 --> 00:00:51.828\nAs feedback grows, one direction takes over.\n\n00:00:52.230 --> 00:00:57.279\nIts share of the variance\nrises from 49% to 99%.\n\n00:00:57.650 --> 00:00:59.969\nEven with total variance fixed,\n\n00:01:00.120 --> 00:01:03.293\nthis lowers the optimal\nloss in a Gaussian model.\n\n00:01:04.470 --> 00:01:08.342\nDid the encoder lose information,\nor did the coordinates change?\n\n00:01:08.890 --> 00:01:11.175\nWe freeze the encoder and decoder.\n\n00:01:11.980 --> 00:01:15.526\nWe recolor the coordinates\nand train a new generator.\n\n00:01:15.910 --> 00:01:18.855\nBefore decoding, we reverse\nthe transformation.\n\n00:01:20.390 --> 00:01:23.729\nThis preserves both information\nand reconstruction.\n\n00:01:24.080 --> 00:01:28.868\nYet FID drops from 68 to just over 50.\n\n00:01:29.350 --> 00:01:31.440\nChanging the geometry alone closes\n\n00:01:31.500 --> 00:01:35.365\n58.45% of the gap.\n\n00:01:36.390 --> 00:01:39.325\nWe also compared real and generated images\n\n00:01:39.380 --> 00:01:42.869\nusing DINOv2-L features.\n\n00:01:43.380 --> 00:01:46.795\nAcross two datasets and\ndifferent autoencoders,\n\n00:01:46.850 --> 00:01:51.098\nrecoloring closed roughly half\nto four fifths of that gap.\n\n00:01:52.660 --> 00:01:54.466\nSome of the damage remains.\n\n00:01:55.630 --> 00:01:58.827\nA lower loss can mean the\nencoder made the task easier,\n\n00:01:58.950 --> 00:02:00.902\neven as image quality fell.\n\n00:02:02.670 --> 00:02:05.835\nTo catch the shortcut,\ncheck the geometry, too.\n", "zh": "WEBVTT\n\n00:00:00.800 --> 00:00:03.983\n想象一下，你正在训练一个图像生成模型。\n\n00:00:04.490 --> 00:00:07.124\n训练损失降到了原来的七分之一。\n\n00:00:08.280 --> 00:00:10.458\n可生成的图像为什么反而变差了？\n\n00:00:11.590 --> 00:00:14.064\n我们把这种现象称为“谱捷径陷阱”。\n\n00:00:16.440 --> 00:00:20.445\n编码器将每幅图像映射成一组坐标。\n\n00:00:20.500 --> 00:00:23.444\n扩散模型学习如何生成这些坐标。\n\n00:00:23.880 --> 00:00:27.408\n通常，我们会阻止梯度回传给编码器。\n\n00:00:27.910 --> 00:00:30.739\n如果允许这些梯度回传，会发生什么？\n\n00:00:32.420 --> 00:00:35.834\n我们在 ImageNet 上训练了 40 万步。\n\n00:00:36.170 --> 00:00:40.411\n有了编码器反馈，流匹配损失降低了 86%。\n\n00:00:40.500 --> 00:00:43.447\n但 FID 这项越低越好的指标，\n\n00:00:43.860 --> 00:00:46.766\n却从 38 上升到了 68。\n\n00:00:48.350 --> 00:00:51.828\n随着反馈增强，一个方向逐渐占据主导。\n\n00:00:52.230 --> 00:00:57.279\n它所占的方差比例从约 49% 升至 99%。\n\n00:00:57.650 --> 00:00:59.969\n即使总方差保持不变，\n\n00:01:00.120 --> 00:01:03.293\n高斯模型的最优损失也会因此下降。\n\n00:01:04.470 --> 00:01:08.342\n是编码器丢失了信息，还是坐标变了？\n\n00:01:08.890 --> 00:01:11.175\n我们冻结了编码器和解码器。\n\n00:01:11.980 --> 00:01:15.526\n将潜变量重着色，再训练一个新的生成器。\n\n00:01:15.910 --> 00:01:18.855\n解码之前，我们再做逆变换。\n\n00:01:20.390 --> 00:01:23.729\n这样，互信息和重建结果都保持不变。\n\n00:01:24.080 --> 00:01:28.868\n但 FID 从 68 降到了略高于 50。\n\n00:01:29.350 --> 00:01:31.440\n仅仅改变潜空间的几何结构，\n\n00:01:31.500 --> 00:01:35.365\n就弥合了 58.45% 的差距。\n\n00:01:36.390 --> 00:01:39.325\n我们还比较了真实图像与生成图像，\n\n00:01:39.380 --> 00:01:42.869\n这次使用的是 DINOv2-L 特征。\n\n00:01:43.380 --> 00:01:46.795\n在两个数据集和不同自编码器上，\n\n00:01:46.850 --> 00:01:51.098\n重着色弥合了约一半到五分之四的差距。\n\n00:01:52.660 --> 00:01:54.466\n仍有一部分损伤存在。\n\n00:01:55.630 --> 00:01:58.827\n损失更低，可能只是编码器让任务变简单了，\n\n00:01:58.950 --> 00:02:00.902\n而生成质量却下降了。\n\n00:02:02.670 --> 00:02:05.835\n想识别这条捷径，还得检查潜空间的几何结构。\n"}
function loadCaptions(){
 for(const tr of movie.querySelectorAll('track'))tr.remove()
 if(mode!=='film')return
 for(const code of ['en','zh']){
  const tr=document.createElement('track')
  tr.kind='subtitles'
  tr.default=code===t('en','zh')
  tr.srclang=code;tr.label=code==='zh'?'中文':'English'
  tr.src=location.protocol==='file:'?URL.createObjectURL(new Blob([localSubs[code]],{type:'text/vtt'})):'assets/'+code+'.vtt'
  tr.addEventListener('load',captions,{once:true});movie.appendChild(tr)
 }
 captions()
}
function captions(){
 for(let track of movie.textTracks)track.mode=mode==='film'&&track.language===t('en','zh')?'showing':'disabled'
}
movie.addEventListener('loadedmetadata',captions)
function play(){movie.play().catch(()=>poster(false))}
function video(next){
 if(mode===next)return
 let playing=!movie.paused
 movie.pause();mode=next
 const path='assets/'+(next==='film'?'overview':'teaser')+'.mp4'
 $('#save-film').href=path;movie.poster='assets/'+next+'.png';movie.src=path;movie.setAttribute('aria-label',next==='film'?'The spectral shortcut trap, narrated in English':'The spectral shortcut trap, 36 second teaser')
 movie.load();loadCaptions();poster(!playing);chapterList();if(playing)play()
}
handle('video-mode',video)
$('#watch').onclick=()=>{setPressed('video-mode','film');video('film');location.hash='film';play()}
$('#language').onclick=()=>{zh=!zh;try{localStorage.setItem('lang',t('en','zh'))}catch{};localize()}
const menu=$('#menuToggle')
function toggle(v){menu.setAttribute('aria-expanded',v);$('#links').classList.toggle('active',v)}
menu.onclick=()=>toggle(!$('#links').classList.contains('active'))
document.addEventListener('click',e=>{if(!menu.contains(e.target))toggle(false)})
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if($('#links').classList.contains('active'))menu.focus();toggle(false)}})
function scroll(){let now=ids.filter(s=>$('#'+s).getBoundingClientRect().top<innerHeight*.35).pop()||'overview'
 if(innerHeight+scrollY>=document.documentElement.scrollHeight-14)now='citation'
 all('nav a').forEach(a=>{let active=a.hash==='#'+now;a.classList.toggle('current',active);if(active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})}
addEventListener('scroll',scroll,{passive:true});scroll()
const dose=$('#dose')
$('#stops').innerHTML=study.spectra.map((v,i)=>'<button style="left:'+i*25+'%" data-j="'+i+'">'+v.alpha+'</button>').join('')
all('#stops button').forEach((b,i)=>b.onclick=()=>{dose.value=i;stats()})
$('#pcbars').innerHTML=[1,2,3,4].map(i=>'<div class="row">PC '+i+'<div class="bar"><i></i></div><b></b></div>').join('')
function stats(){
 const i=Number(dose.value),s=study.spectra[i]
 txt('#alpha','α = '+s.alpha);window.changeSpectrum(i)
 dose.setAttribute('aria-valuetext','α = '+s.alpha)
 all('#stops button').forEach((b,j)=>b.setAttribute('aria-pressed',j===i))
 all('#pcbars .row').forEach((el,j)=>{
  const num=s.eigen[j]*25,c=j?['','#9caff1','#95c4e6','#78dcd2'][j]:['#8eaaff','#afaeff','#e8b4df','#fda981','#ff9867'][i]
  el.querySelector('i').style.cssText='width:'+num+'%;color:'+c;el.querySelector('b').textContent=num.toFixed(2)+'%';el.querySelector('b').style.color=c
 })
 txt('#rank',s.rank.toFixed(2));txt('#risk',s.risk.toFixed(2))
 const pc=s.pc1.toFixed(1)+'%',tail=s.tail.toFixed(3)
 txt('#annotation',[
 t('Without feedback, the leading direction carries '+pc+' of the variance. The other three directions share the rest.','停止梯度时，第一主成分占总方差的 '+pc+'，其余三个方向共享剩余方差。'),
 t('Even 3% feedback concentrates '+pc+' of the variance in the first principal component.','仅回传 3% 的梯度，第一主成分的方差占比就已达到 '+pc+'。'),
 t('At 10% feedback, PC 1 already holds '+pc+' of the variance. FID-50K rises by only 1.43 points.','反馈强度为 10% 时，第一主成分已占总方差的 '+pc+'，而 FID-50K 仅上升 1.43 点。'),
 t('The smallest normalized eigenvalue falls to '+tail+'. The remaining variance is almost entirely in PC 1.','最小归一化特征值降至 '+tail+'，方差已几乎全部集中到第一主成分。'),
 t('Full feedback puts '+pc+' of variance in PC 1. Effective rank is close to one, even though all four channels remain.','全量反馈时，第一主成分占总方差的 '+pc+'。尽管仍有四个通道，有效秩已经接近 1。')
 ][i])
}
dose.oninput=stats
const step=$('#step'),plot=$('#plot')
function arms(){return intensity==='full'?['stop','full','recolored']:['stop','mild','mildRecolored']}
function displayScores(){
 let n=Number(step.value);txt('#scrub output',n+'k')
 $('#scores').innerHTML=arms().map((id,i)=>{
   let a=study.arms[id],v=metric==='loss'?a.loss[n-1]:a[metric]
   return '<div><div><span style="background:'+color[i]+'"></span>'+labels()[i]+'</div><b style="color:'+color[i]+'">'+v.toFixed(metric==='loss'?3:2)+'</b></div>'
 }).join('')
 const marker=$('#marker')
 if(marker)marker.setAttribute('transform','translate('+(41+Math.log(n)/Math.log(400)*(plot.clientWidth-65))+' 0)')
}
function chart(){
 let w=plot.clientWidth,h=plot.clientHeight,loss=metric==='loss',out='',L=loss?41:20,R=w-24,H=h-37
 const line=(x,y,X,Y,clr,width=1)=>'<line x1="'+x+'" y1="'+y+'" x2="'+X+'" y2="'+Y+'" stroke="'+clr+'" stroke-width="'+width+'"/>'
 const word=(x,y,v,al='middle',c='#aebbd0')=>'<text fill="'+c+'" x="'+x+'" y="'+y+'" text-anchor="'+al+'">'+v+'</text>'
 if(loss){
   const x=n=>L+(R-L)*Math.log(n)/Math.log(400),y=n=>H-(H-10)*n/1.25
   for(let u of [0,.25,.5,.75,1,1.25])out+=line(L,y(u),R,y(u),'#273550')+word(L-8,y(u)+4,String(u),'end')
   for(let u of (w<530?[1,10,100,400]:[1,3,10,30,100,400]))out+=word(x(u),H+28,u+'k')
   for(let [i,k] of arms().entries()){
    let values=study.arms[k].loss
    out+='<polyline stroke="'+color[i]+'" stroke-width="2.65" stroke-linejoin="round" points="'+values.map((v,i)=>x(i+1).toFixed(2)+','+y(v).toFixed(2)).join(' ')+'"/>'
   }
   out+='<g id="marker">'+line(0,6,0,H,'#d9e9ff99',1.4)+'</g>'
   plot.style.cursor='crosshair'
 }else{
   let max=metric==='fid'?80:1200;L=8
   for(let j=0;j<=4;j++){let x=L+(R-L)*j/4;out+=line(x,17,x,H,'#2b3951')+word(x,H+28,String(max*j/4))}
   for(let [i,k] of arms().entries()){
    let v=study.arms[k][metric],y=25+(H-15)*(i+.42)/3,x=L+(R-L)*v/max
    out+='<rect x="'+L+'" y="'+(y-9)+'" width="'+(x-L)+'" height="20" rx="4" fill="'+color[i]+'"/>'+word(L,y-24,labels()[i]+'   '+v.toFixed(2),'start',color[i])
   }
   plot.style.cursor='default'
 }
 plot.innerHTML='<svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+(loss?t('Flow loss against training steps, log step axis','横轴为对数训练步数，纵轴为流匹配损失'):t('Final distances, lower is better','最终距离，越低越好'))+'">'+out+'</svg>'
 $('#scrub').hidden=!loss;displayScores()
 const gap=study.gaps[intensity][metric]
 txt('#finding',loss?t('Training steps use a log scale. Each point averages the median loss in a 1,000-step window across three seeds.','训练步数使用对数刻度。每个点取连续 1,000 步内损失的中位数，再对三组随机种子求均值。'):metric==='fid'&&intensity==='mild'?t('At mild feedback, recoloring goes 0.04 FID points past the baseline. The small initial gap makes the recovery ratio exceed 100%.','弱反馈下，重着色后的 FID 比基线低约 0.04 点。初始差距很小，因此恢复比例略高于 100%。'):t('Recoloring closes '+gap.pct.toFixed(2)+'% of the gap. Of the '+gap.harm.toFixed(2)+' additional points, '+gap.residual.toFixed(2)+' remain after the intervention.','重着色弥合了 '+gap.pct.toFixed(2)+'% 的差距。原本增加的 '+gap.harm.toFixed(2)+' 点中，干预后还剩 '+gap.residual.toFixed(2)+' 点。'))
}
step.oninput=displayScores
function scrub(e){if(metric!=='loss'||e.pointerType==='touch'&&e.type==='pointermove')return
 let f=(e.clientX-plot.getBoundingClientRect().left-41)/(plot.clientWidth-65)
 step.value=Math.round(Math.pow(400,Math.max(0,Math.min(1,f))));displayScores()}
plot.onpointerdown=plot.onpointermove=scrub
handle('metric',v=>{metric=v;chart()});handle('intensity',v=>{intensity=v;chart()})
new ResizeObserver(chart).observe(plot)
function table(){
 let cross=series==='shares'
 let heads=cross?[t('Dataset','数据集'),'VAE',t('Feedback','反馈'),t('Gap','原始差距'),t('Gap closed','弥合比例')]:[t('Backbone','架构'),t('Objective','训练目标'),t('Stop-gradient','停止梯度'),t('Full feedback','全量反馈'),t('Recolored','重着色'),t('Change with feedback','反馈引起的变化')]
 let rows=study[series].map(d=>cross?[d.dataset,d.vae+(d.seed?' · '+t('seed ','种子 ')+d.seed:''),'α = '+d.alpha,d.harm.toFixed(2),'<span class="green"><span class="bar"><i style="width:'+d.pct+'%"></i></span><strong>'+d.pct.toFixed(2)+'%</strong></span></span>']:[d.backbone,d.objective==='Flow matching'?t('Flow matching','流匹配'):d.objective,d.stop.toFixed(2),d.full.toFixed(2),d.recolored.toFixed(2),'<strong class="'+(d.harm>0?'orange':'green')+'">'+(d.harm>0?'+':'')+d.harm.toFixed(2)+'</strong>'])
 $('#table').innerHTML='<table><thead><tr>'+heads.map(n=>'<th scope="col">'+n+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map((v,j)=>'<td data-h="'+heads[j]+'">'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
 txt('#result-info',cross?t('Across five comparisons, recoloring closes 50.5–81.6% of the extra distance between real and generated images in DINOv2-L features.','在五组对比中，重着色消除了真实图像与生成图像之间额外 DINOv2-L 特征距离的 50.5%–81.6%。'):t('In 48 runs on Imagenette, feedback hurts both flow-matching models. The direction reverses for U-Net with VP-DDPM.','在 Imagenette 的 48 次训练中，使用流匹配的两种架构都受到损伤，但 U-Net 搭配 VP-DDPM 时效果反转。'))
 txt('#caveat',cross?t('Each comparison averages three paired generator seeds. The remaining gap may reflect factors beyond channel geometry. It cannot by itself establish information loss.','每组对比取三个配对生成器种子的平均值。剩余差距可能来自通道几何之外的因素，不能直接归因为信息丢失。'):t('DINOv2-L distance at 200k steps, 5,000 samples, three paired seeds per setting. A negative change means the distance decreased.','训练 20 万步，使用 5,000 个样本计算 DINOv2-L 距离。每种设置使用三组配对随机种子。负值表示距离下降。'))
}
handle('series',v=>{series=v;table()})
function localize(){
 document.documentElement.lang=t('en','zh')
 for(const [el,en] of named)el.textContent=t(en,el.dataset.zh)
 cover.setAttribute('aria-label',t('Play video','播放视频'))
 $('.reset').title=t('Reset view','重置视角')
 $('.reset').setAttribute('aria-label',$('.reset').title)
 txt('#language span',t('中文','EN'));$('#language').setAttribute('aria-label',t('切换为中文','Switch to English'))
 window.updateMotion();chapterList();captions();stats();chart();table()
}
let reset
$('#copy-cite').onclick=async()=>{
 let value=$('#cite').textContent,ok=false
 try{await navigator.clipboard.writeText(value);ok=true}catch{
   let s=getSelection(),r=document.createRange();r.selectNodeContents($('#cite'));s.removeAllRanges();s.addRange(r)
   try{ok=document.execCommand('copy');if(ok)s.removeAllRanges()}catch{}
 }
 txt('#copy-cite span',ok?t('Copied','已复制'):t('Select and copy','请选中复制'))
 clearTimeout(reset);reset=setTimeout(()=>txt('#copy-cite span',t('Copy citation','复制引用')),2200)
}
try{zh=localStorage.getItem('lang')==='zh'}catch{}
loadCaptions();localize()
})()
