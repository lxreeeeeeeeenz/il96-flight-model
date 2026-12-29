// IL-96-300 numbers for the 747-8 FMC and displays. Loads BEFORE the display's own script and changes the
// data just before the display starts. It contains none of the simulator's code. Simulator use only.
(function () {
    const D = /*DATA*/null;
    const start = window.registerInstrument;
    const read = window.SimVar && SimVar.GetSimVarValue;       // the display swaps this for its own version later
    const match = (get) => { try { return /IL-?96/i.test(get('TITLE', 'string') + ' ' + get('ATC MODEL', 'string')); } catch (e) { return false; } };
    const isIL96 = () => match((n, u) => read.call(SimVar, n, u)) || match((n, u) => SimVar.GetSimVarValue(n, u));
    const has = (f) => { try { f(); return true; } catch (e) { return false; } };
    function apply() {
        const done = [];
        const part = (name, needed, change) => { if (has(needed)) { change(); done.push(name); } };
        part('speeds', () => B748SpeedData.flap_maneuver_speeds.get, () => {
            B748SpeedData.flap_maneuver_speeds = new LerpLookupTable(D.speeds);
            B748SpeedData.holding_speeds = new LerpLookupTable(D.speeds);
            B748SpeedData.mmo = D.mmo;
        });
        part('weights', () => B748PerformanceMath.prototype.getAircraftFlightModel.call, () => {
            const P = B748PerformanceMath.prototype, model = P.getAircraftFlightModel;
            for (const k in D.weights) Object.defineProperty(P, k, { configurable: true, get: () => D.weights[k] });
            P.getAircraftFlightModel = function () { return Object.assign(model.call(this), D.model); };
        });
        part('cruise', () => B748EngineData.prototype.getOptimumAltitude.call, () => {
            const E = B748EngineData.prototype;                 // look up the weight that gives the same wing loading
            for (const k of ['getOptimumAltitude', 'getMaximumAltitude', 'getLongRangeCruiseMach']) {
                const old = E[k];
                E[k] = function (lb, ...rest) { const v = old.call(this, lb * D.wingLoading, ...rest); return k === 'getLongRangeCruiseMach' ? Math.min(v, D.lrcMach) : v; };
            }
        });
        part('flap limits', () => FlapComputer.prototype.updateFlapPosition.call, () => {
            const Old = FlapComputer;
            FlapComputer = class extends Old {
                constructor(bus, c) { super(bus, Object.assign({}, c, { flap_positions: c.flap_positions.map((p) => Object.assign({}, p, { speedLimit: D.limits[p.label] || p.speedLimit })) })); }
            };
        });
        part('take-off', () => B748VSpeedData.prototype.getVSpeed.call, () => {
            for (const f of [10, 20]) {
                const n = 'MAX_TO_DRY_FLAPS_' + f;
                B748VSpeedData[n + '_VSPEEDS_TABLE'] = new LerpVectorLookupTable(D.takeoff[f].map((r) => [VecNMath.create(3, r[1], r[2], r[3]), r[0]]));
                B748VSpeedData[n + '_V1MCG_TABLE'] = new LerpLookupTable([[D.minV1, 0, 0]]);
                B748VSpeedData[n + '_MINIMUM_VR'] = new LerpLookupTable([[D.minVr, 0, 0]]);
                B748VSpeedData[n + '_MINIMUM_V2'] = new LerpLookupTable([[D.minVr, 0, 0]]);
            }
        });
        console.log('IL-96 display data: ' + done.join(', '));
        return done;
    }
    window.registerInstrument = function (name, cls) {
        try { if (isIL96()) window.IL96_APPLIED = apply(); } catch (e) { console.error('IL-96 display data failed: ' + e); }
        start(name, cls);
    };
})();
