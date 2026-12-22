"""Confere termos de sete mensagens localizadas do assistente sem publicar o binário."""
from pathlib import Path
import hashlib,pefile,sys
aqui=Path(__file__).resolve().parent
arquivo=Path(sys.argv[1]) if len(sys.argv)>1 else aqui.parent/'cd2'/'CamAdjWz.dll'
assert hashlib.sha256(arquivo.read_bytes()).hexdigest()=='2f9e734e07d9e7e021f2031c507e854494421bc58134e13741ccfb93044cd057'
dll=pefile.PE(str(arquivo))
termos={0x1851:['remove','original guide plate','optical adjustment pattern'],
        0x1858:['remove','optical adjustment pattern','original guide plate'],
        0x185d:['insert','focus adjustment pattern'],
        0x188c:['remove','original guide plate','focus adjustment pattern','optical adjustment pattern'],
        0x189c:['focus adjustment pattern','front opening'],
        0x18a6:['camera','is ok'],0x18a7:['camera','needs adjusting']}
achados=set()
for t in dll.DIRECTORY_ENTRY_RESOURCE.entries:
    if t.id!=6:continue
    for bloco in t.directory.entries:
        for lingua in bloco.directory.entries:
            if lingua.id!=0x409:continue
            q=lingua.data.struct
            dados=dll.get_data(q.OffsetToData,q.Size)
            for j in range(16):
                n=int.from_bytes(dados[:2],'little')*2
                s=dados[2:n+2].decode('utf-16le').lower()
                dados=dados[n+2:]
                i=(bloco.id-1)*16+j
                if i in termos:
                    for palavra in termos[i]:
                        assert palavra in s
                        s=s.split(palavra,1)[1]
                    achados.add(i)
assert achados==set(termos)
print('Recursos confirmados',*[hex(i) for i in sorted(achados)])
