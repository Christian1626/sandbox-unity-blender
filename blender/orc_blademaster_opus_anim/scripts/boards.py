"""Renders of the key poses, read back from the stored actions."""
import bpy, math, numpy as np
from pose import *
from shoot import shot
import actions, pose, follow
def use(name):
    o = ob(); a = bpy.data.actions[name]; o.animation_data.action = a; o.animation_data.action_slot = a.slots[0]; sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, actions.ACT[name][0]
def frame(f): bpy.context.scene.frame_set(int(f)); upd()
def stills(name, out, views=((0,'face'),(-90,'profil')), size=(420,420), samples=8, only=None):
    use(name); tall = 'Heavy' in name or 'Combo' in name
    for f, lab, _ in actions.ACT[name][1]:
        if only is not None and f not in only: continue
        frame(f); r = delta('root')[:3,3]
        for az, v in views: shot(f'{out}{actions.FILES[name]}_{f:02d}_{v}.png', az, (r[0], r[1], 1.72 if tall else 1.30), 4.5 if tall else 3.9, size, samples=samples)
def fit(name, az=-35, el=6):
    """Centre and height of the square picture that holds the character and the sabre over the whole action."""
    a, e = math.radians(az), math.radians(el); v = np.array((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); x = np.array((math.cos(a), math.sin(a), 0)); y = np.cross(v, x); lo, hi = [], []
    for f in range(actions.ACT[name][0]+1):
        frame(f)
        for P, pad in ((np.array([p for b in pose.ob().pose.bones if b.bone.use_deform for p in (b.head, b.tail)]), .14), (follow.posed('WP_Sabre'), .03)): Q = np.c_[P@x, P@y]; lo.append(Q.min(0)-pad); hi.append(Q.max(0)+pad)
    lo, hi = np.min(lo, 0), np.max(hi, 0); m = (lo+hi)/2; return tuple(x*m[0]+y*m[1]), float((hi-lo).max())*1.04
def movie(name, out, frames=None, size=(720,720), samples=12):
    """Every frame, one fixed three-quarter camera per action."""
    use(name); c, h = fit(name)
    for f in frames if frames is not None else range(actions.ACT[name][0]+(0 if name in ('AN_Orc_Walk','AN_Orc_Run') else 1)): frame(f); shot(f'{out}{actions.FILES[name]}_{f:02d}.png', -35, c, h, size, el=6, samples=samples)
