"""Ensaios opcionais do leitor HTML. Requer Playwright Python e Chromium.
A opção --referencia acrescenta um recorte real do TIFF conhecido ou de seu mapa de intensidades.
"""
import json
from pathlib import Path
import os
import shutil
import tempfile
import argparse
import pymupdf
from playwright.sync_api import sync_playwright

A=Path(__file__).resolve().parent
R=A.parent

def teste(saida,visual,referencia=None):
    saida.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as temp:
        browser=pw.chromium.launch(headless=True,executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        pg=browser.new_page(viewport=dict(width=1240,height=870),offline=True)
        errors=[]
        recursos=[]
        pg.on('pageerror',lambda e: errors.append(str(e)))
        pg.on('request',lambda r:recursos.append(r.url) if r.url.startswith(('http:','https:')) else None)
        pg.goto(next(A.glob('*Leitor*.html')).as_uri())
        def check(state,n=None):
            atual=pg.locator('#status').inner_text()
            assert atual==state,(atual,pg.locator('#err').inner_text())
            if n is not None:
                assert pg.locator('#diff').inner_text()==str(n)
        check('Matriz coincidente',0)
        if visual:pg.screenshot(path=str(saida/'desktop.png'),full_page=True)
        pg.click('#damaged')
        check('Matriz divergente',1)
        with pg.expect_download() as req:pg.click('#save')
        j=json.loads(Path(req.value.path()).read_text())
        assert j['exemplo'] and j['divergencias']==[[7,18]]
        pg.click('#demo')
        # Injeta uma inversão de cada vez no quadro sintético. Coordenadas externas conhecidas.
        invertidos=pg.evaluate("""() => {
          const a=L.slice(),P=points.map(x=>x.slice());let n=0;
          for(let i=0;i<800;i++) {
            const x=60+i%40*24,y=50+Math.floor(i/40)*24;
            for(let j=y;j<y+24;j++)L.fill(ref[i]?255:20,j*w+x,j*w+x+24);
            const r=read(P);
            if(r.bad?.length===1&&r.bad[0]===i)n++;
            L.set(a);
          }
          return n
        }""")
        assert invertidos==800
        # Quadriláteros simulados, com bordas inclinadas e contraste conhecido.
        persp=pg.evaluate("""() => {
           let ok=0;const bak=L.slice();
           for(let t=0;t<16;t++){
             const P=[[50+3*t,15+t],[1030-4*t,25+2*t],[920+4*t,540-t],[136-t,530+2*t]];
             const [a,b]=P[0],[c,d]=P[1],[e,f]=P[2],[g,h2]=P[3];
             // Grade sintética projetada com os mesmos quatro pontos informados na leitura.
             const mat=project(P);s.fillStyle='white';s.fillRect(0,0,w,h);s.fillStyle='#181818';
             for(let k=0;k<800;k++){if(!ref[k])continue;
               let u=k%40,v=Math.floor(k/40);s.beginPath();
               for(const [i,j]of [[u,v],[u+1,v],[u+1,v+1],[u,v+1]]){
                 const z=mat(i/40,j/20);s.lineTo(...z)
               }s.closePath();s.fill()
             }
             const im=s.getImageData(0,0,w,h).data;
             for(let i=0;i<L.length;i++)L[i]=im[i*4];
             const q=read(P);
             if(!q.error&&!q.bad.length&&!q.unc.length)ok++;
           }
           L.set(bak);sample(false);return ok
        }""")
        assert persp==16
        pp=[]
        with pymupdf.open(next(R.glob('*Full_Calibration*.pdf'))) as doc:
            for dpi in [100,150,254,300,600]:
                pix=doc[0].get_pixmap(dpi=dpi,clip=pymupdf.Rect(948,59,1023,100)*(72/25.4))
                kp=Path(temp)/f't{dpi}.png'
                pix.save(kp)
                pg.locator('#take').set_input_files(kp)
                pg.wait_for_function("() => !exemplo && displayName==='t"+str(dpi)+".png'")
                check('Matriz coincidente',0)
                pp.append(dpi)
        pg.click('#rotate')
        check('Aguardando os quatro cantos')
        for i in range(3):pg.click('#rotate')
        check('Matriz coincidente',0)
        real=[]
        if referencia:
            import sys
            sys.path.insert(0,str(R/'testes'))
            from geometria import abrir
            refdata=abrir(referencia,temp)
            # Região fixa da captura original de referência em cinza (R+2G+B)//4.
            roi=refdata[1400:2340,22440:24224].copy()
            del refdata
            kp=Path(temp)/'trecho.png'
            pymupdf.Pixmap(pymupdf.csGRAY,roi.shape[1],roi.shape[0],roi.tobytes(),False).save(kp)
            pg.locator('#take').set_input_files(kp)
            pg.wait_for_function("() => !exemplo && displayName==='trecho.png'")
            check('Matriz coincidente',0)
            real=pg.evaluate("""async () => {
               let img=await createImageBitmap(source), rows=[];
               for(let width of [1784,892,446,223]) for(let fmt of ['png','jpeg','webp']) for(let angle of [0,-1,1,-3,3]) for(let defeito of [false,true]) {
                 let cc=document.createElement('canvas');cc.width=width;cc.height=Math.round(940*width/1784);
                 let g=cc.getContext('2d');g.fillStyle='white';g.fillRect(0,0,width,cc.height);
                 g.translate(width/2,cc.height/2);g.rotate(angle*Math.PI/180);g.drawImage(img,-width/2,-cc.height/2,width,cc.height);
                 // Módulo L7 C18 do original (centro X=802, Y=357). Só esta região muda.
                 if(defeito){
                   g.globalCompositeOperation='difference';g.fillStyle='#fff';
                   g.fillRect((802-892-17)*width/1784,(357-470-17)*cc.height/940,34*width/1784,34*cc.height/940)
                 }
                 let blob=await new Promise(r=>cc.toBlob(r,'image/'+fmt,.8));
                 if(blob.type!=='image/'+fmt)throw Error('Conversão ausente');
                 let ic=await createImageBitmap(blob);source.width=width;source.height=cc.height;s.drawImage(ic,0,0);
                 ready();ic.close();rows.push({largura:width,formato:fmt,graus:angle,defeito,localizou_L7_C18:result?.divergencias.some(([l,c])=>l===7&&c===18)??false,leitura:result?.estado??'sem leitura',
                    erros:result?.divergencias.length??null,incertas:result?.incertas.length??null})
               }
               img.close();return rows
            }""")
            assert len(real)==120
            assert all(t['leitura']!='ok' for t in real if t['defeito'])
            assert all(t['leitura']=='ok' for t in real if not t['defeito'])
            (saida/'referencia_leitor.json').write_text(json.dumps(real,ensure_ascii=False,indent=2)+'\n')

        pg.click('#demo')
        pg.click('#manual')
        def clicar(x,y):
            b=pg.locator('#v').bounding_box()
            pg.mouse.click(b['x']+x*b['width']/1080,b['y']+y*b['height']/580)
        for u,v in [(60,50),(1020,50),(1020,530),(60,530)]:clicar(u,v)
        check('Matriz coincidente',0)
        pg.click('#undo')
        clicar(60,530)
        check('Matriz coincidente',0)
        pg.set_viewport_size(dict(width=390,height=820))
        pg.click('#damaged')
        check('Matriz divergente',1)
        assert pg.evaluate("document.documentElement.scrollWidth<=390")
        if visual:pg.screenshot(path=str(saida/'celular.png'),full_page=True)
        pg.click('#demo')
        invalid=pg.evaluate("""()=>{const ok=!!read([[0,0],[0,0],[0,0],[0,0]]).error;
         L.fill(230);return ok&&!!read(points).error}""")
        assert invalid and not errors and not recursos,(errors,recursos)
        res=dict(cromio=browser.version,inversoes_individuais=invertidos,perspectivas_sinteticas=persp,
                 pdf_ppi_leituras_automaticas=pp,controles='giro, desfazer, quatro pontos, contraste, área nula, exportação',
                 largura_estreita_px=390,erros_javascript=errors,requisicoes_http=len(recursos))
        browser.close()
        (saida/'teste_leitor.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n')
        print(res)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida',type=Path,default=A)
    parser.add_argument('--visual',action='store_true')
    parser.add_argument('--referencia',type=Path)
    args=parser.parse_args()
    teste(args.saida,args.visual,args.referencia)
