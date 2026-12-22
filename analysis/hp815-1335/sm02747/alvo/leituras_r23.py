"""R23. Mantém o procedimento de aquisição, localizador e controles da R22."""
from leituras import PDF, pane, janela, test, np, csv, Path, hashlib, fitz, perturbar, ensaio
R23=Path('CAMP_HP815_4200_Contex_R23.pdf')
assert hashlib.sha256(R23.read_bytes()).hexdigest()=='a548a0ea17c3bf39b8475c43bd713e56cb5805920b0f4c545f21d4c55dbf3234'
with fitz.open(PDF['R22']) as a, fitz.open(R23) as b:
    assert a[0].read_contents().replace(b'.4 g\n',b'.49 g\n').replace(b'R22',b'R23')==b[0].read_contents()

def main():
    _,cmd=janela(42,2)
    assert cmd==(3960,1200,9600,8400)
    x,y=cmd[0]/1200,cmd[1]/1200
    with open('extracao_r23.csv','w',newline='') as arq, open('medidas_r23.csv','w',newline='') as med:
        w=csv.writer(arq)
        m=csv.writer(med)
        w.writerow('folha caso dpi x_pol y_pol saida medicoes erro_max_canal ate_1_nivel erro_media_independente'.split()
             +[f'{tipo}{n}_{eixo}' for tipo in ('canto','fid') for n in range(4) for eixo in ('x','y')]+['ultimo_evento'])
        m.writerow('linha coluna amostra x1 y1 x2 y2 erro_max_canal erro_media_independente'.split())
        for dpi in (100,150,200,300,400,421,600):
            print('DPI',dpi,flush=True)
            a=pane(dpi,R23,x,y)
            ensaio('R23','normal',dpi,x,y,a,w,m)
            if dpi==200:
                pc,cor,xy,cantos,log,chamadas=test(a,dpi)
                assert pc=='0x440d54'
                from leituras import ref
                for y1,x1,x2,y2,r,g,b in chamadas:
                    row,col=divmod((r-0x120000)//24,24)
                    idx=(row-1)*22+col-1 if row<13 else 264+(row-14)*24+col
                    label=chr(64+row)+str(col) if row<13 else 'GS'+str(col)
                    dif=np.max(np.abs(cor[row,col]-ref[idx]))
                    eq=np.max(np.abs(cor[row,col]-a[y1:y2+1,x1:x2+1].mean(axis=(0,1))))
                    m.writerow([row,col,label,x1,y1,x2,y2,round(dif,7),round(eq,7)])
                np.save('R23.npy',cor)
            if dpi in (100,200,421):
                for caso,b in perturbar(a,dpi):
                    ensaio('R23',caso,dpi,x,y,b,w,m)
                for dx,dy in [(-5,0),(5,0),(0,-10),(0,10),(-12,0),(12,0),(0,25.4/1200)]:
                    xx,yy=x+dx/25.4,y+dy/25.4
                    ensaio('R23',f'deslocamento_{dx}_{dy:.4f}',dpi,xx,yy,pane(dpi,R23,xx,yy),w,m)
                xx=janela(42,1)[1][0]/1200
                ensaio('R23','classe_1',dpi,xx,y,pane(dpi,R23,xx,y),w,m)
            arq.flush()
if __name__=='__main__':
    main()
