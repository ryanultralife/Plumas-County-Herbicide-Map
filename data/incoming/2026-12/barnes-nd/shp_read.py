import struct
def read_shapes(path):
    """Yield list of rings (list of (x,y)) per record, in file order, for polygon shapefiles. None for null shapes."""
    with open(path,'rb') as f:
        data=f.read()
    sx=open(path[:-4]+'.shx','rb').read()
    n=(len(sx)-100)//8
    out=[]
    for i in range(n):
        off, clen = struct.unpack('>ii', sx[100+8*i:108+8*i]); off*=2
        content=data[off+8:off+8+clen*2]
        st=struct.unpack('<i', content[:4])[0]
        if st==0:
            out.append(None); continue
        if st in (5,15,25):
            nparts, npts = struct.unpack('<ii', content[36:44])
            parts=list(struct.unpack('<%di'%nparts, content[44:44+4*nparts]))
            base=44+4*nparts
            pts=struct.unpack('<%dd'%(2*npts), content[base:base+16*npts])
            rings=[]
            for i,p in enumerate(parts):
                e=parts[i+1] if i+1<nparts else npts
                rings.append([(pts[2*k], pts[2*k+1]) for k in range(p,e)])
            out.append(rings)
        elif st in (3,13,23):
            nparts, npts = struct.unpack('<ii', content[36:44])
            base=44+4*nparts
            pts=struct.unpack('<%dd'%(2*npts), content[base:base+16*npts])
            out.append([[(pts[2*k], pts[2*k+1]) for k in range(npts)]])
        else:
            out.append(None)
    return out

def read_dbf(path):
    with open(path,'rb') as f:
        h=f.read(32)
        nrec=struct.unpack('<I', h[4:8])[0]
        hlen=struct.unpack('<H', h[8:10])[0]
        rlen=struct.unpack('<H', h[10:12])[0]
        fields=[]
        while True:
            fd=f.read(32)
            if fd[0]==0x0D: break
            fields.append((fd[:11].split(b'\x00')[0].decode('latin1'), fd[16]))
        f.seek(hlen)
        data=f.read()
    out=[]
    for i in range(nrec):
        rec=data[i*rlen:(i+1)*rlen]
        vals={'_deleted': rec[:1]==b'*'}; off=1
        for n,l in fields:
            vals[n]=rec[off:off+l].decode('latin1').strip(); off+=l
        out.append(vals)
    return out

def ring_centroid(ring):
    a=0; cx=0; cy=0
    for i in range(len(ring)-1):
        x0,y0=ring[i]; x1,y1=ring[i+1]
        cr=x0*y1-x1*y0
        a+=cr; cx+=(x0+x1)*cr; cy+=(y0+y1)*cr
    if abs(a)<1e-18:
        xs=[p[0] for p in ring]; ys=[p[1] for p in ring]
        return (sum(xs)/len(xs), sum(ys)/len(ys), 0.0)
    a*=0.5
    return (cx/(6*a), cy/(6*a), abs(a))

def shape_point(rings):
    """Area-weighted centroid over rings; falls back to vertex mean."""
    if not rings: return None
    tw=0; sx=0; sy=0; vx=[]; vy=[]
    for r in rings:
        if len(r)<1: continue
        cx,cy,a=ring_centroid(r)
        tw+=a; sx+=cx*a; sy+=cy*a
        vx+= [p[0] for p in r]; vy+=[p[1] for p in r]
    if tw>0: return (sx/tw, sy/tw)
    if vx: return (sum(vx)/len(vx), sum(vy)/len(vy))
    return None
