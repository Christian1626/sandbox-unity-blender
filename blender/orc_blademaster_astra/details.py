"""Armour fittings, bindings, fingers and the forged cutting bevel."""
from math import cos, pi, sin, tau
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

from forge import X, Y, Z, band, loft, oval, strip, surface, sweep
import model as m
from model import (skin, shade, light, hide, dark, oak, iron, gold, rim, red, fold,
                   flash, ivory, paint, blade)
import portrait


def stud(c, p, radius=.75, color=gold):
    oval(c,'Rivet',color,p,radius,8,4)


def mantle(P):
    c = m.armor
    for t in (.14,.49,.82):
        for a in (-.92,.22,.99):
            normal = V((.34,-sin(a),cos(a))).normalized()
            p = P(t,a,4.25)
            radius = 4.8 if t == .49 else 3.5
            band(c,'Boss',iron,p,normal,radius,1.9,8,.18)
            sweep(c,'Pyramid',rim,[p,p+normal*1.34,p+normal*4.91],
                  [radius*.94,radius,radius*.43],5,Y,bevel=.16)
    for s in (-1,1):
        paths = []
        for k in range(9):
            t = k/8
            p = P(t,s*(pi/2+.16*sin(pi*t)),4)+V((0,s*1.33,3.3*sin(pi*k/4)))
            paths.append(p)
        strip(c,'RolledEdge',rim,[p+2.69*Z for p in paths],1.1,depth=.62)
        strip(c,'RolledEdge',rim,[p-2.69*Z for p in paths],.82,depth=.6)
        strip(c,'Underplate',dark,[p+V((1,-s*4,-6)) for p in paths],7,depth=2)
        strip(c,'LameGold',gold,[p+V((1,-s*2.99,-9)) for p in paths],1.76,depth=.71)
        lip = [p+V((1,-s*2.73,-9.9-3.18*sin(k*pi/4))) for k,p in enumerate(paths)]
        strip(c,'LacquerLame',hide,lip,5.96,depth=1.74,bevel=.24)
        strip(c,'GoldLeaf',gold,[p+V((0,s*1.1,-2.78)) for p in lip],1.52,depth=.72)
        for t in (.25,.67):
            strip(c,'Inset',('Enamel','6D191D'),[P(t,s*i*pi/16,4.39) for i in range(9)],
                  .49,X,depth=.25)
    for a in (-1.45,-1.05,-.53,0,.53,1.05,1.45):
        stud(c,P(0,a,6.32)-2.1*X,.73,iron)


def tasset(grid, s, tier):
    c = m.armor
    metal = gold if tier == 2 else rim
    def raised(p):
        return V(p) + V((p[0],p[1],10)).normalized()*1.28
    for j in (0,5,9,14):
        strip(c,'Splint',metal if j in (0,14) else dark,
              [raised(row[j]) for row in grid],1.63 if j in (0,14) else 1.04,
              V((s*cos(.32+2.5*j/14),sin(.32+2.5*j/14),0)),depth=.61)
    strip(c,'SkirtEdge',metal,[raised(p) for p in grid[-1]],1.77,depth=.9,bevel=.21)
    for j in (1,4,6,8,10,13):
        stud(c,raised(grid[2][j])+Z,.72)


def dao(hand,d,start,edge,normal,section):
    c = m.weapon
    for s in (-1,1):
        grid = []
        for k in range(33):
            t = k/32
            grid.append([section(t,u,s*v) for u,v in [(-.506,.07),(-.45,.26),
                 (-.17+.044*sin(k*2.62),.903),(-.125+.035*sin(k*2.62),.935)]])
        surface(c,'Hamon',('Metal','F8E5CD'),grid,loop=False,depth=.06,
                shades=[(.75+.73*cos(.24*k-.97)**6)*v for k in range(33) for v in (1.3,1.21,.94,.83)])
        surface(c,'Fuller',('Metal','796777'),[[section(k/32,u,s*v) for u,v in
                [(-.11,.87),(.38,.72),(.48,.68)]] for k in range(33)],loop=False,depth=.045)
        surface(c,'Spine',rim,[[section(k/32,u,s*.7) for u in (.455,.506)] for k in range(33)],
                loop=False,depth=.065)
        for i in (3,7,14,19,23,27):
            sweep(c,'TemperMark',rim,[section(i/32,.04,.863*s),
                  section((i+.55)/32,-.13,.93*s),section((i+1.9)/32,-.465,.23*s)],
                  [.05,.14,.02],4,Y)
    for k in range(9):
        band(c,'GripBraid',red,hand+d*(k*3.13-15),d+edge*(.45*(-1)**k),3.05,1.84,12,.21)
    for dist, r, width, col in [(-20,4.5,2,gold),(-16.87,3.76,1.43,iron),
                                (9.1,4.8,2.1,gold),(10,8.31,1.71,dark),
                                (12.84,8.83,.84,rim),(14,5.8,1.76,gold)]:
        band(c,'GuardStep',col,hand+d*dist,d,r,width,10,.19)
    for s in (-1,1):
        p = hand-d*11.5
        pts = [p,p-X*7-Z*8,p-X*(12+s*3)-Z*15,p-X*(15+s*5)-Z*26-Y*5,
               p-X*(13+s*9)-Z*36-Y*10,p-X*(11+s*11)-Z*(44-s*3)-Y*13]
        strip(c,'SwordSilk',red,pts,[2,3.2,5,6.6,8.4,.56],X,depth=.52)
        strip(c,'SwordSilkFold',fold,[v-X*1.25-Y*.31 for v in pts],[.3,.85,.6,1.3,1.6,.06],X,depth=.15)
    oval(c,'TasselKnot',red,p,(4.1,3.3,3.67),10,5)


def wrappings(c, name, start, end, r1, r2, width, turns, color, bias):
    d = (end-start).normalized()
    u = d.cross(Y).normalized()
    v = d.cross(u)
    pts = []
    for k in range(37):
        t = k/36
        a = tau*t*turns+bias
        pts.append(start.lerp(end,t)+(u*cos(a)+v*sin(a))*(r1+(r2-r1)*t))
    strip(c,name,color,pts,width,d,depth=.87,bevel=.15)


def calf(ankle,knee,s):
    rings = [(ankle+Z*4,8.2,9), (ankle+Z*20-X*s*3,10.7,11),
             (knee-Z*9,11.3,11.8)]
    for k in (-1,1):
        grid = []
        for i in range(49):
            t = i/48
            a = k*(t-.52)*tau*1.06
            row = []
            for offset in (-1.91,1.91):
                z = 19.1+25*t+offset
                j = int(z>36)
                p, w, d = rings[j]
                q, u, v = rings[j+1]
                f = (z-p.z)/(q.z-p.z)
                r = .74 + .39*k
                row.append(p.lerp(q,f)+V(((w+(u-w)*f+r)*sin(a),-(d+(v-d)*f+r)*cos(a),0)))
            grid.append(row)
        surface(m.cloth,'CalfBinding',red if k==1 else ('Silk','91201C'),grid,
                loop=False,depth=.91,bevel=.18)


def skin_marks():
    for name, paths in [
        ('Deltoid', [[(-49,157),(-45,162),(-40,166),(-38,170),(-34,174)],
                     [(-51,163),(-47,167),(-43,170),(-42,173)],
                     [(-46,165),(-43,165),(-40,164)], [(-39,169),(-36,168),(-33,169)]]),
        ('Biceps', [[(-56,145),(-53,147),(-49,148),(-46,151)],
                    [(-53,149),(-52,147),(-52,145)]])]:
        data = m.body.objects['SM_'+name].data
        bvh = BVHTree.FromPolygons([v.co*100 for v in data.vertices],
                                   [tuple(f.vertices) for f in data.polygons])
        for coords in paths:
            grid = []
            for i,(x,z) in enumerate(coords):
                p = V((x,z))
                q = V(coords[min(i+1,len(coords)-1)])
                for j in range(1 if i == len(coords)-1 else 5):
                    x1,z1 = p.lerp(q,j/5)
                    pt, normal, _, _ = bvh.ray_cast(V((x1,-60,z1)),Y)
                    if pt is not None:
                        grid.append(pt+normal*.12)
            if len(grid) > 2:
                radii = [.04+.52*sin(pi*i/(len(grid)-1)) for i in range(len(grid))]
                sweep(m.body,'Scar',('Skin','9B4931'),grid,radii,6,Y)
                sweep(m.body,'ScarLip',light,[p+.41*Z for p in grid],[v*.39 for v in radii],5,Y)


def limbs():
    c, a = m.body, m.armor
    for s in (-1,1):
        j = m.joint[s]
        elbow, wrist, hand, knee, ankle = [j[key] for key in ('Elbow','Wrist','Hand','Knee','Ankle')]
        d = (wrist-elbow).normalized()
        outer = V((s*.84,-.57,0))
        outer = (outer-d*outer.dot(d)).normalized()
        across = outer.cross(d)
        for i in (-1,1):
            wrappings(m.cloth,'ArmBinding',elbow.lerp(wrist,.14),elbow.lerp(wrist,.86),
                      13.22,9.48,3.67,i*1.34,red if i == 1 else ('Silk','8B2022'),pi/2-i*1.34*pi)
        band(a,'Cuff',red,wrist,d,8.3,4.72,14)
        band(a,'Lining',hide,elbow,d,11.92,3.73,14)
        band(a,'HideCuff',oak,elbow.lerp(wrist,.11),d,13.36,4.62,14)
        band(a,'CuffEdge',rim,elbow.lerp(wrist,.055),d,13.68,1.81,14)
        rows = []
        for f,r,w in [(0,16,0.7),(.12,14.5,6.33),(.59,12,4.52),(.91,10.88,4.46),(1,9.1,2.52)]:
            center = elbow.lerp(wrist,f) + outer*r
            rows.append([center+across*w*i-outer*abs(i)*1.42 for i in (-1,-.76,0,.76,1)])
        surface(a,'ArmShield',iron,rows,loop=False,depth=1.8,bevel=.31)
        for i in (0,4):
            strip(a,'ArmFillet',rim,[row[i]+outer*.96 for row in rows],1.24,across,depth=.86)
        for row in (rows[1],rows[-2]):
            stud(a,row[2]+outer*1.14,.98,rim)
        calf(ankle,knee,s)
        for z,r in [(-11,15),(-.3,13.2)]:
            band(a,'KneeLip',rim,knee+Z*z+X*s,Z,r,1.54,12,.17)
        plate = [[knee+V((i*w,-r+abs(i)*4,z+abs(i)*1.9))
                  for i in (-1,-.84,0,.84,1)] for w,r,z in [(14,15,-12),(13.4,16,-7),(12,14,.3)]]
        surface(a,'KneeCap',rim,plate,loop=False,depth=1.5,bevel=.38)
        for i in (1,3):
            stud(a,plate[1][i]-Y*.84,.86,iron)
        for i in range(4):
            p = ankle + V((2*s+(i-1.5)*5.32,-20.84+abs(i-1.5)*1.64,-13))
            loft(a,'ToeCap',('Metal','AD8054'),[(*p,2.81,4.58),(*(p+Z*3.42),2.7,4.36),
                 (*(p+Z*5.67+Y),2.29,3.63),(*(p+Z*7.14+Y*2),1.21,1.71)],8,.75,bevel=.31)
        for f,col in [(0,oak),(4,dark)]:
            pts = [ankle+V((2*s+11.71*sin(t*pi/12),-13+f,-12+8.32*cos(t*pi/12)+f*.51))
                   for t in range(-6,7)]
            strip(a,'Sandal',col,pts,4.14,Y,depth=1.6,bevel=.27)
        if s > 0:
            for i in range(4):
                p = hand + V((6.14-i*2.31,-5.64+3.61*i,-1.4-abs(i-1.5)))
                path = [p,p+V((3.2-i*.48,-1,-4)),p+V((5.4-i*1.32,-2.9,-9-1.6*sin(i))),
                        p+V((2-i*2.28,-6,-13.72+abs(i-1.3)*1.65)),p+V((-1.1-i*2.26,-7,-14.5+abs(i-1.4)*2))]
                sweep(c,'Finger',skin,path,[2.84,2.68,2.58,2.14,1.67],9,Y,soft=True)
                tip = path[-1]
                sweep(c,'Nail',('Skin','53522A'),[tip+X,tip-X*1.6-Y*.51,tip-X*4.23-Y+Z*1.6],
                      [1.67,1.4,.08],8,Y)
            p = hand + V((-3.61,-6,4))
            sweep(c,'Thumb',skin,[p,p+V((-5,-3,-2)),p+V((-8,-5,-6)),p+V((-8,-5,-10))],
                  [4,3.61,2.79,2.34],10,Y,soft=True)
            sweep(c,'Thumbnail',('Skin','53522A'),[p+V((-8,-5,-9)),p+V((-9,-5,-11)),
                  p+V((-8,-6,-14))],[2.2,1.52,.08],8,Y)
        else:
            axis = V((.13,-.66,-1)).normalized()
            front = axis.cross(X).normalized()
            for i in range(4):
                p = hand+axis*((i-1.5)*4.05)
                sweep(c,'Grasp',skin,[p-X*4,p-X*5+front*4,p-X*3+front*7.3,
                      p+X*2+front*7.5,p+X*5.32+front*4,p+X*4.65+front],
                      [2.57,2.68,2.62,2.54,2.26,1.81],9,axis,soft=True)
            sweep(c,'GraspThumb',skin,[hand+V((5,1,4)),hand+V((7.45,-3,4)),
                  hand+V((6.71,-6,1)),hand+V((3,-8,-1.15))],[3.4,3.83,3.1,2.46],10,Z,soft=True)


def sash():
    c = m.cloth
    for j,col in enumerate([fold,red,flash,red]):
        pts = [V((26.16*sin(a*pi/18),-21.2*cos(a*pi/18),
                  114+3.26*j+1.47*sin(a*pi/9+j))) for a in range(37)]
        strip(c,'SashPleat',col,pts,3.36 if j!=2 else 1.16,Z,depth=1.84,bevel=.36)
    for s in (-1,1):
        sweep(c,'SashLoop',red,[(1,-23,118),(3+5*s,-25,122),(3+9*s,-25,123),
              (3+10*s,-26,120),(3+7*s,-27,117),(3+2*s,-27,118)],
              [(2.8,2.2),(3.4,3),(3,2.7),(3,2.91),(2.68,2.52),(2,2)],9,Y,curve=True)
        pts = [V((3,-27,119)),V((3+4*s,-29,114)),V((4+s*8,-32,106)),
               V((5+s*11,-37,98)),V((6+s*11,-41,85-4*s)),V((7+s*9,-41,79-3*s))]
        strip(c,'BeltTail',red,pts,[6,9,8,9.2,10.6,.47],X,depth=1.35,bevel=.23)
        strip(c,'SilkCrease',fold,[p+X*s*2-Y*.82 for p in pts[:-1]],
              [.5,1.26,2.26,1.1,.29],X,depth=.32)
    for i, col in [(-1,fold),(0,red),(1,flash)]:
        sweep(c,'SilkKnot',col,[(4+i*2,-23,126),(1+i*2,-28,123),
              (1.2+i*2,-30,119),(3+i*2,-27,115)],[1.36,1.94,2.12,1.4],9)
    for s in (-1,1):
        path = [(1, -27, 117),(s*9,-25,121),(s*18,-19,122),(s*24,-11,120),(s*26,0,119)]
        strip(c,'SashCross',fold,path,[3,3.16,3.43,3.7,3],Z,depth=1.5)
    # Sample the folded banner at the same grid vertices as the cloth.
    grid = next(o for o in c.objects if o.name == 'SM_TornStandard').data.vertices
    def banner(u,t):
        x,z = (u+1)*8,t*10
        i,j = int(x),int(z)
        def interp(k):
            return grid[k*17+i].co.lerp(grid[k*17+i+1].co,x-i)
        return interp(j).lerp(interp(j+1),z-j)*100 - Y*.55
    for s in (-1,1):
        surface(c,'BannerSelvedge',('Silk','D9A26D'),
                [[banner(s*u,i/20) for u in (.87,.92,.98)] for i in range(1,20)],
                loop=False,depth=.19)
    logo = []
    for i in range(47):
        t = i/46
        a = .18+tau*1.24*t
        r = .68-.47*t
        w = (.095+.044*sin(12*t))*(1-.42*t)+.018*cos(i*2.7)
        logo.append([banner(.02+(r+f*w)*cos(a), .697-(r+f*w)*sin(a)*.245)
                    for f in (-1,0,1)])
    surface(c,'WhiteDragon',('Silk','F7DCAB'),logo,loop=False,depth=.23)
    strip(c,'DragonTail',('Silk','F7DCAB'),[banner(u,t)-Y*.21 for u,t in
          [(-.15,.65),(-.34,.72),(-.45,.82),(-.52,.9)]],[2.51,3.12,1.88,.1],X,depth=.31)


def harness():
    a = m.armor
    for s in (-1,1):
        pts = [(s*24*sin(t*pi/13),-20.3*cos(t*pi/13),139-t*.55) for t in range(14)]
        strip(a,'WaistRail',rim,pts,2.2,depth=1.78,bevel=.3)
        line = [V(p)+V((s*4.5,-1.64,-s*4.7)) for p in
                [(25,0,177),(26,-13,171),(21,-22,162),(13,-24,154),
                 (3,-21,145),(-9,-19,134),(-17,-14,126)]]
        strip(a,'Seam',oak,line,1.4,V((.69,0,-.73)),depth=1.4)
        for p in line[1:6]:
            stud(a,p-Y*.67,.71)
    for i in (-1,1):
        strip(a,'Buckle',gold,[(17+i*4,-25.63,157-i*4),(10+i*4,-26,150-i*4)],
              1.47,V((.707,0,-.707)),depth=1.47,bevel=.19)
    for x,z in [(17,157),(10,150)]:
        strip(a,'Buckle',gold,[(x-4,-26,z+4),(x+4,-26,z-4)],1.47,
              V((.707,0,.707)),depth=1.47,bevel=.19)


def finish():
    portrait.face()
    portrait.locks()
    skin_marks()
    limbs()
    sash()
    harness()
