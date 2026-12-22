"""Compara os leitores R04 e R04B com o mesmo recorte do PDF.
--referencia acrescenta o TIFF conhecido ou o seu mapa de intensidades.
"""
import csv, json, tempfile, argparse, sys, os, shutil
from pathlib import Path
from collections import Counter
import pymupdf as fitz
from playwright.sync_api import sync_playwright
A=Path(__file__).resolve().parent
SCRIPT=r"""() => {
 const src=L.slice(),original=points.map(t=>t.slice()),rs=[],rows=[[],[],[],[],[]];
 for(let k=0;k<800;k++){
   if(k%40<2||k%40>37)continue;
   rows[k<80?0:k>=720?4:k>=520?3:ref[k]?1:2].push(k)
 }
 const names=['barra_sup','dados_pretos','dados_claros','fundo','barra_inf'];
 const group=rows.map(a=>Array.from({length:8},(_,j)=>a[Math.floor((j+.5)*a.length/8)]));
 function info(a){
    if(!a||a.error)return 'sem_leitura';
    if((a.bad||a.divergencias).length)return 'bits';
    if((a.unc||a.incertas).length)return 'incerto';
    if(a.suficiente===false||a.inspecao_interna===false)return 'resolucao';
    if(a.parciais?.length||a.irregularidades?.length)return 'irregular';
    return 'ok'
 }
 for(let g=0;g<5;g++)for(const k of group[g])for(const eixo of ['V','H'])for(let cent of [6,15,24])for(const largura of [1,2,3,4,6,9]){
    // 508 ppi equivalem a 20 px/mm. Os módulos medem 30 pixels.
    let x=original[0][0]+k%40*30, y=original[0][1]+Math.floor(k/40)*30;
    let a=Math.round(cent-largura/2), cor=ref[k]?255:0;
    for(let i=0;i<30;i++)for(let j=0;j<largura;j++)L[(y+(eixo==='V'?i:a+j))*w+x+(eixo==='V'?a+j:i)]=cor;
    const r=read(original),fixo=info(r);
    // O detector automático procura os cantos a cada caso.
    result=null;detect();
    let matches=r.parciais?.includes(k)||r.bad?.includes(k)||r.unc?.includes(k)||false;
    let local=!!result&&[...result.divergencias,...result.incertas,...(result.irregularidades||[])].some(([u,v])=>(u-1)*40+v-1===k)
    rs.push({regiao:names[g],linha:1+Math.floor(k/40),coluna:1+k%40,eixo,centro_px:cent,largura_px:largura,
      largura_mm:largura/20,fixo,auto:info(result),localizou_fixo:+matches,localizou_auto:+local});
    L.set(src)
 }
 return rs
}"""
CONTROLES=r"""() => {
 const src=L.slice(),versoes=[];
 function testar(nome,valor){
   result=null;detect();
   versoes.push({ensaio:nome,valor,estado:result?.estado||'sem leitura',bits:result?.divergencias.length??null,
    incertos:result?.incertas.length??null,irregulares:result?.irregularidades?.length??null,
    resolucao:result?.inspecao_interna??null});
   L.set(src)
 }
 testar('limpo',0);
 for(let v of [0,17,63,127,205,255]){L.fill(v);testar('plano',v)}
 for(let v of ['negativo','espelho','inversao_y','meia_volta']){
   for(let y=0;y<h;y++)for(let x=0;x<w;x++){
     L[y*w+x]=v==='negativo'?255-src[y*w+x]:src[(v==='espelho'?y:h-1-y)*w+(v==='inversao_y'?x:w-1-x)]
   }
   testar(v,0)
 }
 for(let lado of ['esquerda','direita','cima','baixo'])for(let d of [1,2,4,10,20,30,60]){
   for(let y=0;y<h;y++)for(let x=0;x<w;x++){
     let l=lado==='esquerda'?x:lado==='direita'?w-1-x:lado==='cima'?y:h-1-y;
     if(l<90+d)L[y*w+x]=255
   }
   testar('corte_'+lado,d)
 }
 let seed=373;
 function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
 for(let ganho of [0,.15,.30,.45,.60,.75])for(let ruido of [0,10,20,40]){
   for(let y=0;y<h;y++)for(let x=0;x<w;x++)L[y*w+x]=Math.max(0,Math.min(255,Math.round(src[y*w+x]*(1-ganho*x/(w-1))+ruido*(random()*2-1))));
   testar('sombra_'+ganho,ruido)
 }
 return versoes
}"""
def salvar(p,reg):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=reg[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(reg)

def rodar(r,d,ref=None,visual=False):
    d.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder)
        browser=pw.chromium.launch(headless=True,executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        versoes={'R04':next((r/'inspecao').glob('*Leitor_R04.html')),'R04B':next(A.glob('*Leitor_R04B.html'))}
        with fitz.open(next(r.glob('*Full_Calibration_R04.pdf'))) as doc:
            pix=doc[0].get_pixmap(dpi=508,colorspace=fitz.csGRAY,clip=fitz.Rect(951,60,1020,99)*(72/25.4))
            x0,y0=round(955.5*20)-pix.x,round(64.5*20)-pix.y
            assert (x0,y0,pix.width,pix.height)==(90,90,1380,780),(x0,y0,pix.width,pix.height)
            pix.save(tmp/'pdf.png')
        if ref:
            sys.path.insert(0,str(r/'testes'))
            from geometria import abrir
            m=abrir(ref,tmp)
            roi=m[1400:2340,22440:24224].copy()
            del m
            fitz.Pixmap(fitz.csGRAY,roi.shape[1],roi.shape[0],roi.tobytes(),False).save(tmp/'tiff.png')
        tab={}; logs=[]
        for v,path in versoes.items():
            pg=browser.new_page(viewport=dict(width=1240,height=900),offline=True)
            pg.on('pageerror',lambda e:logs.append(str(e)))
            pg.on('request',lambda q:logs.append('rede') if q.url.startswith(('http:','https:')) else None)
            pg.goto(path.as_uri())
            def abrir_trecho(nome):
                pg.locator('#take').set_input_files(tmp/nome)
                pg.wait_for_function("n=>!exemplo&&displayName===n",arg=nome,timeout=5000)
                assert pg.evaluate("result?.estado")== 'ok',pg.locator('#status').inner_text()
            abrir_trecho('pdf.png')
            assert pg.evaluate('points')==[[90,90],[1290,90],[1290,690],[90,690]],pg.evaluate('points')
            assert pg.evaluate("ref.join('')")==''.join((r/'dados/marcador.txt').read_text().split())
            dados=pg.evaluate(SCRIPT)
            assert len(dados)==1440
            salvar(d/f'riscos_{v}.csv',dados)
            manchas=pg.evaluate(RANDOM)
            assert len(manchas)==480
            salvar(d/f'manchas_{v}.csv',manchas)
            c=pg.evaluate(CONTROLES)
            salvar(d/f'controles_{v}.csv',c)
            t=dict(total=len(dados),fixo=dict(Counter(i['fixo'] for i in dados)),automatico=dict(Counter(i['auto'] for i in dados)),
                   localizados=sum(i['localizou_auto'] for i in dados),larguras={},controles=len(c))
            for w in [1,2,3,4,6,9]:
                a=[i for i in dados if i['largura_px']==w]
                t['larguras'][str(w)]=dict(Counter(i['auto'] for i in a))
            t['manchas_localizadas']={str(q):sum(i['localizou'] for i in manchas if i['diametro_mm']==q) for q in [.15,.30,.45,.60]}
            if ref:
                abrir_trecho('tiff.png')
                records=pg.evaluate(REFERENCIA)
                salvar(d/f'digitalizacao_{v}.csv',records)
                t['digitalizacao']={k:dict(Counter(i['estado'] for i in records if i['defeito']==k)) for k in ['nenhum','risco','mancha','inversao']}
            tab[v]=t
            print(v,t,flush=True)
            if v=='R04B':
                checar_interface(pg,tmp,d,visual)
            pg.close()
        assert not logs,logs
        tab['navegador']=browser.version
        tab['eventos_rede_ou_erro']=logs
        browser.close()
        (d/'resumo_leitor.json').write_text(json.dumps(tab,ensure_ascii=False,indent=2)+'\n')

def checar_interface(pg,tmp,d,visual):
    pg.click('#demo')
    assert pg.evaluate("result.estado==='ok'")
    pg.click('#stain')
    assert pg.evaluate("result.estado==='incerto'&&result.irregularidades.length===1&&result.divergencias.length===0")
    with pg.expect_download() as ev:pg.click('#save')
    res=json.loads(ev.value.path().read_text())
    assert res['irregularidades']==[[7,18]] and res['exemplo']
    if visual:pg.screenshot(path=str(d/'desktop.png'),full_page=True)
    pg.set_viewport_size(dict(width=390,height=820))
    if visual:pg.screenshot(path=str(d/'celular.png'),full_page=True)
    assert pg.evaluate('document.documentElement.scrollWidth<=390')
    pg.click('#damaged')
    assert pg.evaluate("result.estado==='falha'&&result.divergencias.length===1")
    pg.click('#rotate')
    assert pg.evaluate("!result && $('save').disabled")
    for j in range(3):pg.click('#rotate')
    assert pg.evaluate("result.estado==='falha'")
    pg.click('#demo')
    pg.click('#manual')
    def clicar(x,y):
        b=pg.locator('#v').bounding_box()
        pg.mouse.click(b['x']+x*b['width']/1080,b['y']+y*b['height']/580)
    for x,y in [(60,50),(1020,50),(1020,530),(60,530)]:clicar(x,y)
    assert pg.evaluate("result?.estado==='ok'")
    pg.click('#undo')
    assert pg.evaluate("!result&&$('save').disabled")
    clicar(60,530)
    assert pg.evaluate("result?.estado==='ok'")
    pg.locator('#take').set_input_files(dict(name='ilegivel.png',mimeType='image/png',buffer=b'x'))
    pg.wait_for_function("()=>!result&&$('save').disabled&&$('status').textContent==='Arquivo não lido'",timeout=5000)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('raiz',type=Path,help='Diretório R04 extraído')
    p.add_argument('--saida',type=Path,required=True)
    p.add_argument('--referencia',type=Path)
    p.add_argument('--visual',action='store_true')
    a=p.parse_args()
    rodar(a.raiz.resolve(),a.saida.resolve(),a.referencia,a.visual)

REFERENCIA=r"""async () => {
 // Recorte 1784 × 940. A célula L7 C18 tem centro local próximo de (802,357).
 const img=await createImageBitmap(source), out=[];
 for(const width of [1784,892,446,223])for(const fmt of ['png','jpeg','webp'])for(const ang of [0,-1,1,-3,3])for(const defeito of ['nenhum','inversao','risco','mancha']){
   const cc=document.createElement('canvas');cc.width=width;cc.height=Math.round(940*width/1784);
   const g=cc.getContext('2d');g.fillStyle='white';g.fillRect(0,0,width,cc.height);
   g.translate(width/2,cc.height/2);g.rotate(ang*Math.PI/180);g.scale(width/1784,cc.height/940);
   g.drawImage(img,-892,-470);g.translate(802-892,357-470);
   g.globalCompositeOperation='difference';g.fillStyle='#fff';
   if(defeito==='inversao') g.fillRect(-17,-17,34,34);
   if(defeito==='risco') g.fillRect(-12,-17,5,34);
   if(defeito==='mancha'){g.beginPath();g.arc(9,-9,6,0,2*Math.PI);g.fill()}
   const blob=await new Promise(r=>cc.toBlob(r,'image/'+fmt,.8));
   if(blob.type!=='image/'+fmt)throw Error('Conversão ausente');
   const ic=await createImageBitmap(blob);source.width=width;source.height=cc.height;s.drawImage(ic,0,0);
   result=null;ready();ic.close();
   let achou=!!result&&[...result.divergencias,...result.incertas,...(result.irregularidades||[])].some(([l,c])=>l===7&&c===18);
   out.push({largura:width,formato:fmt,graus:ang,defeito,localizou:+achou,estado:result?.estado||'sem leitura',
       erros:result?.divergencias.length??null,incertas:result?.incertas.length??null,
       resolucao:result?.inspecao_interna??null,irregulares:result?.irregularidades?.length??null})
 }
 img.close();return out
}"""
RANDOM=r"""() => {
 let seed=11485,out=[];
 function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
 const src=L.slice(),x0=90,y0=90;
 for(let i=0;i<480;i++){
   const k=Math.floor(800*random()),diam=[3,6,9,12][i%4],u=random()*(30-diam)+diam/2,v=random()*(30-diam)+diam/2;
   const x=x0+k%40*30,y=y0+Math.floor(k/40)*30;
   for(let iy=0;iy<30;iy++)for(let ix=0;ix<30;ix++)if(Math.hypot(ix+.5-u,iy+.5-v)<diam*.5)L[(y+iy)*w+x+ix]=ref[k]?255:0;
   result=null;detect();
   let hit=!!result&&[...result.divergencias,...result.incertas,...(result.irregularidades||[])].some(([l,c])=>(l-1)*40+c-1===k);
   out.push({ensaio:i+1,linha:1+Math.floor(k/40),coluna:1+k%40,x_px:+u.toFixed(4),y_px:+v.toFixed(4),
   diametro_mm:diam/20,estado:result?.estado||'sem leitura',localizou:+hit});
   L.set(src)
 }
 return out
}"""


if __name__=='__main__':main()
