"""Execute nesta pasta após extrair o módulo e gerar teste10.csv."""
import base64,csv,hashlib,json
from pathlib import Path
from medir import signal
from original import scope,verify

with open('teste10.csv') as src:
 checked={r['sha256_linha'] for r in csv.DictReader(src) if r['divergencias']=='0'}
payload=[]
for model,y,mag in [('R01',120,1),('R03',60,1),('R03',60,1.0006),('R20',528,1)]:
 line=signal(model,y,.05,mag)
 assert len(line)==21360 and hashlib.sha256(line.tobytes()).hexdigest() in checked
 assert scope(line)==0
 verify()
 payload.append(base64.b64encode(line.tobytes()).decode())
html="""<!doctype html>
<html lang="pt-BR">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Teste 10 · HP 815mfp · CAMP</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f3ef;color:#15312f;font:16px/1.5 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:clamp(16px,4vw,50px)}header,.row{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}
header{padding-bottom:14px;border-bottom:1px solid #acb9b3;font-size:14px}strong{font-weight:650}header strong{letter-spacing:.06em}
h1{margin:22px 0 4px;font-size:clamp(26px,4vw,40px);letter-spacing:-.04em;line-height:1.18}p{margin:8px 0 18px}small,.note{font-size:14px;color:#485d58}section{background:white;border:1px solid #c8d2cc;padding:clamp(12px,2vw,23px);border-radius:12px}
label{font-size:14px;font-weight:600}.item{display:flex;flex-direction:column;gap:5px;flex:1 1 100px}.wide{flex:3 1 255px;min-width:0}
select,button{font:inherit;font-size:15px;color:#15312f;background:white;border:1px solid #95aaa1;border-radius:6px;padding:9px 7px;height:43px;max-width:100%}button{cursor:pointer}
button:hover{background:#ebf3ef}input{accent-color:#066d63;vertical-align:middle}.chart{background:#102826;border-radius:8px;margin:12px 0 14px;padding:14px 5px 4px;color:#e4f5ef}
#legend{padding:0 10px;font-size:13px;display:flex;flex-wrap:wrap;gap:11px}#primary:before,#second:before{content:"";display:inline-block;width:18px;height:3px;background:#79edcf;vertical-align:middle;margin-right:6px}#second:before{background:#ffb575}
canvas{width:100%;height:clamp(240px,38vh,420px);display:block;touch-action:pan-y}.num{font-variant-numeric:tabular-nums;font-size:14px}
#range{width:100%;display:block;margin:9px 0 14px}.line{padding-top:12px;border-top:1px solid #ced9d3;margin-top:16px}
#overlay{margin-top:10px;display:block}#overlay[hidden],#second[hidden]{display:none}
</style>
<main><header><strong>CAMP &nbsp; / &nbsp; HP 815mfp</strong><span>SCANtest 02885 &nbsp;·&nbsp; Simulação</span></header>
<h1>Teste 10 · Perfil das câmeras</h1>
<p>Compare a forma do sinal antes e depois do ajuste óptico. O teste é visual e não emite aprovação automática.</p>
<section>
<div class="row">
<label class="item wide">Folha e linha de leitura<select id="sheet">
<option>R01 · Foco central · 120 mm</option>
<option selected>R03 · Antes · 60 mm</option>
<option>R03 · Após +0,06% em B · 60 mm</option>
<option>R20 · Diagonais · 528 mm</option>
</select></label>
<label class="item">Câmera<select id="cam"><option>A</option><option selected>B</option></select></label>
<label class="item">Ampliação<select id="zoom"><option value="1">1× · Inteira</option><option>4</option><option>16</option><option selected>64</option><option>128</option><option>256</option></select></label>
</div>
<label id="overlay"><input type="checkbox" id="both" checked> Sobrepor os dois perfis da R03</label>
<div class="chart">
<div id="legend"><span id="primary"></span><span id="second"></span></div>
<canvas id="signal" role="img" aria-label="Intensidade digital de zero a 255 por amostra"></canvas>
</div>
<div class="row num"><label for="range">Posição na câmera</label><output id="interval"></output></div>
<input type="range" id="range" min="0" max="10679" value="1950">
<div class="row num"><button id="reset">Ver sinal inteiro</button><span id="cursor">Toque no gráfico para ler a intensidade.</span></div>
<div class="line note">Cada câmera contém 10.680 amostras. O eixo vertical mostra intensidade digital de 0 a 255. Em vistas distantes, cada coluna reúne os valores mínimo e máximo. Use 64× ou mais para ver as linhas individuais.</div>
</section>
<p class="note">Os cortes foram medidos a partir da borda superior dos PDFs a 1.200 dpi, com desfoque simulado de 0,050 mm. O ajuste altera apenas a ampliação óptica modelada da câmera B. Em A os dois perfis coincidem.</p>
<p class="note">As 85.440 amostras destes quatro perfis foram conferidas com a rotina de traçado da DLL original. A visualização funciona offline e não representa uma leitura física do equipamento.</p>
</main>
<script>
const data=PAYLOAD.map(s=>Uint8Array.from(atob(s),ch=>ch.charCodeAt(0)));
const $=id=>document.getElementById(id),cv=$('signal'),ctx=cv.getContext('2d'),N=10680;
const fmt=n=>n.toLocaleString('pt-BR'),labels=['R01 · Foco','R03 · Antes','R03 · Após ajuste','R20 · Diagonais'];
let probe=null;
function windowInfo(){
 const n=Math.round(N/Number($('zoom').value)),start=Math.max(0,Math.min(N-n,Number($('range').value)-Math.floor(n/2)));
 return {n,start,left:37,width:cv.clientWidth-60};
}
function plot(){
 const w=cv.clientWidth,h=cv.clientHeight,r=Math.min(devicePixelRatio||1,3);
 cv.width=w*r;cv.height=h*r;ctx.scale(r,r);
 const {n,start,left,width}=windowInfo(),t=21,b=h-39,end=start+n-1;
 const off=$('cam').selectedIndex*N,i=$('sheet').selectedIndex,j=i===1?2:1;
 const paired=i===1||i===2,show=paired&&$('both').checked;
 $('overlay').hidden=!paired;$('second').hidden=!show;
 $('primary').textContent=labels[i];$('second').textContent=labels[j];
 $('interval').textContent=fmt(start)+' – '+fmt(end)+' · '+fmt(n)+' amostras';
 $('range').disabled=n===N;
 const y=v=>b-v*(b-t)/255,x=k=>left+width*(k-start)/(n-1);
 ctx.font='12px system-ui';ctx.textAlign='right';ctx.lineWidth=1;
 for(const v of [0,64,128,192,255]){
  ctx.fillStyle='#cee1da';ctx.fillText(v,left-7,y(v)+4);
  ctx.fillStyle='#31504c';ctx.fillRect(left,y(v),width,1);
 }
 ctx.textAlign='center';
 const divisions=Math.min(6,Math.max(2,Math.floor(width/75)));
 for(let k=0;k<=divisions;k++){
  const a=Math.round(start+(n-1)*k/divisions);
  ctx.fillStyle='#284540';ctx.fillRect(x(a),t,1,b-t);
  ctx.fillStyle='#cee1da';ctx.fillText(fmt(a),x(a),b+23);
 }
 function line(m,color){
  const a=data[m];ctx.strokeStyle=color;ctx.lineWidth=1.5;ctx.beginPath();
  if(n<=width){
   for(let k=start;k<=end;k++)ctx.lineTo(x(k),y(a[off+k]));
  }else{
   for(let k=0;k<width;k++){
    const l=start+Math.floor(n*k/width),u=start+Math.floor(n*(k+1)/width);
    let lo=255,hi=0;for(let z=l;z<u;z++){const v=a[off+z];lo=Math.min(lo,v);hi=Math.max(hi,v)}
    ctx.moveTo(left+k,y(hi)-.55);ctx.lineTo(left+k,y(lo)+.55);
   }
  }ctx.stroke();
 }
 if(show)line(j,'#ffb575');line(i,'#79edcf');
 if(probe!==null&&probe>=start&&probe<=end){
  ctx.fillStyle='white';ctx.fillRect(x(probe),t,1,b-t);
  $('cursor').textContent='Amostra '+fmt(probe)+' · Intensidade '+data[i][off+probe]+(show?' / '+data[j][off+probe]:'');
 }else $('cursor').textContent='Toque no gráfico para ler a intensidade.';
}
function point(e){const {n,start,left,width}=windowInfo();probe=start+Math.round((n-1)*Math.max(0,Math.min(1,(e.clientX-cv.getBoundingClientRect().left-left)/width)));plot()}
cv.onpointerdown=point;cv.onpointermove=point;
for(const id of ['sheet','cam','zoom','both','range'])$(id).oninput=()=>{probe=null;plot()};
$('reset').onclick=()=>{$('zoom').value='1';probe=null;plot()};
window.onresize=plot;plot();
</script></html>""".replace('PAYLOAD',json.dumps(payload))
out=Path('teste10.html')
out.write_text(html,encoding='utf8')
print(out,len(out.read_bytes()))
