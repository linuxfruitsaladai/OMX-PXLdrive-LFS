// Original motion diagrams. Run from the project root with node assets/render.mjs.
import {settingsFrame} from './settings.mjs'
import {execFileSync as run} from 'node:child_process'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
const dir=mkdtempSync(tmpdir()+'/pxl-')
const colors=['#81fbd2','#ff9984','#afa1ff','#ffe497','#83c5ff','#ff99da']
const names=['terminal','browser','editor','music','notes','files']
const ink='#110f27'
const smooth=t=>t<0?0:t>1?1:t*t*(3-2*t)
const slide=(a,b,t)=>a+(b-a)*t
const rect=(x,y,w,h,c,r=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+c+'"/>'
const label=(x,y,v,c,size=14)=>'<text font-family="JetBrains Mono" font-weight="bold" font-size="'+size+'" x="'+x+'" y="'+y+'" fill="'+c+'">'+v+'</text>'
function card(i,x,y,k){
 const c=colors[i]
 let body=rect(0,5,148,88,'#08071f',7)+rect(0,0,148,88,c,7)+rect(2,22,144,64,'#242344',5)+label(10,16,names[i],ink,13)
 for(let j=0;j<3;j++) body+=rect(116+j*9,9,5,5,ink)
 for(let j=0;j<4;j++) body+=rect(14,34+j*12,25+(i*31+j*17)%92,4,j===0?c:'#63628a')
 return '<g transform="translate('+x+' '+y+') scale('+k+')">'+body+'</g>'
}
const modes=['overview','grid','switcher','spacing','row-view','presets']
try {
 for(const [mode,name] of modes.entries()){
  if(process.argv.length>2 && !process.argv.slice(2).includes(name))continue
  const files=[]
  for(let f=0;f<(mode<3?72:100);f++){
   const t=smooth((f-6)/21)-smooth((f-46)/21)
   let img=rect(0,0,640,384,ink)
   for(let i=0;i<30;i++)for(let j=0;j<15;j++)img+=rect(10+i*22,52+j*22,2,2,'#373459')
   img+=label(22,30,'PXLdrive  /  '+name,colors[mode],17)+label(474,30,['SUPER','SUPER + TAB','ALT + TAB'][mode],'#fff3db',16)
   if(mode>=3){
    img=settingsFrame(mode,f,{colors,ink,rect,label,card,smooth,slide})
   }else if(mode===0){
    for(let i=0;i<3;i++){
     img+=rect(117+i*140,-75+131*t,125,61,i===1?colors[0]:'#504678',6)
     for(let j=0;j<3;j++)img+=rect(123+i*140+j*38,-68+131*t,35,46,'#241d43',3)
    }
    for(let i=0;i<6;i++)img+=card(i,slide(51+(i%3)*184,97+(i%3)*152,t),slide(91+132*(i>2),147+110*(i>2),t),slide(1.12,.96,t))
   } else if(mode===1){
    for(let i=0;i<6;i++)if(i!==1)img+=card(i,65+(i%3)*178,63+101*Math.floor(i/3),1)
    const y=63+t*202
    img+=card(1,243,y,1+Math.sin(t*Math.PI)*.065)
    img+='<path fill="white" stroke="#161333" stroke-width="2" d="M351 '+(y+45)+' l3 27 7 -8 8 13 6 -4 -8 -13 12 -1 Z"/>'
   }else{
    for(let i=5;i>=0;i--){
     const depth=i-2*t
     if(depth<-.85)continue
     const k=2.1*Math.pow(.74,depth)
     img+=card(i,65+depth*104,125-depth*15,k)
    }
   }
   const path=dir+'/'+f+'.png'
   run('rsvg-convert',['-o',path],{input:'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="384">'+img+'</svg>'})
   files.push(path)
  }
  if(mode>=3) {
    run('ffmpeg',['-v','error','-y','-framerate','20','-i',dir+'/%d.png',
      '-filter_complex','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=none',
      '-loop','0','assets/'+name+'.gif'])
  } else run('magick',['-delay','5','-loop','0',...files,'-layers','Optimize','assets/'+name+'.gif'])
 }
} finally {rmSync(dir,{recursive:true})}
