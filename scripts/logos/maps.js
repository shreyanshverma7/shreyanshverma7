// Paints each tool logo as a flat colour map, maps/<id>.png: red is ink, green is amber, brightness is dot size.
// Layers are painted in order. Colours: i ink, a amber, x empty. The number is dot size, for facets.
const {chromium}=require('playwright');const fs=require('fs');
const L=require('@iconify-json/logos/icons.json'),D=require('@iconify-json/devicon/icons.json');
const src=(j,k)=>{const i=j.icons[k],w=i.width||j.width||16,h=i.height||j.height||16;return {w,h,d:[...i.body.matchAll(/<path[^>]*? d="([^"]*)"/g)].map(m=>m[1])}};
const lg=fs.readFileSync('node_modules/simple-icons/icons/langgraph.svg','utf8').match(/ d="([^"]*)/)[1];
const p=(n,c,o={})=>({p:n,c,...o});           // a path; box limits it, s thickens it
const circ=(x,y,r,c)=>({circ:[x,y,r],c}), rect=(x,y,w,h,r,c)=>({rect:[x,y,w,h,r],c}); // in 0..1 of the logo
const T={
 python:[src(L,'python'),[p(0,'i'),p(1,'a')]],
 sql:[{w:100,h:97,d:['M50 0C22 0 4 7 4 16S22 32 50 32S96 25 96 16S78 0 50 0Z','M4 25C12 34 30 38 50 38S88 34 96 25V48C92 57 73 63 50 63S8 57 4 48Z','M4 57C12 66 30 70 50 70S88 66 96 57V80C92 89 73 95 50 95S8 89 4 80Z']},[p(0,'a'),p(1,'i'),p(2,'i')]],
 javascript:[src(D,'javascript'),[p(0,'a'),p(1,'x')]],
 cplusplus:[src(D,'cplusplus'),[p(0,'i.35'),p(1,'i.35'),p(2,'i.35'),p(3,'i',{eo:1}),p(3,'x',{box:[.67,.38,.33,.24],s:15}),p(3,'i',{eo:1,box:[0,0,.67,1]}),p(3,'i',{eo:1,box:[0,0,1,.43]}),p(3,'i',{eo:1,box:[0,.57,1,.43]}),p(3,'a',{box:[.69,.44,.31,.12],s:1.5})]],
 c:[src(D,'c'),[p(0,'i.35'),p(1,'i.35'),p(2,'a',{eo:1}),p(3,'i.35')]],
 langgraph:[{w:24,h:24,d:[lg]},[p(0,'i'),p(0,'a',{box:[.5,0,.5,.5]})]],
 pytorch:[src(L,'pytorch-icon'),[p(0,'i'),p(0,'a',{box:[.56,.13,.2,.15]})]],
 tensorflow:[src(D,'tensorflow'),[p(0,'i',{box:[0,0,.5,1]}),p(0,'a',{box:[.5,0,.5,1]})]],
 scikitlearn:[src(D,'scikitlearn'),[p(0,'a'),p(1,'i')]],
 opencv:[src(D,'opencv'),[p(0,'i'),p(1,'i'),p(2,'a')]],
 pandas:[src(L,'pandas-icon'),[p(0,'i'),p(1,'a'),p(2,'a')]],
 numpy:[src(L,'numpy'),[p(0,'i'),p(1,'a')]],
 postgresql:[src(L,'postgresql'),[p(1,'i'),p(3,'x',{s:3})]],
 mysql:[src(L,'mysql-icon'),[p(0,'i',{s:4}),p(1,'a',{s:10})]],
 react:[{w:100,h:88,d:['M0 0H100V88H0Z']},[p(0,'x'),{ell:[.5,.5,.47,.18,0,.052],c:'i'},{ell:[.5,.5,.47,.18,60,.052],c:'i'},{ell:[.5,.5,.47,.18,120,.052],c:'i'},circ(.5,.5,.09,'a')]],
 fastapi:[src(L,'fastapi-icon'),[p(0,'i'),{hole:0,c:'a'}]],
 streamlit:[src(L,'streamlit'),[p(0,'i'),p(2,'a'),p(1,'i.45')]],
 aws:[src(L,'aws'),[p(0,'i',{s:3}),p(1,'a',{s:5})]],
 docker:[src(L,'docker-icon'),[p(0,'i'),p(0,'a',{box:[0,0,.69,.46]})]],
 kubernetes:[src(D,'kubernetes'),[p(0,'i'),p(1,'x',{s:.6}),]],
 terraform:[src(L,'terraform-icon'),[p(1,'i'),p(0,'a')]],
 git:[src(L,'git-icon'),[{poly:[.5,.08,.92,.5,.5,.92,.08,.5],c:'a'},p(0,'i')]],
 figma:[src(L,'figma'),[p(0,'i'),p(1,'i.55'),p(2,'i'),p(3,'i.55'),p(4,'a')]],
 illustrator:[src(D,'illustrator'),[p(0,'i'),p(1,'a',{s:2}),]],
};
(async()=>{const b=await chromium.launch();const pg=await b.newPage();
const out=await pg.evaluate(([T,S])=>{const R={};
 for(const [id,[s,ops]] of Object.entries(T)){
  // true bounds of the artwork
  const sv=document.createElementNS('http://www.w3.org/2000/svg','svg');document.body.append(sv);let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
  const used=new Set(ops.map(o=>o.p??o.hole).filter(v=>v!=null));
  s.d.forEach((d,i)=>{if(!used.has(i))return;const e=document.createElementNS('http://www.w3.org/2000/svg','path');e.setAttribute('d',d);sv.append(e);const q=e.getBBox();x0=Math.min(x0,q.x);y0=Math.min(y0,q.y);x1=Math.max(x1,q.x+q.width);y1=Math.max(y1,q.y+q.height)});
  const w=x1-x0,h=y1-y0,big=Math.max(w,h),area=Math.sqrt(w*h);
  const k=S/Math.max(w,h),gw=Math.round(w*k)+8,gh=Math.round(h*k)+8;
  const cv=document.createElement('canvas');cv.width=gw;cv.height=gh;const c=cv.getContext('2d',{willReadFrequently:true});c.fillStyle='#000';c.fillRect(0,0,cv.width,cv.height);
  const col=v=>{const n=Math.round(255*(parseFloat(v.slice(1))||1));return v[0]==='x'?'#000':v[0]==='i'?`rgb(${n},0,0)`:`rgb(0,${n},0)`};
  const ox=(cv.width-w*k)/2,oy=(cv.height-h*k)/2;
  for(const o of ops){c.save();c.translate(ox,oy);c.scale(k,k);c.translate(-x0,-y0);c.fillStyle=c.strokeStyle=col(o.c);
   if(o.box){c.beginPath();c.rect(x0+o.box[0]*w,y0+o.box[1]*h,o.box[2]*w,o.box[3]*h);c.clip()}
   if(o.line){const e=o.line;c.lineCap='round';c.lineWidth=e[4]*w;c.beginPath();c.moveTo(x0+e[0]*w,y0+e[1]*h);c.lineTo(x0+e[2]*w,y0+e[3]*h);c.stroke()}
   else if(o.poly){c.beginPath();for(let i=0;i<8;i+=2)c.lineTo(x0+o.poly[i]*w,y0+o.poly[i+1]*h);c.fill()}
   else if(o.ell){const e=o.ell;c.beginPath();c.lineWidth=e[5]*w;c.ellipse(x0+e[0]*w,y0+e[1]*h,e[2]*w,e[3]*w,e[4]*Math.PI/180,0,7);c.stroke()}
   else if(o.circ){c.beginPath();c.arc(x0+o.circ[0]*w,y0+o.circ[1]*h,o.circ[2]*w,0,7);c.fill()}
   else if(o.hole!=null){ // everything inside the outline that the shape leaves open
     const t=document.createElement('canvas');t.width=cv.width;t.height=cv.height;const q=t.getContext('2d');q.fillStyle='#fff';q.translate(ox,oy);q.scale(k,k);q.translate(-x0,-y0);q.fill(new Path2D(s.d[o.hole]));
     const im=q.getImageData(0,0,t.width,t.height),W=t.width,H=t.height,seen=new Uint8Array(W*H),st=[];for(let x=0;x<W;x++)st.push(x,x+(H-1)*W);for(let y=0;y<H;y++)st.push(y*W,y*W+W-1);
     while(st.length){const i=st.pop();if(seen[i]||im.data[i*4+3]>127)continue;seen[i]=1;const x=i%W;if(x)st.push(i-1);if(x<W-1)st.push(i+1);if(i>=W)st.push(i-W);if(i<W*(H-1))st.push(i+W)}
     const m=c.getImageData(0,0,W,H);for(let i=0;i<W*H;i++)if(!seen[i]&&im.data[i*4+3]<=127){m.data[i*4]=0;m.data[i*4+1]=255}c.putImageData(m,0,0)}
   else{const P=new Path2D(s.d[o.p]);c.fill(P,o.eo?'evenodd':'nonzero');if(o.s){c.lineWidth=o.s;c.lineJoin='round';c.stroke(P)}}
   c.restore()}
  R[id]=cv.toDataURL('image/png')}
 return R},[T,900]);
fs.mkdirSync('maps',{recursive:true});for(const [k,v] of Object.entries(out))fs.writeFileSync(`maps/${k}.png`,Buffer.from(v.split(',')[1],'base64'));await b.close()})()
