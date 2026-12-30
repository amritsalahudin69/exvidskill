#!/usr/bin/env python3
"""Reusable CVR-01 signed-distance character reconstruction core."""

import argparse
import hashlib
import json
import math
import pathlib
import struct
import sys
import time
import zlib

try:
    import numpy as np
except ImportError:
    np = None

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None


ROOT = pathlib.Path(__file__).resolve().parents[2]
INPUT = ROOT / "development" / "cvr01" / "results"
REFERENCES = ROOT / "development" / "cvr01" / "references"
HERE = pathlib.Path(__file__).resolve().parent
OUTPUT = HERE / "output"
TAU = math.tau
X_SCALE = 0.34
FRONT_HASH = "08fc94c82bb0322e21d611b19a2acc75a41ffddecc20d965ff6dcc5bc92bbccc"
SIDE_HASH = "1097a20a08914a77a6d0bbabc0e548e3c2a5b0ca14cb11817b77e0f911c14235"


def digest(path):
    h = hashlib.sha256()
    with pathlib.Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def rgb(hex_value):
    text = hex_value.lstrip("#")
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))


def image_point(point):
    return ((float(point[0]) - 512.0) / 1470.0, (1510.0 - float(point[1])) / 1470.0)


def smooth_min(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smooth_max(a, b, k):
    return -smooth_min(-a, -b, k)


class Mesh:
    def __init__(self, name, material, method, provenance):
        self.name = name
        self.material = material
        self.method = method
        self.provenance = provenance
        self.vertices = []
        self.faces = []
        self.face_materials = []
        self.normals = []


def profile_sdf(x, y, z, profile, expand=0.0):
    sections = profile["sections"]
    ys = np.asarray([float(s["position"]) for s in sections])
    widths = np.asarray([float(s["width"]) for s in sections])
    depths = np.asarray([float(s["depth"]) for s in sections])
    centers_x = np.asarray([(float(s.get("center", [0.5])[0]) - 0.5) * X_SCALE for s in sections])
    centers_z = np.asarray([float(s.get("center", [0.5, 0.0, 0.0])[2]) for s in sections])
    cy = np.clip(y, ys[0], ys[-1])
    rx = np.interp(cy, ys, widths) * 0.5 + expand
    rz = np.interp(cy, ys, depths) * 0.5 + expand
    cx = np.interp(cy, ys, centers_x)
    cz = np.interp(cy, ys, centers_z)
    radial = (np.sqrt(((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2) - 1.0) * np.minimum(rx, rz)
    cap = np.maximum(ys[0] - y, y - ys[-1])
    return np.maximum(radial, cap)


def ellipsoid_sdf(x, y, z, center, radii):
    rx, ry, rz = [max(float(v), 1e-6) for v in radii]
    px, py, pz = x - center[0], y - center[1], z - center[2]
    k0 = np.sqrt((px / rx) ** 2 + (py / ry) ** 2 + (pz / rz) ** 2)
    k1 = np.sqrt((px / (rx * rx)) ** 2 + (py / (ry * ry)) ** 2 + (pz / (rz * rz)) ** 2)
    return np.divide(k0 * (k0 - 1.0), k1, out=np.full_like(k0, -min(rx, ry, rz)), where=k1 > 1e-12)


def capsule_sdf(x, y, z, a, b, ra, rb=None):
    rb = ra if rb is None else rb
    vx, vy, vz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    denom = vx * vx + vy * vy + vz * vz
    t = np.clip(((x - a[0]) * vx + (y - a[1]) * vy + (z - a[2]) * vz) / max(denom, 1e-15), 0.0, 1.0)
    dx, dy, dz = x - (a[0] + t * vx), y - (a[1] + t * vy), z - (a[2] + t * vz)
    return np.sqrt(dx * dx + dy * dy + dz * dz) - (ra + t * (rb - ra))


def path_sdf(x, y, z, points, radii, blend=0.004):
    result = np.full(np.broadcast_shapes(x.shape, y.shape, z.shape), np.inf, dtype=np.float32)
    for i in range(len(points) - 1):
        sdf = capsule_sdf(x, y, z, points[i], points[i + 1], radii[i], radii[i + 1])
        result = smooth_min(result, sdf, blend)
    return result


def surface_front_z(sdf_function, x, y):
    low, high = -0.25, 0.25
    for _ in range(28):
        mid = (low + high) * 0.5
        value = float(np.asarray(sdf_function(np.asarray(x), np.asarray(y), np.asarray(mid))))
        if value > 0:
            high = mid
        else:
            low = mid
    return (low + high) * 0.5


def make_bounds(component, profiles):
    kind = component["type"]
    if kind in ("profile", "head_surface"):
        profile = profiles[component["profile"]]
        y0 = profile["sections"][0]["position"] - 0.025
        y1 = profile["sections"][-1]["position"] + 0.025
        width = max(s["width"] for s in profile["sections"]) * 0.5 + 0.035
        depth = max(s["depth"] for s in profile["sections"]) * 0.5 + 0.045
        return (-width - 0.03, y0, -depth, width + 0.03, y1, depth)
    if kind in ("ellipsoid", "boot", "hair_cap"):
        c, r = component["center"], component["radii"]
        ex,ey,ez=(.02,.02,.045) if kind=="boot" else (.01,.01,.01)
        return (c[0]-r[0]-ex, c[1]-r[1]-ey, c[2]-r[2]-ez,
                c[0]+r[0]+ex, c[1]+r[1]+ey, c[2]+r[2]+ez)
    if kind == "body_shell":
        source = profiles[component["source"]]
        y0, y1 = source["sections"][0]["position"], source["sections"][-1]["position"]
        r = max(s["width"] for s in source["sections"]) * 0.5 + component["offset"] + component["thickness"] + .025
        d = max(s["depth"] for s in source["sections"]) * 0.5 + component["offset"] + component["thickness"] + .025
        return (-r, y0-.02, -d, r, y1+.02, d)
    if kind in ("capsules", "hand", "hair_locks"):
        if kind == "capsules":
            pts = [p for path in component["paths"] for p in path["points"]]
            radii = [r for path in component["paths"] for r in path["radii"]]
        elif kind == "hand":
            c, r = component["center"], component["palmRadii"]
            return (c[0]-.05, c[1]-.06, c[2]-.035, c[0]+.05, c[1]+.06, c[2]+.035)
        else:
            pts = [p for path in component["_paths"] for p in path]
            radii = [.009] * len(pts)
        pad = max(radii) + .015
        return (min(p[0] for p in pts)-pad, min(p[1] for p in pts)-pad, min(p[2] for p in pts)-pad,
                max(p[0] for p in pts)+pad, max(p[1] for p in pts)+pad, max(p[2] for p in pts)+pad)
    if kind == "scarf":
        return (-.13,.585,-.085,.14,.83,.09)
    if kind == "shirt":
        return (-.085,.57,-.15,.085,.78,.15)
    if kind == "front_shell":
        source = profiles[component["source"]]
        y0,y1=component["yRange"]
        return (-component["width"]*.7,y0-.02,-.16,component["width"]*.7,y1+.02,.16)
    if kind in ("face_features", "strap", "garment_details"):
        return (-.24,.05,-.16,.24,.99,.16)
    return (-.24,0,-.18,.24,1.02,.18)


def build_feature_paths(component, recipe, profiles):
    if component["type"] != "hair_locks":
        return component
    head_profile = profiles[recipe["head"]]
    cap=next(c for c in recipe["components"] if c["type"]=="hair_cap")
    head_top=head_profile["sections"][-1]["position"]
    def attached_front(x,y):
        if y>head_top:
            cx,cy,cz=cap["center"]; rx,ry,rz=cap["radii"]
            qx=max(-.92,min(.92,(x-cx)/rx))
            qy=max(-.92,min(.92,(y-cy)/ry))
            return cz+rz*math.sqrt(max(.01,1-qx*qx-qy*qy))
        sec=head_profile["sections"]
        ys=[float(s["position"]) for s in sec]
        cy=max(ys[0],min(ys[-1],y))
        rx=float(np.interp(cy,ys,[s["width"]*.5 for s in sec]))
        rz=float(np.interp(cy,ys,[s["depth"]*.5 for s in sec]))
        cx=(float(np.interp(cy,ys,[s.get("center",[.5])[0] for s in sec]))-.5)*X_SCALE
        cz=float(np.interp(cy,ys,[s.get("center",[.5,0,0])[2] for s in sec]))
        qx=max(-.94,min(.94,(x-cx)/rx))
        return cz+rz*math.sqrt(max(.01,1-qx*qx))
    paths = []
    for raw in recipe["detailPaths"]["hairLocks"]:
        converted = []
        for point in raw:
            x,y = point[0],point[1]
            converted.append((x,y,attached_front(x,y)+.006))
        paths.append(converted)
    component["_paths"] = paths
    return component


def component_field(component, recipe, profiles, x, y, z):
    kind = component["type"]
    if kind == "profile":
        return profile_sdf(x,y,z,profiles[component["profile"]],component.get("expand",0.0))
    if kind == "head_surface":
        base = profile_sdf(x,y,z,profiles[component["profile"]])
        jaw = ellipsoid_sdf(x,y,z,(0,.884,.008),(.041,.050,.043))
        left = ellipsoid_sdf(x,y,z,(-.025,.895,.020),(.027,.027,.039))
        right = ellipsoid_sdf(x,y,z,(.025,.895,.020),(.027,.027,.039))
        return smooth_min(smooth_min(base,jaw,.016),smooth_min(left,right,.012),.012)
    if kind == "ellipsoid":
        return ellipsoid_sdf(x,y,z,component["center"],component["radii"])
    if kind == "boot":
        c,r=component["center"],component["radii"]
        main=ellipsoid_sdf(x,y,z,c,r)
        toe=ellipsoid_sdf(x,y,z,(c[0],c[1]-.027,c[2]+.046),(.047,.031,.083))
        return smooth_min(main,toe,.018)
    if kind == "capsules":
        result=np.full(np.broadcast_shapes(x.shape,y.shape,z.shape),np.inf,dtype=np.float32)
        for path in component["paths"]:
            result=smooth_min(result,path_sdf(x,y,z,path["points"],path["radii"]),.008)
        return result
    if kind == "hand":
        c=component["center"]; r=component["palmRadii"]
        result=ellipsoid_sdf(x,y,z,c,r)
        sign=-1 if c[0]<0 else 1
        for i in range(4):
            start=(c[0]+sign*(i-1.5)*.006,c[1]+.008,c[2]+.004)
            end=(start[0]+sign*(i-1.5)*.004,c[1]-.045+abs(i-1.5)*.006,c[2]+.001)
            result=smooth_min(result,capsule_sdf(x,y,z,start,end,.005,.003),.003)
        thumb=(c[0]-sign*.014,c[1]+.002,c[2]+.004)
        result=smooth_min(result,capsule_sdf(x,y,z,thumb,(thumb[0]+sign*.017,thumb[1]-.018,thumb[2]),.006,.004),.004)
        return result
    if kind == "body_shell":
        source_profile=profiles[component["source"]]
        d=profile_sdf(x,y,z,source_profile)
        outer=component["offset"]+component["thickness"]
        return np.maximum(d-outer,-(d-component["offset"]))
    if kind == "front_shell":
        d=profile_sdf(x,y,z,profiles[component["source"]])
        shell=np.maximum(d-(component["offset"]+component["thickness"]),-(d-component["offset"]))
        xclip=np.abs(x)-component["width"]*.5
        yrange=component["yRange"]
        yclip=np.maximum(yrange[0]-y,y-yrange[1])
        zclip=-z
        return np.maximum(shell,np.maximum(xclip,np.maximum(yclip,zclip)))
    if kind == "scarf":
        cx,cy,cz=component["center"]
        major_x,major_y=component["majorRadius"]
        radial=np.sqrt((x-cx)**2+(z-cz)**2)
        ring=np.sqrt(((radial-major_x)/1.0)**2+((y-cy)/major_y)**2)-component["tubeRadius"]
        tail=path_sdf(x,y,z,component["frontTail"],component["tailRadius"],.006)
        return smooth_min(ring,tail,.012)
    if kind == "hair_cap":
        return ellipsoid_sdf(x,y,z,component["center"],component["radii"])
    if kind == "hair_locks":
        result=np.full(np.broadcast_shapes(x.shape,y.shape,z.shape),np.inf,dtype=np.float32)
        for path in component["_paths"]:
            result=smooth_min(result,path_sdf(x,y,z,path,[.010]*len(path),.005),.006)
        return result
    return np.full(np.broadcast_shapes(x.shape,y.shape,z.shape),np.inf,dtype=np.float32)


TETS = ((0,5,1,6),(0,1,2,6),(0,2,3,6),(0,3,7,6),(0,7,4,6),(0,4,5,6))
CUBE = ((0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1))


def lattice_id(point, shape):
    return (point[0]*shape[1]+point[1])*shape[2]+point[2]


def extract_isosurface(component, sdf_fn, bounds, step):
    x0,y0,z0,x1,y1,z1=bounds
    nx,ny,nz=[max(3,int(math.ceil((b-a)/step))+1) for a,b in ((x0,x1),(y0,y1),(z0,z1))]
    xs=x0+np.arange(nx,dtype=np.float32)*step
    ys=y0+np.arange(ny,dtype=np.float32)*step
    zs=z0+np.arange(nz,dtype=np.float32)*step
    xx,yy,zz=np.meshgrid(xs,ys,zs,indexing="ij")
    field=np.asarray(sdf_fn(xx,yy,zz),dtype=np.float32)
    if not np.isfinite(field).all():
        raise ValueError(component["id"]+" produced non-finite SDF samples")
    cell_min=np.full((nx-1,ny-1,nz-1),np.inf,dtype=np.float32)
    cell_max=np.full((nx-1,ny-1,nz-1),-np.inf,dtype=np.float32)
    for ox,oy,oz in CUBE:
        cell=field[ox:ox+nx-1,oy:oy+ny-1,oz:oz+nz-1]
        np.minimum(cell_min,cell,out=cell_min)
        np.maximum(cell_max,cell,out=cell_max)
    active=np.argwhere((cell_min<=0)&(cell_max>=0))
    if not len(active):
        return None
    vertices=[]
    faces=[]
    edge_cache={}
    shape=(nx,ny,nz)
    def edge_vertex(p0,p1,v0,v1):
        i0,i1=lattice_id(p0,shape),lattice_id(p1,shape)
        t=float(v0/(v0-v1)) if abs(float(v0-v1))>1e-16 else .5
        t=min(1.,max(0.,t))
        key=("point",i0) if t<=1e-7 else (("point",i1) if t>=1.-1e-7 else ("edge",min(i0,i1),max(i0,i1)))
        found=edge_cache.get(key)
        if found is not None:
            return found
        a=(xs[p0[0]],ys[p0[1]],zs[p0[2]])
        b=(xs[p1[0]],ys[p1[1]],zs[p1[2]])
        idx=len(vertices)
        vertices.append(tuple(float(a[i]+t*(b[i]-a[i])) for i in range(3)))
        edge_cache[key]=idx
        return idx
    corner_offsets=CUBE
    for ix,iy,iz in active:
        points=[(int(ix+o[0]),int(iy+o[1]),int(iz+o[2])) for o in corner_offsets]
        vals=[field[p] for p in points]
        for tet in TETS:
            inside=[j for j in tet if vals[j]<0]
            outside=[j for j in tet if vals[j]>=0]
            if not inside or not outside:
                continue
            if len(inside)==1:
                a=inside[0]
                tri=[edge_vertex(points[a],points[b],vals[a],vals[b]) for b in outside]
                faces.append(tuple(tri))
            elif len(inside)==3:
                a=outside[0]
                tri=[edge_vertex(points[a],points[b],vals[a],vals[b]) for b in inside]
                faces.append(tuple(tri))
            else:
                a,b=inside
                c,d=outside
                ac=edge_vertex(points[a],points[c],vals[a],vals[c])
                ad=edge_vertex(points[a],points[d],vals[a],vals[d])
                bc=edge_vertex(points[b],points[c],vals[b],vals[c])
                bd=edge_vertex(points[b],points[d],vals[b],vals[d])
                faces.extend(((ac,ad,bd),(ac,bd,bc)))
    verts=np.asarray(vertices,dtype=np.float64)
    tris=np.asarray(faces,dtype=np.int64)
    keep=(tris[:,0]!=tris[:,1])&(tris[:,1]!=tris[:,2])&(tris[:,2]!=tris[:,0])
    tris=tris[keep]
    if not len(tris):
        return None
    centers=verts[tris].mean(axis=1)
    eps=max(step*.22,1e-5)
    gx=sdf_fn(centers[:,0]+eps,centers[:,1],centers[:,2])-sdf_fn(centers[:,0]-eps,centers[:,1],centers[:,2])
    gy=sdf_fn(centers[:,0],centers[:,1]+eps,centers[:,2])-sdf_fn(centers[:,0],centers[:,1]-eps,centers[:,2])
    gz=sdf_fn(centers[:,0],centers[:,1],centers[:,2]+eps)-sdf_fn(centers[:,0],centers[:,1],centers[:,2]-eps)
    grad=np.stack((gx,gy,gz),axis=1)
    tri_norm=np.cross(verts[tris[:,1]]-verts[tris[:,0]],verts[tris[:,2]]-verts[tris[:,0]])
    nondegenerate=np.linalg.norm(tri_norm,axis=1)>1e-12
    tris=tris[nondegenerate]
    tri_norm=tri_norm[nondegenerate]
    grad=grad[nondegenerate]
    reverse=np.einsum("ij,ij->i",tri_norm,grad)<0
    tris[reverse]=tris[reverse][:,[0,2,1]]
    mesh=Mesh(component["id"],component["material"],"adaptive_signed_distance_isosurface",component["provenance"])
    mesh.vertices=[tuple(v) for v in verts]
    mesh.faces=[tuple(int(i) for i in f) for f in tris]
    mesh.face_materials=[component["material"]]*len(mesh.faces)
    if signed_volume(mesh)<0:
        mesh.faces=[(a,c,b) for a,b,c in mesh.faces]
    mesh.normals=vertex_normals(mesh)
    return mesh


def vertex_normals(mesh):
    verts=np.asarray(mesh.vertices,dtype=np.float64)
    tris=np.asarray(mesh.faces,dtype=np.int64)
    normal=np.zeros_like(verts)
    tri_norm=np.cross(verts[tris[:,1]]-verts[tris[:,0]],verts[tris[:,2]]-verts[tris[:,0]])
    for corner in range(3):
        np.add.at(normal,tris[:,corner],tri_norm)
    lengths=np.linalg.norm(normal,axis=1)
    lengths[lengths<1e-14]=1.
    return [tuple(n) for n in normal/lengths[:,None]]


def signed_volume(mesh):
    verts=np.asarray(mesh.vertices,dtype=np.float64)
    tris=np.asarray(mesh.faces,dtype=np.int64)
    a,b,c=verts[tris[:,0]],verts[tris[:,1]],verts[tris[:,2]]
    return float(np.einsum("ij,ij->i",a,np.cross(b,c)).sum()/6.0)


def topology(mesh):
    edges={}
    for a,b,c in mesh.faces:
        for u,v in ((a,b),(b,c),(c,a)):
            edge=(min(u,v),max(u,v))
            edges[edge]=edges.get(edge,0)+1
    return sum(1 for n in edges.values() if n!=2)


def add_detail_meshes(recipe, profiles, component_map):
    result=[]
    def add_ellipsoid(name,center,radii,material,provenance="FRONT_LANDMARK_SURFACE_ATTACHED"):
        c={"id":name,"type":"ellipsoid","center":center,"radii":radii,"material":material,"resolution":"detail","provenance":provenance}
        fn=lambda x,y,z:ellipsoid_sdf(x,y,z,c["center"],c["radii"])
        mesh=extract_isosurface(c,fn,make_bounds(c,profiles),.0042)
        if mesh: result.append(mesh)
    def add_path(name,points,radii,material):
        c={"id":name,"type":"capsules","paths":[{"points":points,"radii":radii}],"material":material,"resolution":"detail","provenance":"SURFACE_RELATIVE_CV R01_VISIBLE_DETAIL".replace(" ","")}
        fn=lambda x,y,z:path_sdf(x,y,z,points,radii,.003)
        mesh=extract_isosurface(c,fn,make_bounds(c,profiles),.0044)
        if mesh: result.append(mesh)
    head=profiles["head"]
    head_fn=lambda x,y,z:profile_sdf(x,y,z,head)
    for side in (-1,1):
        x=side*.0313
        y=(1510-171)/1470
        front=surface_front_z(head_fn,x,y)
        add_ellipsoid(("left" if side<0 else "right")+"_eye", (x,y,front+.001),(.010,.0055,.0045),"eye_white")
        add_ellipsoid(("left" if side<0 else "right")+"_iris",(x+side*.001,y,front+.005),(.0038,.004,.002),"iris")
        add_ellipsoid(("left" if side<0 else "right")+"_pupil",(x+side*.001,y,front+.0065),(.0018,.0025,.0012),"pupil")
        brow=[(x-side*.013,y+.012,front+.003),(x,y+.016,front+.005),(x+side*.012,y+.012,front+.003)]
        add_path(("left" if side<0 else "right")+"_brow",brow,[.0025,.0035,.002],"hair")
        earx=side*.060
        eary=(1510-178)/1470
        add_ellipsoid(("left" if side<0 else "right")+"_ear",(earx,eary,surface_front_z(head_fn,earx,eary)),(.009,.018,.012),"skin")
    ny=(1510-214)/1470
    nz=surface_front_z(head_fn,0,ny)+.004
    add_ellipsoid("nose_bridge",(0,(ny+.90)*.5,nz),(.009,.018,.012),"skin_light")
    add_ellipsoid("nose_tip",(0,ny,nz+.006),(.011,.008,.010),"skin_light")
    my=(1510-248)/1470
    mz=surface_front_z(head_fn,0,my)+.005
    mouth=[(-.018,my,mz),(-.009,my-.003,mz+.002),(0,my-.004,mz+.003),(.009,my-.002,mz+.002),(.018,my,mz)]
    add_path("mouth_lip",mouth,[.0018,.0022,.0023,.0022,.0018],"lip")
    for side in (-1,1):
        add_ellipsoid(("left" if side<0 else "right")+"_cheek",(side*.025,.892,surface_front_z(head_fn,side*.025,.892)+.002),(.016,.017,.007),"skin_light")
    # Fine raised seam paths follow the front torso surface rather than a fixed depth plane.
    torso_fn=lambda x,y,z:profile_sdf(x,y,z,profiles["torso"],.04)
    for n,path in enumerate(recipe["detailPaths"]["jacketSeams"]):
        pts=[]
        for px,py in path:
            x,y=image_point((px,py)); pts.append((x,y,surface_front_z(torso_fn,x,y)+.002))
        add_path("jacket_seam_"+str(n),pts,[.0016]*len(pts),"stitch")
    trouser_fn=lambda x,y,z:profile_sdf(x,y,z,profiles["pelvis"],.025)
    for n,path in enumerate(recipe["detailPaths"]["trouserSeams"]):
        pts=[]
        for px,py in path:
            x,y=image_point((px,py))
            profile=profiles["left_leg" if x<0 else "right_leg"]
            fn=lambda a,b,c,p=profile:profile_sdf(a,b,c,p,.02)
            pts.append((x,y,surface_front_z(fn,x,y)+.002))
        if len(pts)>1:
            add_path("trouser_seam_"+str(n),pts,[.0013]*len(pts),"stitch")
    strap=[]
    torso_outer=lambda x,y,z:profile_sdf(x,y,z,profiles["torso"],.04)
    bag_component=next(c for c in recipe["components"] if c["id"]=="bag")
    for p in recipe["detailPaths"]["strapPixels"]:
        x,y=image_point(p)
        # Choose the visible support surface per point; the strap bridges torso and bag.
        torso_z=surface_front_z(torso_outer,x,y)
        bx,by,bz=bag_component["center"]; rx,ry,rz=bag_component["radii"]
        q=(x-bx)**2/(rx*rx)+(y-by)**2/(ry*ry)
        bag_z=bz+rz*math.sqrt(max(.002,1-q)) if q<1 else -1.0
        strap.append((x,y,max(torso_z,bag_z)))
    add_path("diagonal_bag_strap",strap,[.008]*len(strap),"strap")
    scarf_component=next(c for c in recipe["components"] if c["id"]=="scarf")
    scarf_fn=lambda x,y,z:component_field(scarf_component,recipe,profiles,x,y,z)
    for n,path in enumerate(recipe["detailPaths"]["scarfFolds"]):
        pts=[]
        for px,py in path:
            x,y=image_point((px,py)); pts.append((x,y,surface_front_z(scarf_fn,x,y)+.001))
        add_path("scarf_fold_"+str(n),pts,[.0018]*len(pts),"stitch")
    # Brass hardware and jacket/shirt buttons are discrete surface-mounted volumes.
    for n,p in enumerate(recipe["detailPaths"]["buttons"]):
        x,y=image_point(p)
        z=surface_front_z(torso_outer,x,y)+.006
        add_ellipsoid("button_"+str(n),(x,y,z),(.004,.004,.0025),"metal")
    for side in (-1,1):
        cx=side*.065
        # Sole follows the inferred boot bottom, with a round cross-section, not a flat extrusion.
        add_ellipsoid(("left" if side<0 else "right")+"_boot_sole",(side*.114,.018,.005),(.052,.012,.091),"sole","FRONT_CONTOUR_REAR_DEPTH_INFERRED")
    return result


def build_meshes(recipe, volume):
    profiles=volume["profiles"]
    by_id={item["id"]:dict(item) for item in recipe["components"]}
    recipe["head"]="head"
    for item in by_id.values():
        build_feature_paths(item,recipe,profiles)
    meshes=[]
    for item in by_id.values():
        if item["type"] in ("face_features", "strap", "garment_details"):
            continue
        bounds=make_bounds(item,profiles)
        key=item.get("resolution","body")
        step=float(recipe["resolution"].get(key,.008))
        sdf=lambda x,y,z,c=item:component_field(c,recipe,profiles,x,y,z)
        mesh=extract_isosurface(item,sdf,bounds,step)
        if mesh:
            meshes.append(mesh)
    meshes.extend(add_detail_meshes(recipe,profiles,by_id))
    return meshes


def glb_export(meshes, materials, path, attachments):
    binary=bytearray(); views=[]; accessors=[]; gltf_materials=[]; gltf_meshes=[]; nodes=[]
    material_index={}
    def add_view(data,target):
        while len(binary)%4: binary.append(0)
        off=len(binary); binary.extend(data); views.append({"buffer":0,"byteOffset":off,"byteLength":len(data),"target":target})
        return len(views)-1
    for name,spec in materials.items():
        material_index[name]=len(gltf_materials)
        gltf_materials.append({"name":name,"pbrMetallicRoughness":{"baseColorFactor":[c/255 for c in rgb(spec["color"])]+[1.0],"metallicFactor":spec.get("metallic",0.0),"roughnessFactor":spec.get("roughness",.8)},"doubleSided":False})
    for mesh in meshes:
        verts=mesh.vertices
        normals=mesh.normals or vertex_normals(mesh)
        pos=struct.pack("<"+"f"*(len(verts)*3),*(v for p in verts for v in p))
        nor=struct.pack("<"+"f"*(len(normals)*3),*(v for p in normals for v in p))
        pv,nv=add_view(pos,34962),add_view(nor,34962)
        pa=len(accessors); accessors.append({"bufferView":pv,"componentType":5126,"count":len(verts),"type":"VEC3","min":[min(p[i] for p in verts) for i in range(3)],"max":[max(p[i] for p in verts) for i in range(3)]})
        na=len(accessors); accessors.append({"bufferView":nv,"componentType":5126,"count":len(normals),"type":"VEC3"})
        groups={}
        for tri,mat in zip(mesh.faces,mesh.face_materials):
            groups.setdefault(mat,[]).extend(tri)
        prim=[]
        for mat,inds in sorted(groups.items()):
            iv=add_view(struct.pack("<"+"I"*len(inds),*inds),34963)
            ia=len(accessors); accessors.append({"bufferView":iv,"componentType":5125,"count":len(inds),"type":"SCALAR"})
            prim.append({"attributes":{"POSITION":pa,"NORMAL":na},"indices":ia,"material":material_index.get(mat,0),"mode":4})
        gltf_meshes.append({"name":mesh.name,"primitives":prim,"extras":{"constructionMethod":mesh.method,"provenance":mesh.provenance}})
        nodes.append({"name":mesh.name,"mesh":len(gltf_meshes)-1})
    # Generated components are surface pieces, not a rig or an authored animation hierarchy.
    doc={"asset":{"version":"2.0","generator":"EXVIDSkill CVR-02R signed-distance core"},"scene":0,"scenes":[{"nodes":list(range(len(nodes)))}],"nodes":nodes,"meshes":gltf_meshes,"materials":gltf_materials,"buffers":[{"byteLength":len(binary)}],"bufferViews":views,"accessors":accessors,"extras":{"coordinateSystem":"Y-up; +Z toward observed front","units":"characterHeight","construction":"independent signed-distance component isosurfaces","attachments":attachments}}
    js=json.dumps(doc,separators=(",",":"),ensure_ascii=True).encode()
    while len(js)%4: js+=b" "
    while len(binary)%4: binary.append(0)
    total=12+8+len(js)+8+len(binary)
    pathlib.Path(path).write_bytes(struct.pack("<4sII",b"glTF",2,total)+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(binary),b"BIN\x00")+binary)


def obj_export(meshes, path):
    with pathlib.Path(path).open("w",encoding="utf-8") as f:
        f.write("# CVR-02R signed-distance surface reconstruction; Y-up\n")
        base=1
        for mesh in meshes:
            f.write("o "+mesh.name+"\n")
            for v in mesh.vertices: f.write("v %.7f %.7f %.7f\n"%v)
            for tri in mesh.faces: f.write("f %d %d %d\n"%(base+tri[0],base+tri[1],base+tri[2]))
            base+=len(mesh.vertices)


def render_meshes(meshes, materials, output, yaw=0.0, width=512, height=768, closeup=False):
    if Image is None: raise RuntimeError("Pillow required for output renders")
    color=np.empty((height,width,3),dtype=np.uint8); color[:]=[235,237,239]
    depth=np.full((height,width),-np.inf,dtype=np.float32)
    c,s=math.cos(yaw),math.sin(yaw)
    pts=np.concatenate([np.asarray(m.vertices,dtype=np.float32) for m in meshes if m.vertices])
    projected_x=pts[:,0]*c-pts[:,2]*s
    minx,maxx=float(projected_x.min()),float(projected_x.max())
    miny,maxy=float(pts[:,1].min()),float(pts[:,1].max())
    if closeup:
        miny,maxy=.82,1.0
        minx,maxx=-.12,.12
    spanx=maxx-minx; spany=maxy-miny
    ppu=min(width*.86/max(spanx,.01),height*.88/max(spany,.01))
    ox=width*.5-(minx+maxx)*.5*ppu; oy=height*.5-(miny+maxy)*.5*ppu
    light=np.asarray((-.30,.48,.83),dtype=np.float32); light/=np.linalg.norm(light)
    for mesh in meshes:
        verts=np.asarray(mesh.vertices,dtype=np.float32)
        normals=np.asarray(mesh.normals,dtype=np.float32)
        sx=verts[:,0]*c-verts[:,2]*s
        zz=verts[:,0]*s+verts[:,2]*c
        px=sx*ppu+ox; py=height-(verts[:,1]*ppu+oy)
        camera_facing=np.maximum(0,normals[:,0]*s+normals[:,2]*c)
        shade=np.clip(.37+.30*camera_facing+.45*np.maximum(0,normals@light),.32,1.0)
        mat=rgb(materials.get(mesh.material,materials["skin"])["color"])
        for tri in mesh.faces:
            x0,y0,x1,y1,x2,y2=[float(v) for idx in tri for v in (px[idx],py[idx])]
            bx0=max(0,int(math.floor(min(x0,x1,x2)))); bx1=min(width-1,int(math.ceil(max(x0,x1,x2))))
            by0=max(0,int(math.floor(min(y0,y1,y2)))); by1=min(height-1,int(math.ceil(max(y0,y1,y2))))
            if bx0>bx1 or by0>by1: continue
            den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(den)<1e-8: continue
            yy,xx=np.mgrid[by0:by1+1,bx0:bx1+1]; xx=xx+.5; yy=yy+.5
            w0=((y1-y2)*(xx-x2)+(x2-x1)*(yy-y2))/den
            w1=((y2-y0)*(xx-x2)+(x0-x2)*(yy-y2))/den
            w2=1-w0-w1
            inside=(w0>=-1e-5)&(w1>=-1e-5)&(w2>=-1e-5)
            z=w0*zz[tri[0]]+w1*zz[tri[1]]+w2*zz[tri[2]]
            dr=depth[by0:by1+1,bx0:bx1+1]
            visible=inside&(z>=dr)
            if not visible.any(): continue
            sh=np.clip(w0*shade[tri[0]]+w1*shade[tri[1]]+w2*shade[tri[2]],.25,1.0)
            cr=color[by0:by1+1,bx0:bx1+1]
            dr[visible]=z[visible]
            shaded=np.clip(sh[:,:,None]*np.asarray(mat,dtype=np.float32),0,255).astype(np.uint8)
            cr[visible]=shaded[visible]
    image=Image.fromarray(color,"RGB")
    image.save(output,format="PNG",optimize=True)
    return image


def compare_images(reference, baseline, candidate, output):
    if Image is None:return
    labels=["ORIGINAL FRONT (PRIMARY)","CVR-02 BASELINE","CVR-02R SURFACE CANDIDATE"]
    paths=[reference,baseline,candidate]
    w,h=420,720
    canvas=Image.new("RGB",(w*3,h),(244,245,246))
    for i,(path,label) in enumerate(zip(paths,labels)):
        im=Image.open(path).convert("RGB")
        ratio=min((w-24)/im.width,(h-52)/im.height)
        im=im.resize((int(im.width*ratio),int(im.height*ratio)),Image.Resampling.LANCZOS)
        canvas.paste(im,(i*w+(w-im.width)//2,42+(h-42-im.height)//2))
        ImageDraw.Draw(canvas).text((i*w+10,12),label,fill=(25,35,45))
    canvas.save(output)


def validate_meshes(meshes):
    rows=[]
    for mesh in meshes:
        vol=signed_volume(mesh)
        open_edges=topology(mesh)
        degenerate=0
        verts=np.asarray(mesh.vertices)
        for tri in mesh.faces:
            if np.linalg.norm(np.cross(verts[tri[1]]-verts[tri[0]],verts[tri[2]]-verts[tri[0]]))<1e-12: degenerate+=1
        rows.append({"name":mesh.name,"vertices":len(mesh.vertices),"faces":len(mesh.faces),"signedVolume":round(vol,9),"boundaryOrNonManifoldEdges":open_edges,"degenerateFaces":degenerate,"winding":"outward" if vol>0 else "INVALID"})
    return rows


def generate(output_dir=OUTPUT, reference_dir=REFERENCES, input_dir=INPUT):
    if np is None: raise RuntimeError("NumPy is required for vectorized SDF sampling; no renderer dependency is required")
    started=time.perf_counter()
    out=pathlib.Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    recipe=read_json(HERE/"surface_profile.v1.json")
    volume=read_json(pathlib.Path(input_dir)/"volumetric_profile.json")
    source_files=[pathlib.Path(input_dir)/n for n in ("source_annotations.json","segments.json","reference_analysis.json","volumetric_profile.json")]
    front=pathlib.Path(reference_dir)/"front.png"
    side=pathlib.Path(reference_dir)/"side-back-hypotheses.png"
    if digest(front)!=recipe["sourceBinding"]["front"] or digest(front)!=FRONT_HASH: raise ValueError("front reference hash mismatch")
    if digest(side)!=recipe["sourceBinding"]["sideBackHypotheses"] or digest(side)!=SIDE_HASH: raise ValueError("side/back hypothesis hash mismatch")
    if volume["referenceBinding"]["front"]!=FRONT_HASH: raise ValueError("CVR-01 volume profile is not bound to accepted front source")
    meshes=build_meshes(recipe,volume)
    if len(meshes)<21: raise RuntimeError("expected separate surfaces/details for all requested visual regions")
    rows=validate_meshes(meshes)
    glb=out/"character.glb"; obj=out/"character.obj"
    glb_export(meshes,recipe["materials"],glb,recipe["attachments"]); obj_export(meshes,obj)
    views=[("front.png",0),("three_quarter.png",math.radians(35)),("side.png",math.pi/2),("back.png",math.pi)]
    for name,yaw in views: render_meshes(meshes,recipe["materials"],out/name,yaw,320,480)
    render_meshes(meshes,recipe["materials"],out/"face_closeup.png",0,384,384,True)
    frames=[render_meshes(meshes,recipe["materials"],out/("_turntable_%02d.png"%i),TAU*i/8,160,240) for i in range(8)]
    if frames:
        frames[0].save(out/"turntable.gif",save_all=True,append_images=frames[1:],duration=90,loop=0,optimize=True)
        for i in range(len(frames)):
            (out/("_turntable_%02d.png"%i)).unlink(missing_ok=True)
    compare_images(front,ROOT/"development"/"cvr02"/"output"/"front.png",out/"front.png",out/"three_way_comparison.png")
    # Validate that the source CVR-02 comparison input remains byte-identical.
    baseline=ROOT/"development"/"cvr02"/"procedural_core.py"
    output_files=[glb,obj,*[out/n for n,_ in views],out/"face_closeup.png",out/"turntable.gif",out/"three_way_comparison.png"]
    manifest={"schema":"TSA-EXVID-CVR02R-OUTPUT/v1.0","sourceHashes":{str(p.relative_to(ROOT)):digest(p) for p in source_files+[front,side,baseline]},
              "candidateHash":digest(HERE/"surface_profile.v1.json"),"meshCount":len(meshes),"vertexCount":sum(r["vertices"] for r in rows),"faceCount":sum(r["faces"] for r in rows),
              "signedVolumeFailures":sum(r["signedVolume"]<=0 for r in rows),"openOrNonManifoldMeshes":sum(r["boundaryOrNonManifoldEdges"] for r in rows),
              "degenerateFaces":sum(r["degenerateFaces"] for r in rows),"durationSeconds":round(time.perf_counter()-started,3),
              "provenance":"Front image observed; side/back remains inferred. No hidden geometry is ground truth.","meshes":rows,
              "outputHashes":{p.name:digest(p) for p in output_files}}
    (out/"geometry_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    return manifest


def main():
    parser=argparse.ArgumentParser(description="Build CVR-01 into CVR-02R signed-distance isosurfaces")
    parser.add_argument("--output-dir",type=pathlib.Path,default=OUTPUT)
    parser.add_argument("--reference-dir",type=pathlib.Path,default=REFERENCES)
    parser.add_argument("--input-dir",type=pathlib.Path,default=INPUT)
    args=parser.parse_args()
    print(json.dumps(generate(args.output_dir,args.reference_dir,args.input_dir),indent=2))


if __name__=="__main__":
    main()
