# Offline: python scripts/step_to_model.py FILE.step
# Writes assets/shell-model.json and assets/shell-linework.svg. Needs cadquery-ocp and numpy.
import sys
from pathlib import Path
ASSETS=Path(__file__).resolve().parents[1]/'assets'
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_Label
try:
    from OCP.TDF import TDF_LabelSequence
except ImportError:
    from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
d=TDocStd_Document(TCollection_ExtendedString('x'));r=STEPCAFControl_Reader();r.SetNameMode(True)
r.ReadFile(sys.argv[1]);r.Transfer(d)
T=XCAFDoc_DocumentTool.ShapeTool_s(d.Main())
def name(l):
    a=TDataStd_Name()
    return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else '?'
free=TDF_LabelSequence();T.GetFreeShapes(free)
import numpy as np,time,base64,json,gzip
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.BRepLib import BRepLib,BRepLib_ToolTriangulatedShape
from OCP.TopExp import TopExp
from OCP.TopAbs import TopAbs_FACE,TopAbs_EDGE,TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.TopLoc import TopLoc_Location
from OCP.BRepAdaptor import BRepAdaptor_Curve,BRepAdaptor_Surface
from OCP.GCPnts import GCPnts_TangentialDeflection
from OCP.GeomAbs import GeomAbs_Plane,GeomAbs_C0
try: from OCP.collections import IndexedDataMap_TopoDS_Shape_List_TopoDS_Shape_TopTools_ShapeMapHasher as EMap
except ImportError: from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape as EMap
S=T.GetShape_s(free.Value(1));BRepMesh_IncrementalMesh(S,0.08,False,0.35,True);BRepLib.EncodeRegularity_s(S)
# V5.2 export axes: long axis Z, depth Y; this stands it up with the interior to the viewer
def view(p):return (p[0],p[1],p[2])
V=[];N=[];I=[];curved=[];base=0
ex=TopExp_Explorer(S,TopAbs_FACE)
while ex.More():
    f=TopoDS.Face(ex.Current());L=TopLoc_Location();t=BRep_Tool.Triangulation_s(f,L)
    if t is not None:
        BRepLib_ToolTriangulatedShape.ComputeNormals_s(f,t);tr=L.Transformation();rev=f.Orientation()==TopAbs_REVERSED
        for i in range(1,t.NbNodes()+1):
            p=t.Node(i).Transformed(tr);n=t.Normal(i).Transformed(tr);s=-1 if rev else 1
            V.append(view((p.X(),p.Y(),p.Z())));N.append(view((s*n.X(),s*n.Y(),s*n.Z())))
        c=BRepAdaptor_Surface(f).GetType()!=GeomAbs_Plane
        for i in range(1,t.NbTriangles()+1):
            a,b,d=t.Triangle(i).Get()
            if rev:b,d=d,b
            I.append((base+a-1,base+b-1,base+d-1));curved.append(c)
        base+=t.NbNodes()
    ex.Next()
m=EMap();TopExp.MapShapesAndAncestors_s(S,TopAbs_EDGE,TopAbs_FACE,m)
hard=[];soft=[]
for k in range(1,m.Size()+1):
    e=TopoDS.Edge(m.FindKey(k))
    if BRep_Tool.Degenerated_s(e):continue
    fs=[TopoDS.Face(x) for x in m.FindFromIndex(k)]
    smooth=False
    if len(fs)==2:
        if fs[0].IsSame(fs[1]):continue
        smooth=BRep_Tool.HasContinuity_s(e,fs[0],fs[1]) and BRep_Tool.Continuity_s(e,fs[0],fs[1])!=GeomAbs_C0
    elif fs and BRep_Tool.IsClosed_s(e,fs[0]):continue
    c=BRepAdaptor_Curve(e);d=GCPnts_TangentialDeflection(c,0.12,0.02)
    q=[view((p.X(),p.Y(),p.Z())) for p in (d.Value(i) for i in range(1,d.NbPoints()+1))]
    out=soft if smooth else hard
    for a,b in zip(q,q[1:]):out+= [a,b]
V=np.array(V);mid=(V.max(0)+V.min(0))/2;sc=3/(V.max(0)-V.min(0)).max()
def pack(a,t):return base64.b64encode(gzip.compress(np.asarray(a).astype(t).tobytes(),9)).decode()
q=lambda a:np.round((np.array(a)-mid)*sc*20000)
I=np.array(I);cur=np.array(curved)
D={'V':pack(q(V),'<i2'),'N':pack(np.round(np.array(N)*127),'i1'),'I':pack(I,'<u4'),'C':pack(I[cur],'<u4'),'H':pack(q(hard),'<i2'),'S':pack(q(soft),'<i2')}
json.dump(D,open(ASSETS/'shell-model.json','w'))
print('tris',len(I),'curved',cur.sum(),'edgeSegs',len(hard)//2,len(soft)//2,{k:len(v)//1024 for k,v in D.items()})

# static fallback: the viewer's resting pose with hidden lines removed (keep angles in step with hero.js)
def rot(ax,deg):
    c,s=np.cos(np.radians(deg)),np.sin(np.radians(deg))
    return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
R=rot('z',-27.32)@rot('x',-23.17)@rot('y',-28.22)@rot('x',90)
model=lambda a:(np.array(a)-mid)*sc
P=model(V)@R.T;NR=np.array(N)@R.T;DIST=9.0
def proj(p):
    w=DIST-p[...,2];return np.stack([p[...,0]/w,-p[...,1]/w,1/w],-1)
pp=proj(P);lo=pp[:,:2].min(0);k=1600/(pp[:,:2].max(0)-lo).max()
pp[:,:2]=(pp[:,:2]-lo)*k+2;W,H=(pp[:,:2].max(0)+3).astype(int)
Z=np.zeros((H,W))
for t in I:
    a,b,c=pp[t]
    x0,y0=np.floor(np.minimum(np.minimum(a,b),c)[:2]).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)[:2]).astype(int)
    den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(den)<1e-9:continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
    u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/den;v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/den
    m=(u>=-1e-3)&(v>=-1e-3)&(u+v<=1.001)
    z=u*a[2]+v*b[2]+(1-u-v)*c[2];np.maximum.at(Z,(Y[m],X[m]),z[m])
def paths(segs):
    out=[]
    for a,b in segs:
        n=max(2,int(np.linalg.norm(b[:2]-a[:2])))
        q=a+(b-a)*np.linspace(0,1,n)[:,None];x,y=np.round(q[:,:2]).astype(int).T
        near=np.min([Z[np.clip(y+j,0,H-1),np.clip(x+i,0,W-1)] for i in(-1,0,1) for j in(-1,0,1)],0)
        vis=q[:,2]>=near*(1-.0015);start=None
        for i,ok in enumerate(list(vis)+[False]):
            if ok and start is None:start=i
            elif not ok and start is not None:
                if i-start>1:out.append('M%.1f %.1fL%.1f %.1f'%(*q[start,:2],*q[i-1,:2]))
                start=None
    return ''.join(out)
def pairs(a):return proj(model(a)@R.T).reshape(-1,2,3)
def screen(p):p=p.copy();p[...,:2]=(p[...,:2]-lo)*k+2;return p
s_=(NR*(np.array([0,0,DIST])-P)).sum(1);sil=[]
for t in I[cur]:
    cut=[]
    for u,v in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
        if (s_[u]>0)!=(s_[v]>0):cut.append(P[u]+(P[v]-P[u])*s_[u]/(s_[u]-s_[v]))
    if len(cut)==2:sil.append(screen(proj(np.array(cut))))
path=lambda d,o:f'<path fill="none" stroke="#cfd9dd" stroke-opacity="{o}" stroke-width="1" vector-effect="non-scaling-stroke" d="{d}"/>'
(ASSETS/'shell-linework.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'+path(paths(screen(pairs(hard)))+paths(sil),.95)+path(paths(screen(pairs(soft))),.45)+'</svg>\n')
