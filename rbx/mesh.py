"""Roblox .mesh parser (versions 1.x - 7.x). Pure Python; v6/v7 Draco-compressed meshes need DracoPy.

parse_mesh(bytes) -> dict(version, verts[(x,y,z)], normals, uvs[(u,v)], colors, faces[(a,b,c)])
UVs are returned exactly as stored (v=0 at the TOP of the image).
"""
import re
import struct


class MeshError(Exception):
    pass


def _parse_v1(data, version):
    text = data.decode("latin-1")
    lines = text.split("\n", 2)
    nfaces = int(lines[1].strip())
    nums = re.findall(r"\[([^\]]*)\]", lines[2])
    scale = 0.5 if version == "1.00" else 1.0
    verts, normals, uvs, faces = [], [], [], []
    for i in range(nfaces * 3):
        p = [float(x) for x in nums[i * 3].split(",")]
        n = [float(x) for x in nums[i * 3 + 1].split(",")]
        t = [float(x) for x in nums[i * 3 + 2].split(",")]
        verts.append((p[0] * scale, p[1] * scale, p[2] * scale))
        normals.append(tuple(n))
        uvs.append((t[0], 1.0 - t[1]))
    for i in range(nfaces):
        faces.append((i * 3, i * 3 + 1, i * 3 + 2))
    return dict(version=version, verts=verts, normals=normals, uvs=uvs,
                colors=None, faces=faces)


def _read_verts(data, off, n, size):
    verts, normals, uvs, colors = [], [], [], ([] if size >= 40 else None)
    for i in range(n):
        o = off + i * size
        px, py, pz, nx, ny, nz, u, v = struct.unpack_from("<8f", data, o)
        verts.append((px, py, pz))
        normals.append((nx, ny, nz))
        uvs.append((u, v))
        if colors is not None:
            colors.append(tuple(data[o + 36:o + 40]))
    return verts, normals, uvs, colors


def _parse_chunked(data, off, version):
    """Versions 6.x / 7.x: named chunks (COREMESH, LODS, SKINNING, FACS, ...). COREMESH v1 is plain vertices and
    faces like v4; v2 is Draco-compressed (needs the DracoPy package: pip install DracoPy)."""
    chunks = {}
    while off + 16 <= len(data):
        name = data[off:off + 8].rstrip(b"\0").decode("ascii", "replace")
        cver, size = struct.unpack_from("<II", data, off + 8)
        chunks[name] = (cver, data[off + 16:off + 16 + size])
        off += 16 + size
    if "COREMESH" not in chunks:
        raise MeshError("mesh %s has no COREMESH chunk" % version)
    cver, body = chunks["COREMESH"]
    if cver == 1:
        nv = struct.unpack_from("<I", body, 0)[0]
        verts, normals, uvs, colors = _read_verts(body, 4, nv, 40)
        p = 4 + nv * 40
        nf = struct.unpack_from("<I", body, p)[0]
        faces = [struct.unpack_from("<3I", body, p + 4 + i * 12) for i in range(nf)]
    elif cver == 2:
        try:
            import DracoPy
        except ImportError:
            raise MeshError("mesh %s is Draco-compressed; install the decoder: pip install DracoPy" % version)
        m = DracoPy.decode(body[4:])            # body = uint32 size + Draco bitstream
        verts = [tuple(map(float, v)) for v in m.points]
        faces = [tuple(map(int, f)) for f in m.faces]
        uvs = [tuple(map(float, t)) for t in m.tex_coord] if m.tex_coord is not None else [(0.0, 0.0)] * len(verts)
        if m.normals is not None:
            normals = [tuple(map(float, n)) for n in m.normals]
        else:                                     # no normals stored: smooth ones from the triangles
            import numpy as np
            P, Fi = np.asarray(m.points, dtype=np.float64), np.asarray(m.faces, dtype=np.int64)
            fn = np.cross(P[Fi[:, 1]] - P[Fi[:, 0]], P[Fi[:, 2]] - P[Fi[:, 0]])
            N = np.zeros_like(P)
            for k in range(3):
                np.add.at(N, Fi[:, k], fn)
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
            normals = [tuple(map(float, n)) for n in N]
        colors = None
    else:
        raise MeshError("unsupported COREMESH chunk version %d in mesh %s" % (cver, version))
    if "LODS" in chunks:                          # keep only the highest-quality level of detail
        lv, lb = chunks["LODS"]
        try:
            _lt, _hq, n = struct.unpack_from("<HBI", lb, 0)
            lod = struct.unpack_from("<%dI" % n, lb, 7)
            if n >= 2 and lod[1] > lod[0]:
                faces = faces[lod[0]:lod[1]]
        except struct.error:
            pass
    return dict(version=version, verts=verts, normals=normals, uvs=uvs, colors=colors, faces=faces)


def parse_mesh(data):
    if not data.startswith(b"version "):
        raise MeshError("not a Roblox mesh: %r" % data[:16])
    version = data[8:12].decode()
    if version.startswith("1."):
        return _parse_v1(data, version)
    off = data.index(b"\n") + 1
    major = version[0]
    if major == "2":
        hsize, vsize, fsize, nv, nf = struct.unpack_from("<HBBII", data, off)
        lods = None
    elif major == "3":
        hsize, vsize, fsize, lsize, nlods, nv, nf = struct.unpack_from("<HBBHHII", data, off)
    elif major in "45":
        hsize, lodtype, nv, nf, nlods, nbones, bnsize, nsub, nhq, _ = struct.unpack_from(
            "<HHIIHHIHBB", data, off)
        vsize, fsize = 40, 12
    elif major in "67":
        return _parse_chunked(data, off, version)
    else:
        raise MeshError("unsupported mesh version %s" % version)
    p = off + hsize
    verts, normals, uvs, colors = _read_verts(data, p, nv, vsize)
    p += nv * vsize
    if major in "45" and nbones > 0:
        p += nv * 8
    faces = [struct.unpack_from("<3I", data, p + i * fsize) for i in range(nf)]
    p += nf * fsize
    if major != "2" and nlods >= 2:
        lod = struct.unpack_from("<%dI" % nlods, data, p)
        faces = faces[lod[0]:lod[1]]  # highest quality LOD only
    return dict(version=version, verts=verts, normals=normals, uvs=uvs,
                colors=colors, faces=faces)


if __name__ == "__main__":
    import sys
    for path in sys.argv[1:]:
        m = parse_mesh(open(path, "rb").read())
        xs = [v[0] for v in m["verts"]]; ys = [v[1] for v in m["verts"]]; zs = [v[2] for v in m["verts"]]
        us = [t[0] for t in m["uvs"]]; vs = [t[1] for t in m["uvs"]]
        print("%s v%s verts=%d faces=%d  x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]  u[%.3f,%.3f] v[%.3f,%.3f]" % (
            path.replace("\\", "/").split("/")[-1], m["version"], len(m["verts"]), len(m["faces"]),
            min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), min(us), max(us), min(vs), max(vs)))
