import sys, pefile, math, collections
p=sys.argv[1]
pe=pefile.PE(p)
data=open(p,'rb').read()
print('size',len(data),'machine',hex(pe.FILE_HEADER.Machine),'ts',pe.FILE_HEADER.TimeDateStamp,'entry',hex(pe.OPTIONAL_HEADER.AddressOfEntryPoint),'imagebase',hex(pe.OPTIONAL_HEADER.ImageBase))
def ent(b):
    if not b: return 0
    c=collections.Counter(b); n=len(b)
    return -sum(v/n*math.log2(v/n) for v in c.values())
for s in pe.sections:
    raw=s.get_data()
    print(s.Name.rstrip(b'\0').decode(errors='replace').ljust(8),'va',hex(s.VirtualAddress),'vsz',hex(s.Misc_VirtualSize),'raw',hex(s.PointerToRawData),'rsz',hex(s.SizeOfRawData),'ent %.2f'%ent(raw))
end=max(s.PointerToRawData+s.SizeOfRawData for s in pe.sections)
print('end of sections',hex(end),'overlay bytes',len(data)-end)
if hasattr(pe,'DIRECTORY_ENTRY_IMPORT'):
    print('imports:',', '.join(e.dll.decode() for e in pe.DIRECTORY_ENTRY_IMPORT))
def walk(d,path=()):
    for e in d.entries:
        name=str(e.name) if e.name is not None else (pefile.RESOURCE_TYPE.get(e.id,e.id) if not path else e.id)
        if hasattr(e,'directory'): walk(e.directory,path+(name,))
        else:
            st=e.data.struct
            off=pe.get_offset_from_rva(st.OffsetToData)
            b=data[off:off+st.Size]
            print('RES','/'.join(str(x) for x in path+(name,)),'size',st.Size,'off',hex(off),'ent %.2f'%ent(b),'head',b[:16].hex())
if hasattr(pe,'DIRECTORY_ENTRY_RESOURCE'): walk(pe.DIRECTORY_ENTRY_RESOURCE)
