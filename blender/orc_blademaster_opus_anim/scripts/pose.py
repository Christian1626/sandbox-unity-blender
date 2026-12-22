"""Posing helpers. Angles in degrees, in character axes relative to the parent bone:
rx > 0 leans forwards, ry > 0 leans to its left, rz > 0 turns to its left. Positions in armature space (metres)."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from lib import unit
from rig import A, M, ARM, SH, EL, WR, ANK, BALL, HIP
import body

B0 = unit(np.array(body.BLADE, float)); E0 = A(0,0,-1); E0 = unit(E0-(E0@B0)*B0)            # sabre at rest: direction, cutting edge
G0 = A(-.700,.168,1.000)                                                                    # centre of the grip
HEEL = A(.428,.012,0)-A(math.sin(math.radians(20)),-math.cos(math.radians(20)),0)*.150
rad = math.radians

def ob(): return bpy.data.objects[ARM]
def upd(): bpy.context.view_layer.update()
def R3(ax, deg): return np.array(Matrix.Rotation(rad(deg), 3, ax))
def eul(rx=0, ry=0, rz=0): return R3('Z', rz)@R3('X', rx)@R3('Y', ry)
def axang(ax, deg): return np.array(Matrix.Rotation(rad(deg), 3, Vector(ax)))
def frame(a, b): a = unit(np.asarray(a, float)); c = unit(np.cross(a, b)); return np.stack([a, np.cross(c, a), c], 1)
def m4(R, t): m = np.eye(4); m[:3,:3] = R; m[:3,3] = t; return m
def rest(n): return np.array(ob().data.bones[n].matrix_local)
def now(n): return np.array(ob().pose.bones[n].matrix)
def delta(n): return now(n)@np.linalg.inv(rest(n))                                          # motion of a bone relative to the rest pose

def reset():
    for b in ob().pose.bones: b.matrix_basis = Matrix()
    upd()
def rot(n, rx=0, ry=0, rz=0, loc=None):
    r = rest(n)[:3,:3]; b = r.T@eul(rx, ry, rz)@r; pb = ob().pose.bones[n]; t = r.T@np.asarray(loc if loc is not None else (0,0,0), float)
    pb.matrix_basis = Matrix(m4(b, t).tolist())
REC = {}                                                                                     # last root and foot parameters, read by curves.py
def root(x=0, y=0, z=0, yaw=0):
    REC['root'] = (x, y, z, yaw)
    pb = ob().pose.bones['root']; r = rest('root')[:3,:3]; pb.location = r.T@A(x,y,z)
    pb.rotation_euler = (0,0,rad(yaw))                                                       # local Z of root is up: continuous yaw beyond 180
def put(n, X):
    """Give a bone the armature-space motion X (4x4) relative to rest."""
    ob().pose.bones[n].matrix = Matrix((X@rest(n)).tolist()); upd()

def foot(s, x, y, yaw, pitch=0, z=0, knee=0., bank=0.):
    """x, y: ankle above the ground when flat. pitch > 0: on the heel, toes up; pitch < 0: heel up, claws flat."""
    REC[s] = (x, y, yaw, pitch, z, knee)
    m = A(1,1,1) if s == 'L' else M; y0 = 20 if s == 'L' else -20; Q = R3('Z', yaw-y0); a = ANK*m; f = Q@(A(math.sin(rad(20)),-math.cos(rad(20)),0)*m); lat = np.cross(f, A(0,0,1)); lat = -unit(lat)
    F = m4(Q, A(x,y,ANK[2])-Q@a)
    piv = (HEEL if pitch > 0 else BALL)*m; piv = (F@np.r_[piv,1])[:3]
    up = np.cross(lat, f)[2] > 0; P = axang(lat, pitch if up else -pitch)                    # rotation about the lateral axis, positive lifts the claws
    if ((P@f)[2] > 0) != (pitch > 0): P = P.T
    X = m4(np.eye(3), A(0,0,z))@m4(P, piv-P@piv)@F; put(f'CTRL_{s}_foot', X)
    r = rest(f'{s}_toe')[:3,:3]; f0 = A(math.sin(rad(20)),-math.cos(rad(20)),0)*m; T = Q.T@P.T@Q if pitch < 0 else np.eye(3); ob().pose.bones[f'{s}_toe'].matrix_basis = Matrix(m4(r.T@T@r, (0,0,0)).tolist())
    ank = (X@np.r_[a,1])[:3]; h = (delta('pelvis')@np.r_[HIP*m,1])[:3]; pf = delta('pelvis')[:3,:3]@A(0,-1,0); pf[2] = 0
    d = unit(unit(f)+.6*unit(pf)); d = R3('Z', knee if s == 'L' else -knee)@d; c = (h+ank)/2+d*1.1; k = rest(f'CTRL_{s}_knee'); X = np.eye(4); X[:3,3] = c-k[:3,3]; put(f'CTRL_{s}_knee', X)

LOG = {}
def twist_of(R, ax):
    """Signed angle of the rotation R around the axis ax (degrees)."""
    q = Matrix(np.asarray(R).tolist()).to_quaternion(); w = 2*math.atan2(np.array((q.x,q.y,q.z))@ax, q.w); return math.degrees((w+math.pi)%(2*math.pi)-math.pi)
PREV = {}                                                                                    # forearm and shoulder twist of the previous key: keeps the arm on one side of the half turn
def solve(s, S, C, wrist, elbow, Rh=None, hand=None):
    """Two-bone solve. Rh: hand motion relative to rest (3x3); the elbow swivel shares the twist between shoulder, forearm and wrist within human limits."""
    m = A(1,1,1) if s == 'L' else M; sh, el, wr = SH*m, EL*m, WR*m
    a, b = np.linalg.norm(el-sh), np.linalg.norm(wr-el); v = np.asarray(wrist, float)-S; d = np.linalg.norm(v); over = max(0, d-(a+b)*.985); d = min(d, (a+b)*.985); d = max(d, abs(a-b)+.10); u = unit(v)
    p = np.asarray(elbow, float); p0 = unit(p-(p@u)*u); c = (a*a+d*d-b*b)/(2*a*d); H = S+u*d; n0 = np.cross(el-sh, wr-el); best = None; h0 = unit(el-sh); fu, fl = frame(el-sh, n0).T, frame(wr-el, n0).T
    for off in range(-180, 180, 10):
        p = axang(u, off)@p0; E = S+u*a*c+p*a*math.sqrt(max(0, 1-c*c)); n = np.cross(E-S, H-E); Ru = frame(E-S, n)@fu; Rl = frame(H-E, n)@fl; ax = unit(H-E)
        R_ = Rh if Rh is not None else Rl@(eul(*hand) if hand else np.eye(3)); w = twist_of(R_@Rl.T, ax); hu = twist_of(C.T@Ru, h0)*(1 if s == 'R' else -1)
        wb = math.degrees(math.acos(np.clip(unit(R_@(wr-el))@ax, -1, 1))); k = max(0, abs(hu)-65)/10+max(0, abs(w)-75)/18+max(0, wb-35)/12+abs(off)/250+over*12
        if s in PREV: k += max(0, abs(w-PREV[s][0])-80)/25+max(0, abs(hu-PREV[s][1])-70)/25+(abs(w-PREV[s][0])+abs(hu-PREV[s][1]))/150
        if best is None or k < best[0]: best = (k, E, Ru, Rl, ax, R_, w, hu, H, over, wb)
    return best
def arm(s, wrist, elbow, Rh=None, hand=None, roll=.55, tag=''):
    """Writes the solved arm to the FK bones. elbow: direction the elbow points to."""
    m = A(1,1,1) if s == 'L' else M; sh, el, wr = SH*m, EL*m, WR*m; upd(); D = delta(f'{s}_clavicle'); S = (D@np.r_[sh,1])[:3]
    _, E, Ru, Rl, ax, Rh, w, hu, H, over, wb = solve(s, S, D[:3,:3], wrist, elbow, Rh, hand); Rl = axang(ax, w*roll)@Rl
    if s == 'R': PREV[s] = (w, hu)
    put(f'{s}_arm_upper', m4(Ru, S-Ru@sh)); put(f'{s}_arm_lower', m4(Rl, E-Rl@el)); put(f'{s}_hand', m4(Rh, H-Rh@wr))
    LOG[tag+s] = dict(short_cm=float(round(over*100, 1)), wrist_bend=round(wb), roll=round(w), shoulder=round(hu))
def sabre(grip, blade, edge, elbow, tag='', slack=15):
    """Right arm from the sabre: centre of the grip, blade direction, direction of the cutting edge. The blade may turn by up to slack degrees to spare the wrist."""
    upd(); D = delta('R_clavicle'); S = (D@np.r_[SH*M,1])[:3]; R0 = frame(blade, edge)@frame(B0, E0).T; g = np.asarray(grip, float); bl = unit(np.asarray(blade, float)); X = frame(blade, edge)
    turn = lambda v: X@axang((1,0,0), v[0])@axang((0,1,0), v[1])@axang((0,0,1), v[2])@X.T@R0
    cost = lambda v: solve('R', S, D[:3,:3], g-turn(v)@(G0-WR*M), elbow, turn(v))[0]+np.linalg.norm(np.asarray(v)*(.5,1,1))/60; v = [0,0,0]; k = cost(v)
    for st in ((slack, slack/2, slack/4) if slack else ()):
        for i in (0,1,2):
            for sg in (-1, 1):
                q = list(v); q[i] += sg*st
                if abs(q[i]) > slack*(1.5 if i == 0 else 1)+.1: continue
                c = cost(q)
                if c < k: k, v = c, q
    Rh = turn(v); arm('R', g-Rh@(G0-WR*M), elbow, Rh, tag=tag); LOG[tag+'R']['turned'] = [round(x) for x in v]
def curl(a, thumb=None):
    for n in ('index','middle','ring','little','thumb'):
        t = a if n != 'thumb' else (a*.4 if thumb is None else thumb)
        for k, f in (('01', 1), ('02', 1.1)): ob().pose.bones[f'L_{n}_{k}'].matrix_basis = Matrix.Rotation(-rad(t*f), 4, 'X')
