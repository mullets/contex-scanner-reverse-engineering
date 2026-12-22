from pathlib import Path
from hashlib import sha256
import os
edition=os.environ.get('EDICAO','02885')
assert edition in ('02746','02885')
novo=edition=='02885'
folder=Path('cd2' if novo else '.')
digest='2f9e734e07d9e7e021f2031c507e854494421bc58134e13741ccfb93044cd057' if novo else 'ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a'
exehash='dac5f2ff1a55f6d0599c6aecf187ac870e80b9e4c617717ef6dabd582c6e16b7' if novo else '36ca6328d647570e1ade6c859e38a10905b8fc36e31961154eb14754ed65edbd'
for name,h in [('CamAdjWz.dll',digest),('SCANtst6.exe',exehash),('SCANtst6.ini','30bb7b54391c918bfbb28d5d290c94c3754955e5cf17b821bc0a5ad9a4640ec9')]:
 assert sha256((folder/name).read_bytes()).hexdigest()==h
itest,cond,upper,mark1,mark2,mark3,post,err=(0x1001a5d9,0x1001a5df,0x1001a5e5,0x1001a601,0x1001a747,0x1001a771,0x1001a860,0x1001a89b) if novo else (0x1001a5d6,0x1001a5dc,0x1001a5e2,0x1001a602,0x1001a74a,0x1001a774,0x1001a863,0x1001a89e)
