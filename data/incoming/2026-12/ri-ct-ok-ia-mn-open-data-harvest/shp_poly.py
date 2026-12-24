import struct
def read_polys(base):
    dbf = open(base + ".dbf", "rb").read()
    num_rec, hdr_len, rec_len = struct.unpack("<IHH", dbf[4:12])
    fields, pos = [], 32
    while dbf[pos] != 0x0D:
        fields.append((dbf[pos:pos+11].split(b"\x00", 1)[0].decode("ascii"), dbf[pos+16])); pos += 32
    records, off = [], hdr_len
    for _ in range(num_rec):
        rec, p = {}, off + 1
        for name, flen in fields:
            rec[name] = dbf[p:p+flen].decode("latin1").strip(); p += flen
        records.append(rec); off += rec_len
    shp = open(base + ".shp", "rb").read()
    p, out, idx = 100, [], 0
    while p < len(shp) and idx < len(records):
        _, clen = struct.unpack(">II", shp[p:p+8]); p += 8
        rec = records[idx]; idx += 1
        if struct.unpack("<I", shp[p:p+4])[0] == 5:
            n_parts, n_pts = struct.unpack("<II", shp[p+36:p+44])
            parts = list(struct.unpack(f"<{n_parts}I", shp[p+44:p+44+4*n_parts])) + [n_pts]
            po = p + 44 + 4 * n_parts
            pts = [struct.unpack("<dd", shp[po+16*i:po+16*(i+1)]) for i in range(n_pts)]
            out.append((rec, [pts[parts[i]:parts[i+1]] for i in range(n_parts)]))
        p += clen * 2
    return out
