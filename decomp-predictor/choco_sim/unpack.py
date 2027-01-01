import struct,gzip,zlib
D=open('disc/MINI/CHOCOBO.DAT','rb').read()
BASE=659
def lzs(b):
    n=struct.unpack_from('<I',b)[0]; src=b[4:4+n]; out=bytearray(); i=0
    while i<len(src):
        f=src[i]; i+=1
        for bit in range(8):
            if i>=len(src): break
            if f>>bit&1: out.append(src[i]); i+=1
            else:
                a,c=src[i],src[i+1]; i+=2
                off=a|((c&0xf0)<<4); ln=(c&0xf)+3
                back=(len(out)-18-off)&0xfff; p=len(out)-back
                for k in range(ln): out.append(0 if p+k<0 else out[p+k])
    return bytes(out)
def chunk(lba):
    b=D[(lba-BASE)*2048:]
    if b[:2]==b'\x1f\x8b': return zlib.decompressobj(31).decompress(b)
    return lzs(b)
if __name__=='__main__':
    for lba in (0x32C,0x3C1,0x3CE,0x3F1,0x417,0x433,0x459,0x49C):
        raw=D[(lba-BASE)*2048:][:16]
        o=chunk(lba); print(hex(lba),raw.hex(),len(o),[hex(x) for x in struct.unpack_from('<18I',o)])
