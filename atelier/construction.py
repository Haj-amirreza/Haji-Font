"""Generate a drawing from positioned glyphs, in font units, for each cut."""

from io import BytesIO
from math import dist
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from .audit import shape


def point(p):
    return f"{round(p[0])} {round(p[1])}"


class Diagram(BasePen):
    def __init__(self, glyphs, em):
        super().__init__(glyphs)
        self.em = em
        self.path = []
        self.knots = []
        self.handles = []
        self.rays = []
        self.arcs = []

    def _moveTo(self, p):
        self.start = p
        self.path.append("M"+point(p))
        self.knots.append(p)

    def _lineTo(self, p):
        x,y = self.knots[-1]
        dx,dy = p[0]-x, p[1]-y
        if dist(p,(x,y)) > self.em*.115:
            self.rays.append("M"+point((x-2*dx,y-2*dy))+"L"+point((x+3*dx,y+3*dy)))
        self.path.append("L"+point(p))
        self.knots.append(p)

    def _closePath(self):
        if self.knots[-1]!=self.start:
            self._lineTo(self.start)
        self.path.append("Z")

    def _qCurveToOne(self, c, b):
        a = self.knots[-1]
        self.path.append("Q"+point(c)+" "+point(b))
        self.knots.append(b)
        self.handles.append("M"+point(a)+"L"+point(c)+" "+point(b))
        # Circumcircle through the two ends and the quadratic midpoint.
        dx,dy=b[0]-a[0],b[1]-a[1]
        u,v=(c[0]-a[0])/2+dx/4,(c[1]-a[1])/2+dy/4
        det=2*(dx*v-dy*u)
        if abs(det)<1:
            return
        i,j=dx*dx+dy*dy,u*u+v*v
        x,y=(i*v-j*dy)/det,(dx*j-u*i)/det
        r=dist((x,y),(0,0))
        if .04*self.em < r < .42*self.em and dist(a,b)>.47*r:
            self.arcs.append((dist(a,b),round(x+a[0]),round(y+a[1]),round(r)))


def plan(data, text):
    t=TTFont(BytesIO(data))
    gs=t.getGlyphSet()
    em=t["head"].unitsPerEm
    pen=Diagram(gs,em)
    pos=0
    for gid,advance,dx,dy in shape(data,text):
        gs[t.getGlyphName(gid)].draw(TransformPen(pen,(1,0,0,1,pos+dx,dy)))
        pos+=advance
    circles=[]
    for _,x,y,r in sorted(pen.arcs,reverse=True):
        if all(dist((x,y),(cx,cy))>.13*em or abs(r-cr)>.09*em for cx,cy,cr in circles):
            circles.append([x,y,r])
        if len(circles)==4:
            break
    xs,ys=zip(*pen.knots)
    pad=round(.22*em)
    return dict(em=em,box=[round(min(xs))-pad,-round(max(ys))-pad,round(max(xs)-min(xs))+2*pad,round(max(ys)-min(ys))+2*pad],path="".join(pen.path),handles="".join(pen.handles),rays="".join(pen.rays),knots=[[round(x),round(y)] for x,y in dict.fromkeys(pen.knots)],circles=circles)
