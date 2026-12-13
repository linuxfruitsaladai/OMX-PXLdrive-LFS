// Illustrated settings walkthroughs. Coordinates are diagram units, not desktop pixels.
export function settingsFrame(mode, f, {colors,ink,rect,label,card,smooth,slide}) {
  const id=mode-3, accent=colors[id], paper='#fff5e9', panel='#272445'
  const title=['Spatial Layout','Window Switcher','Window Motion'][id]
  const t=smooth((f-22)/10)-smooth((f-78)/10)
  const selected=f>=22 && f<78
  let img=rect(0,0,640,384,ink)+rect(20,18,30,30,accent,8)+label(29,40,'P',ink,20)
    +label(62,40,'PXLdrive',paper,19)+label(176,40,' / '+title,accent,19)
    +rect(20,64,600,74,panel,14)+rect(20,154,600,210,'#1a1835',14)
  const cursor=(x,y)=>'<path transform="translate('+x+' '+y+')" fill="white" stroke="'+ink+'" stroke-width="2" d="M0 0 L4 28 11 21 19 34 25 30 17 17 28 15 Z"/>'
  const click=(x,y,frame)=>{
    const k=(f-frame)/8
    return k<0||k>1?'':'<circle cx="'+x+'" cy="'+y+'" r="'+(5+19*k)+'" fill="none" stroke="'+paper+'" opacity="'+(1-k)+'" stroke-width="2"/>'
  }
  let aimX=552
  if(id===0){
    const gap=12+2*[22,30,38,46,54,62].filter(n=>f>=n).length-12*smooth((f-80)/12)
    img+=label(40,108,'Horizontal gap',paper,19)+rect(403,80,194,42,ink,10)
      +label(420,109,'−',accent,24)+label(466,108,Math.round(gap)+' px',paper,18)
      +rect(554,84,37,34,accent,8)+label(566,109,'+',ink,22)
    for(let i=0;i<3;i++) img+=card(i,80+167*i+(i-1)*gap,189,1.08)
    img+=label(131,336,'Same grid. More breathing room.',accent,18)
    aimX=578
    for(const n of [22,30,38,46,54,62]) img+=click(aimX,107,n)
  }else if(id===1){
    img+=label(40,108,'Arrange cards in a row',paper,19)
      +rect(516,83,74,36,selected?accent:'#5a557b',18)+rect(521+t*38,88,26,26,paper,13)
    for(let i=2;i>=0;i--){
      const k=slide(1.38-i*.17,1.08,t)
      img+=card(i,slide(158+i*94,[240,416,64][i],t),slide(207-i*18,197,t),k)
    }
    img+=label(40,345,'ALT + TAB',paper,16)+label(470,345,selected?'ROW VIEW':'STACK',accent,16)+click(aimX,107,22)+click(aimX,107,78)
  }else{
    img+=label(40,108,'Preset',paper,19)
    for(const [i,name] of ['Lively','Snappy'].entries()){
      const active=selected===(i===1), x=288+157*i
      img+=rect(x,80,148,42,active?accent:ink,10)+label(x+40,108,name,active?ink:paper,18)
    }
    const q=selected?Math.min(1,(f-30)/9):Math.min(1,(f-3)/15)
    const k=q<=0?0:1-Math.pow(1-q,3)*Math.cos(q*(selected?4:7))
    img+=rect(68,184,194,116,'#383456',10)+rect(378,184,194,116,'#383456',10)
      +label(302,252,'→',paper,30)+card(1,76+310*k,189,1.2)
      +label(56,342,selected?'210 ms    5% bounce    15% travel':'360 ms   25% bounce    45% travel',accent,18)
    aimX=555-167*(smooth((f-65)/12)-smooth((f-86)/12))
    img+=click(555,107,22)+click(388,107,78)
  }
  const arrive=smooth((f-6)/15)-smooth((f-83)/15)
  return img+cursor(slide(454,aimX,arrive),slide(156,107,arrive))
}
