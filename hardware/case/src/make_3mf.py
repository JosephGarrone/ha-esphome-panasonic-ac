"""Pack the case STLs (../stl/) into Bambu Studio 3MFs in ../print/.

One colour, no project settings embedded, so your own printer, process and
filament presets apply. Run after build.ps1 (or build.sh) has exported the
STLs:  python make_3mf.py
"""
import math
import os
import struct
import zipfile
from xml.sax.saxutils import escape

BED = 256.0
COLOURS = ('<basematerials id="9000">'
           '<base name="Black PETG" displaycolor="#1A1A1AFF"/>'
           '</basematerials>')

def read_stl(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[80:84])[0]
    index, verts, tris = {}, [], []
    for i in range(n):
        v = struct.unpack("<12f", data[84 + i * 50: 84 + i * 50 + 48])
        tri = []
        for k in range(3):
            p = tuple(round(c, 5) for c in v[3 + 3 * k: 6 + 3 * k])
            if p not in index:
                index[p] = len(verts)
                verts.append(p)
            tri.append(index[p])
        if len(set(tri)) == 3:
            tris.append(tri)
    return verts, tris


def bbox(meshes):
    pts = [p for v, _ in meshes for p in v]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def mesh_xml(verts, tris):
    vs = "".join(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in verts)
    ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
    return f"<mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh>"


def transform(angle_deg, tx, ty):
    c, s = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    # 3MF row-vector convention: p' = p * M
    return f"{c:.6f} {s:.6f} 0 {-s:.6f} {c:.6f} 0 0 0 1 {tx:.4f} {ty:.4f} 0"


def write_3mf(out, title, objects):
    """objects: list of (name, [(part_name, stl_path, extruder)], angle, (cx, cy))
    (cx, cy) is where the object's footprint centre lands on the bed.
    Layout mirrors what Bambu Studio itself writes: one sub-model file per
    object, parts as components, extruder per part in model_settings.config.
    No project settings are embedded, so your own printer/process/filament
    presets are used."""
    files, comps_main, build, cfg, plate = {}, [], [], [], []
    next_id = 1
    for n, (name, parts, angle, (cx, cy)) in enumerate(objects, start=1):
        meshes = [read_stl(p) for _, p, _ in parts]
        lo, hi = bbox(meshes)
        ox, oy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        sub, part_ids = [], []
        for (pname, _, ext), (v, t) in zip(parts, meshes):
            v = [(x - ox, y - oy, z - lo[2]) for x, y, z in v]
            sub.append(f'<object id="{next_id}" type="model" name="{escape(pname)}" '
                       f'pid="9000" pindex="{ext - 1}">{mesh_xml(v, t)}</object>')
            part_ids.append((next_id, pname, ext))
            next_id += 1
        path = f"3D/Objects/object_{n}.model"
        files[path] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                       '<model unit="millimeter" xml:lang="en-US" '
                       'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
                       f'<resources>{COLOURS}{"".join(sub)}</resources>\n<build/>\n</model>\n')
        obj_id = next_id
        next_id += 1
        comps = "".join(f'<component p:path="/{path}" objectid="{pid}" '
                        'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for pid, _, _ in part_ids)
        comps_main.append(f'<object id="{obj_id}" type="model" name="{escape(name)}">'
                          f'<components>{comps}</components></object>')
        build.append(f'<item objectid="{obj_id}" transform="{transform(angle, cx, cy)}" printable="1"/>')
        cfg.append(f'  <object id="{obj_id}">\n'
                   f'    <metadata key="name" value="{escape(name)}"/>\n'
                   f'    <metadata key="extruder" value="{parts[0][2]}"/>\n')
        for pid, pname, ext in part_ids:
            cfg.append(f'    <part id="{pid}" subtype="normal_part">\n'
                       f'      <metadata key="name" value="{escape(pname)}"/>\n'
                       f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                       f'      <metadata key="extruder" value="{ext}"/>\n'
                       f'    </part>\n')
        cfg.append('  </object>\n')
        plate.append('    <model_instance>\n'
                     f'      <metadata key="object_id" value="{obj_id}"/>\n'
                     '      <metadata key="instance_id" value="0"/>\n'
                     f'      <metadata key="identify_id" value="{100 + n}"/>\n'
                     '    </model_instance>\n')

    files["3D/3dmodel.model"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">\n'

        f'<metadata name="Title">{escape(title)}</metadata>\n'
        f'<resources>{"".join(comps_main)}</resources>\n'
        f'<build>{"".join(build)}</build>\n</model>\n')
    files["3D/_rels/3dmodel.model.rels"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(f'<Relationship Target="/{p}" Id="rel-{i}" '
                  'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
                  for i, p in enumerate((p for p in files if p.startswith("3D/Objects/")), start=1))
        + '</Relationships>')
    files["[Content_Types].xml"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        '<Default Extension="config" ContentType="text/xml"/>'
        '</Types>')
    files["_rels/.rels"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        '</Relationships>')
    files["Metadata/model_settings.config"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "".join(cfg)
        + '  <plate>\n'
          '    <metadata key="plater_id" value="1"/>\n'
          '    <metadata key="plater_name" value=""/>\n'
          '    <metadata key="locked" value="false"/>\n'
        + "".join(plate) + '  </plate>\n</config>\n')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ["[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model",
                     "3D/_rels/3dmodel.model.rels"] + [p for p in files if p.startswith("3D/Objects/")] \
                    :
            z.writestr(name, files[name])
    print("wrote", out)


HERE = os.path.dirname(os.path.abspath(__file__))
STL = os.path.join(HERE, "..", "stl")
PRINT = os.path.join(HERE, "..", "print")
PARTS = {   # name: (title, bed position of the footprint centre)
    "base": ("AC controller case base", (110, 128)),
    "lid": ("AC controller case lid (plate down)", (150, 128)),
}


def obj(p, spot=None):
    title, default = PARTS[p]
    return (title, [(f"{title} - PETG", os.path.join(STL, f"ac_controller_case_{p}.stl"), 1)], 0, spot or default)


if __name__ == "__main__":
    write_3mf(os.path.join(PRINT, "ac_controller_case.3mf"), "Panasonic AC controller case",
              [obj(p) for p in PARTS])
    for p in PARTS:
        write_3mf(os.path.join(PRINT, f"ac_controller_case_{p}.3mf"), PARTS[p][0], [obj(p, (BED / 2, BED / 2))])
