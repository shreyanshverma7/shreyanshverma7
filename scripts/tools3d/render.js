// Renders each tool logo as a 3D object: out/<theme>/<id>.png, transparent.
const {chromium}=require('playwright');const fs=require('fs'),http=require('http'),path=require('path');
const L=require('@iconify-json/logos/icons.json'),D=require('@iconify-json/devicon/icons.json');
const pick=(j,k)=>{const i=j.icons[k];return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${i.width||j.width||16} ${i.height||j.height||16}">${i.body}</svg>`};
const simple=k=>fs.readFileSync(`node_modules/simple-icons/icons/${k}.svg`,'utf8');
// swap: colours that would vanish on a dark or light page, [from, onDark, onLight]
const LOGOS=[
 ['python',pick(L,'python')],['sql',null],['javascript',pick(D,'javascript').replace('#f0db4f','#f7df1e')],['cplusplus',pick(D,'cplusplus')],['c',pick(D,'c')],
 ['langgraph',simple('langgraph').replace('<path','<path fill="#1c3c3c"'),[['#1c3c3c','#d9e8e3','#1c3c3c']]],
 ['pytorch',pick(L,'pytorch-icon')],['tensorflow',pick(L,'tensorflow')],
 ['scikitlearn',pick(D,'scikitlearn'),[['#010101','#e6e7ea','#1b1b1b']]],['opencv',pick(D,'opencv')],
 ['pandas',pick(L,'pandas-icon'),[['#130754','#e4e3ef','#130754']]],['numpy',pick(L,'numpy')],['postgresql',pick(D,'postgresql')],
 ['mysql',pick(L,'mysql-icon'),[['#00546b','#5fb4d6','#00546b']]],
 ['react',pick(D,'react')],['fastapi',pick(L,'fastapi-icon')],['streamlit',pick(L,'streamlit')],
 ['aws',pick(L,'aws'),[['#252f3e','#e6e7ea','#252f3e']]],['docker',pick(L,'docker-icon')],['kubernetes',pick(D,'kubernetes')],
 ['terraform',pick(L,'terraform-icon')],['git',pick(L,'git-icon')],
 ['figma',pick(L,'figma')],['illustrator',pick(L,'adobe-illustrator')]];
module.exports=LOGOS.map(l=>l[0]);
if(require.main!==module)return;
const srv=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html':'text/javascript'});r.end(fs.readFileSync(f))}).listen(0,async()=>{
 const only=process.argv.slice(2);const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage();
 p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()==='error'&&console.log(m.text()));
 await p.goto(`http://localhost:${srv.address().port}/scene.html`);await p.waitForFunction('window.draw');
 for(const theme of ['dark','light']){fs.mkdirSync('out/'+theme,{recursive:true});
  for(const [id,svg,swap] of LOGOS){if(only.length&&!only.includes(id))continue;let s=svg;for(const [a,d,l] of swap||[]){if(!s.includes(a))console.log('no colour',id,a);s=s.replaceAll(a,theme==='dark'?d:l)}
   const t=Date.now();const u=await p.evaluate(([i,s,t])=>window.draw(i,s,t),[id,s,theme]);fs.writeFileSync(`out/${theme}/${id}.png`,Buffer.from(u.split(',')[1],'base64'));if(theme==='dark')console.log(id,Date.now()-t,'ms')}}
 await b.close();srv.close()});
