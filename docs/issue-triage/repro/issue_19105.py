# Issue 19105: with a Block constraint on an arc, arcs tangent to it can no longer be dragged
import os
import FreeCAD as App
doc=App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/19105/Test-Block.FCStd')
res={}
for name in ('Sketch','Sketch001'):
    sk=doc.getObject(name)
    g=sk.Geometry[2]
    before=(g.EndPoint, g.Radius)
    # drag the free end point of arc 2 (not blocked), like a mouse drag
    rc=sk.moveGeometry(2,2,before[0]+App.Vector(1.5,1.0,0),0)
    g2=sk.Geometry[2]
    moved=(g2.EndPoint-before[0]).Length
    # also try the mid (center) of arc 1
    c1=sk.Geometry[1].Center
    rc2=sk.moveGeometry(1,3,c1+App.Vector(0.5,0.5,0),0)
    moved1=(sk.Geometry[1].Center-c1).Length
    # drag the whole edge (PointPos none), as when dragging the curve itself
    m0=sk.Geometry[2].value(sum([sk.Geometry[2].FirstParameter,sk.Geometry[2].LastParameter])/2)
    sk.moveGeometry(2,0,m0+App.Vector(1.0,1.0,0),0)
    m1=sk.Geometry[2].value(sum([sk.Geometry[2].FirstParameter,sk.Geometry[2].LastParameter])/2)
    moved2=(m1-m0).Length
    print(name,'edge drag of arc2 moved its midpoint by %.4f'%moved2)
    res[name]=(min(moved,moved2),moved1)
    print(name,'movePoint rc',rc,rc2,'arc2 end moved by %.4f, arc1 center moved by %.4f'%(moved,moved1))
if res['Sketch'][0]<1e-6 and res['Sketch001'][0]>1e-3:
    print("REPRODUCED: tangent arcs cannot move when the first arc is Blocked, but move when it is fully dimensioned")
else:
    print("NOT_REPRODUCED:",res)
