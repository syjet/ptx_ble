import json
from local_key import bindkey
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESCCM
p=Path(__file__).parent
cipher=AESCCM(bytes.fromhex(bindkey()),tag_length=4)
last=None
for i,line in enumerate((p/'capture.jsonl').read_text().splitlines(),1):
    r=json.loads(line)
    b=bytes.fromhex(r['adv'])[7:]
    if b==last:continue
    last=b
    plain=''
    if b[0]&8:
        plain=cipher.decrypt(b[5:11]+b[2:5]+b[-7:-4],b[11:-7]+b[-4:],b'\x11').hex()
    print(i,r['utc'][11:23],b[:5].hex(),b[-7:-4].hex() if plain else '',plain)
