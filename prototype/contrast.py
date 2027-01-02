"""A page script that finds hard to read text. Shared by the browser checks."""

# Text whose contrast with the surface behind it is below WCAG AA.
FAINT = """()=>{
  // color-mix() computes to color(srgb r g b), with channels from 0 to 1.
  const parse=c=>{const n=c.match(/[\\d.]+(?:e-?\\d+)?/g).map(Number);
    if(c.startsWith('color(srgb '))for(const i of [0,1,2])n[i]*=255;
    return n.length<4?[...n,1]:n};
  const over=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1);
  const lum=c=>c.slice(0,3).map(v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4)
    .reduce((n,v,i)=>n+v*[.2126,.7152,.0722][i],0);
  const surface=n=>{
    const layers=[];
    for(;n;n=n.parentElement){
      const c=parse(getComputedStyle(n).backgroundColor);
      layers.push(c);
      if(c[3]===1)break;
    }
    return layers.reverse().reduce((b,c)=>over(c,b));
  };
  const root=document.querySelector('dialog#ask[open]')||document.querySelector('dialog[open]')||document.body;
  const walk=document.createTreeWalker(root,NodeFilter.SHOW_TEXT), found=new Set();
  while(walk.nextNode()){
    const text=walk.currentNode.data.trim(), n=walk.currentNode.parentElement;
    if(!text||!n.checkVisibility()||n.closest('script,style,option,title,:disabled'))continue;
    const s=getComputedStyle(n), back=surface(n);
    const ink=over(parse(n.closest('svg')?s.fill:s.color),back);
    const [hi,lo]=[lum(ink),lum(back)].sort((a,b)=>b-a), ratio=(hi+.05)/(lo+.05);
    const size=parseFloat(s.fontSize), large=size>=24||size>=18.66&&s.fontWeight>=700;
    if(ratio<(large?3:4.5))found.add(text.slice(0,40)+' '+ratio.toFixed(2));
  }
  return [...found];
}"""
