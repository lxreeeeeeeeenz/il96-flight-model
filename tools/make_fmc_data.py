"""Fills il96_fmc.js with speeds from il96_aero.py. Usage: python make_fmc_data.py flight_model.cfg donor_wing_area_sqft output.js"""
import json, os, sys
import il96_aero as A
ADD = {0: 84, 1: 64, 5: 43, 10: 23, 20: 13}      # usual Boeing-style steps above VREF
def data(cfg, donor_area):
    m = A.model(*A.read(cfg)); T = range(120000, 251000, 10000); lb = lambda t: round(t / A.LB); sp = []
    for t in T:
        ref = 1.3 * A.vs(t, m[30]['clmax'])
        for l in m:
            v = 1.3 * A.vs(t, m[l]['clmax'])
            if l in ADD: v = max(v, ref + ADD[l])
            if m[l]['limit'] > 0: assert v <= m[l]['limit'] - 4, (t, l, v)
            sp.append([round(v), lb(t), l, 0])
    return dict(speeds=sp, mmo=.86, lrcMach=.80, wingLoading=round(donor_area / 4215.1, 4), weights=dict(operatingEmptyWeight=265437, maxZeroFuelWeight=346126, maxGrossWeight=551156),
        model=dict(wing_span=187, wing_area=4215.1, static_thrust=35274, inlet_area=31.8), limits={l: d['limit'] for l, d in m.items() if d['limit'] > 0},
        takeoff={f: [[lb(t), *A.takeoff(m, f, t)] for t in T] for f in (10, 20)}, minV1=100, minVr=105)
def write(cfg, donor_area, out):
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'il96_fmc.js'), encoding='utf-8').read(); assert s.count('/*DATA*/null') == 1
    open(out, 'w', encoding='utf-8', newline='\n').write(s.replace('/*DATA*/null', json.dumps(data(cfg, donor_area), separators=(',', ':'))))
if __name__ == '__main__': write(sys.argv[1], float(sys.argv[2]), sys.argv[3])
