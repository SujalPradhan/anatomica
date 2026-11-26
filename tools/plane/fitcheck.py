import sys
import os
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuselage import A, B, E, fk, fz, XN
import reg


def report(ids, limit=0.985):
    for p in reg.PARTS:
        if not p['mesh'] or p['id'] not in ids:
            continue
        worst = 0.0
        at = None
        for v in p['obj'].data.vertices:
            s = XN - v.co.x
            k = fk(s)
            if k <= 0.05 or s < 0 or s > 37.6:
                continue
            val = (abs(v.co.y) / (A * k)) ** E + (abs(v.co.z - fz(s)) / (B * k)) ** E
            if val > worst:
                worst = val
                at = (round(s, 2), round(v.co.y, 2), round(v.co.z, 2))
        flag = 'OUT' if worst > limit else 'ok'
        print('FIT', flag, p['id'], round(worst, 3), at)
