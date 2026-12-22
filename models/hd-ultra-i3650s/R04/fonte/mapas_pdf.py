"""Divide os blocos ToUnicode emitidos pelo ReportLab, mantendo todos os mapeamentos."""
import io
import re
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, DecodedStreamObject

def normalizar(raw):
    def dividir(m):
        count=int(m[1])
        lines=m[2].strip().splitlines()
        if len(lines)!=count:
            raise ValueError('Número de entradas ToUnicode divergente')
        if count<=100:
            return m[0]
        blocos=[]
        for i in range(0,count,100):
            g=lines[i:i+100]
            blocos.append(str(len(g)).encode()+b' beginbfchar\n'+b'\n'.join(g)+b'\nendbfchar')
        return b'\n'.join(blocos)
    result=re.sub(rb'(\d+)\s+beginbfchar\s*(.*?)\s*endbfchar',dividir,raw,flags=re.S)
    assert re.findall(rb'<[a-fA-F0-9]+>\s+<[a-fA-F0-9]+>',result)==re.findall(rb'<[a-fA-F0-9]+>\s+<[a-fA-F0-9]+>',raw)
    return result

def fontes(wr):
    vistos=set()
    for p in wr.pages:
        for obj in p['/Resources'].get('/Font',{}).values():
            f=obj.get_object()
            if id(f) in vistos or '/ToUnicode' not in f:
                continue
            vistos.add(id(f))
            raw=f['/ToUnicode'].get_data()
            rev=normalizar(raw)
            if raw!=rev:
                st=DecodedStreamObject()
                st.set_data(rev)
                f[NameObject('/ToUnicode')]=wr._add_object(st)

def rotulos_pdf(data):
    wr=PdfWriter(clone_from=PdfReader(io.BytesIO(data)))
    fontes(wr)
    out=io.BytesIO()
    wr.write(out)
    return out.getvalue()
