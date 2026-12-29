"""IL-96-300 flap and speed targets for MSFS 2024.

Reads two numbers (flap lift coefficient, clean CLmax) from a flight_model.cfg on your own PC; no simulator data is stored here.
Usage: python il96_aero.py path/to/flight_model.cfg
SDK formula: flap lift = lift_coef_flaps * sum(lift_scalar * angle in radians), over flaps and slats.
"""
import json, math, re, sys
S, RHO, G, KT, LB = 391.6, 1.225, 9.80665, 0.514444, 0.45359237
MTOW, MLW, VAPP = 250000, 175000, 140       # kg, kg, kt
SLAT_LIFT = 0.5                             # assumption: slats add about 0.28 to CLmax
TAKEOFF_CLMAX = 2.0                         # assumption: 25/25 setting
# lever label: (flap deg, slat deg, limit KIAS). Levers 20 and 25 are both the real 25/25 setting.
LEVERS = {0: (0, 0, -1), 1: (2, 3, 275), 5: (3, 25, 264), 10: (10, 25, 243), 20: (25, 25, 210), 25: (25, 25, 210), 30: (40, 25, 189)}

def vs(kg, cl): return math.sqrt(2 * kg * G / (RHO * S * cl)) / KT
def cl_at(kg, kt): return 2 * kg * G / (RHO * S * (kt * KT) ** 2)

def read(path):
    t = open(path, encoding='utf-8-sig', errors='replace').read()
    k = float(re.search(r'^lift_coef_flaps\s*=\s*([\d.]+)', t, re.M)[1])
    tab = re.search(r'^lift_coef_aoa_table\s*=\s*([^;\n]+)', t, re.M)[1]
    return k, max(float(p.split(':')[1]) for p in tab.split(','))

def model(k, clean):
    land = cl_at(MLW, VAPP / 1.3); r = math.radians; slat = SLAT_LIFT * r(25)
    s40 = ((land - clean) / k - slat) / r(40); s25 = ((TAKEOFF_CLMAX - clean) / k - slat) / r(25)
    scal = {0: 0, 2: 1, 3: 1, 10: 1, 25: round(s25, 3), 40: round(s40, 3)}
    out = {}
    for lev, (f, s, lim) in LEVERS.items():
        out[lev] = dict(flap=f, slat=s, limit=lim, flap_lift=scal[f], slat_lift=SLAT_LIFT if s else 0, clmax=clean + k * (scal[f] * r(f) + SLAT_LIFT * r(s)))
    return out

def takeoff(m, lever, kg):
    v = vs(kg, m[lever]['clmax']); vr = 1.10 * v
    return round(vr - 4), round(vr), round(1.2 * v)

if __name__ == '__main__':
    m = model(*read(sys.argv[1]))
    for l, d in m.items(): print(f"lever {l:2}: flap {d['flap']:2} slat {d['slat']:2} limit {d['limit']:3} CLmax {d['clmax']:.3f}  Vs at 175 t {vs(MLW, d['clmax']):.0f} kt, at 240 t {vs(240000, d['clmax']):.0f} kt")
    print('Vref lever 30 by tonnes:', {t: round(1.3 * vs(t * 1000, m[30]['clmax'])) for t in range(130, 191, 10)}, '175 t:', round(1.3 * vs(MLW, m[30]['clmax'])))
    print('V1/VR/V2 lever 20 by tonnes:', {t: takeoff(m, 20, t * 1000) for t in range(150, 251, 20)})
    c = [d['clmax'] for d in m.values()]; assert all(b >= a - 1e-9 for a, b in zip(c, c[1:])), 'lift must not drop as flaps extend'
    for l, d in m.items(): assert d['limit'] < 0 or d['limit'] > 1.2 * vs(MTOW, d['clmax']), f'lever {l}: limit too close to stall'
