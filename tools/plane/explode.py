SEC_DX = {'nose': 5.5, 'forward': 2.8, 'centre': 0.0, 'aft': -3.3, 'tail-cone': -4.6}
WING_DY = 5.0
ENG_DY = 7.5
ENG_DZ = -4.5
ENG_U = {
    'engine-inlet': (0.72, 5.2), 'fan-spinner': (0.65, None), 'fan': (1.1, None), 'low-pressure-compressor': (1.46, None),
    'high-pressure-compressor': (2.0, None), 'combustor': (2.5, None), 'high-pressure-turbine': (2.8, None),
    'low-pressure-turbine': (3.2, None), 'exhaust-nozzle': (3.67, None), 'exhaust-plug': (4.0, None),
    'engine-shaft': (2.2, 0.0), 'fan-cowl': (1.35, 1.0), 'thrust-reverser-cowl': (2.65, -2.0), 'core-cowl': (2.55, -0.8),
}
ENG_SPREAD = 2.3


def engine(base, sy):
    u, fixed = ENG_U[base]
    dx = fixed if fixed is not None else -(u - 2.2) * ENG_SPREAD
    dy = ENG_DY * sy
    dz = ENG_DZ
    if base in ('fan-cowl', 'thrust-reverser-cowl'):
        dy += 3.2 * sy
    if base == 'core-cowl':
        dz -= 2.4
    return (dx, dy, dz)


def table(base, sy):
    s = sy
    t = {
        'radome': (8.0, 0, 0),
        'nose-fuselage-skin-upper': (SEC_DX['nose'], 0, 9.0), 'nose-fuselage-skin-lower': (SEC_DX['nose'], 0, -3.0),
        'forward-fuselage-skin-upper': (SEC_DX['forward'], 0, 9.0), 'forward-fuselage-skin-lower': (SEC_DX['forward'], 0, -3.0),
        'centre-fuselage-skin-upper': (0, 0, 9.0), 'centre-fuselage-skin-lower': (0, 0, -3.0),
        'aft-fuselage-skin-upper': (SEC_DX['aft'], 0, 9.0), 'aft-fuselage-skin-lower': (SEC_DX['aft'], 0, -3.0),
        'tail-cone-fuselage-skin-upper': (SEC_DX['tail-cone'], 0, 7.0), 'tail-cone-fuselage-skin-lower': (SEC_DX['tail-cone'], 0, -3.0),
        'wing-to-body-fairing': (0, 0, -3.6),
        'cabin-windows': (0, 3.5 * s, 9.5),
        'fuselage-barrel-nose': (SEC_DX['nose'], 0, 0), 'fuselage-barrel-forward': (SEC_DX['forward'], 0, 0),
        'fuselage-barrel-centre': (0, 0, 0), 'fuselage-barrel-aft': (SEC_DX['aft'], 0, 0),
        'fuselage-barrel-tail-cone': (SEC_DX['tail-cone'], 0, 0),
        'fuselage-frame-1': (6.65, 0, 0), 'fuselage-frame-2': (0.4, 0, 0),
        'fuselage-frame-3': (-5.65, 0, 0), 'fuselage-frame-4': (-8.95, 0, 0),
        'stringers-upper': (0, 0, 1.2), 'stringers-lower': (0, 0, -1.2),
        'passenger-floor-beams': (0, 0, 0), 'cargo-floor-beams': (0, 0, -1.0), 'cabin-floor-panels': (0, 0, 0), 'seat-tracks': (0, 0, 2.4),
        'keel-beam': (0, 0, -0.6),
        'forward-pressure-bulkhead': (7.4, 0, 0), 'aft-pressure-bulkhead': (-5.4, 0, 0),
        'centre-wing-box': (0, 0, 0),
        'front-spar': (1.4, WING_DY * s, 0), 'rear-spar': (-1.4, WING_DY * s, 0), 'wing-ribs': (0, WING_DY * s, 0),
        'wing-skin-upper': (0, WING_DY * s, 4.4), 'wing-skin-lower': (0, WING_DY * s, -3.0),
        'slat-1': (4.0, (WING_DY + 1.2) * s, 0.6), 'slat-2': (4.0, (WING_DY + 1.6) * s, 0.6),
        'inboard-flap': (-4.0, (WING_DY + 1.0) * s, -1.6), 'outboard-flap': (-4.0, (WING_DY + 1.6) * s, -1.6),
        'aileron': (-4.0, (WING_DY + 2.5) * s, -0.8),
        'spoiler-1': (-0.8, (WING_DY + 0.8) * s, 7.0), 'spoiler-2': (-0.8, (WING_DY + 1.4) * s, 7.0), 'spoiler-3': (-0.8, (WING_DY + 2.4) * s, 7.0),
        'winglet': (0, (WING_DY + 2.2) * s, 1.6),
        'vertical-stabiliser': (-9.0, 0, 4.0), 'rudder': (-12.0, 0, 4.0),
        'horizontal-stabiliser': (-9.5, 2.5 * s, 1.5), 'elevator': (-12.5, 3.0 * s, 1.5),
        'pylon': (0, (ENG_DY - 1.0) * s, -3.4),
        'apu': (-4.0, 0, 2.8),
        'main-gear-strut': (0, 0, -7.5), 'main-wheel-inboard': (0, -1.6 * s, -9.0), 'main-wheel-outboard': (0, 1.6 * s, -9.0),
        'main-gear-door': (0, 2.4 * s, -4.8),
        'nose-gear-strut': (0, 0, -7.5), 'nose-wheel': (0, 1.6 * s, -8.8), 'nose-gear-door': (0, 2.6 * s, -4.6),
        'passenger-seats-forward': (0, 0, 4.8), 'passenger-seats-aft': (0, 0, 4.8),
        'overhead-bins': (0, 0, 6.2),
        'forward-galley': (0, 0, 4.8), 'aft-galley': (0, 0, 4.8), 'forward-lavatory': (0, 0, 4.8), 'aft-lavatory': (0, 0, 4.8),
        'forward-passenger-door': (0, 5.0 * s, 3.0), 'aft-passenger-door': (0, 5.0 * s, 3.0), 'overwing-exit': (0, 5.0 * s, 5.0),
        'cockpit-windshield': (SEC_DX['nose'], 3.0 * s, 11.0), 'cockpit-side-window': (SEC_DX['nose'], 4.6 * s, 4.0),
        'instrument-panel': (SEC_DX['nose'] + 1.5, 0, 4.8), 'overhead-panel': (SEC_DX['nose'], 0, 7.0),
        'centre-pedestal': (SEC_DX['nose'], 0, 4.8), 'captain-seat': (SEC_DX['nose'], 0, 4.8), 'first-officer-seat': (SEC_DX['nose'], 0, 4.8),
        'control-yoke': (SEC_DX['nose'], 0, 4.8),
        'wing-fuel-tank': (0, WING_DY * s, 1.8), 'centre-fuel-tank': (0, 0, 2.2),
        'avionics-bay': (SEC_DX['nose'], 0, -5.2),
        'forward-cargo-hold': (SEC_DX['forward'], 0, -5.2), 'aft-cargo-hold': (SEC_DX['aft'], 0, -5.2),
        'forward-cargo-door': (SEC_DX['forward'], -4.0, -4.5), 'aft-cargo-door': (SEC_DX['aft'], -4.0, -4.5),
        'fuselage-hydraulic-lines': (0, 3.8 * s, -0.5), 'fuselage-wiring-loom': (0, 3.2 * s, 2.0),
        'left-wing-box': (0, WING_DY, 0), 'right-wing-box': (0, -WING_DY, 0),
        'left-engine': (0, ENG_DY, ENG_DZ), 'right-engine': (0, -ENG_DY, ENG_DZ),
        'main-landing-gear': (0, 0, -7.5), 'nose-landing-gear': (0, 0, -7.5),
    }
    if base in ENG_U:
        return engine(base, s)
    return t[base]


def explode_for(pid):
    if pid.startswith('left-'):
        base, sy = pid[5:], 1
    elif pid.startswith('right-'):
        base, sy = pid[6:], -1
    else:
        base, sy = pid, 1
    if pid in ('left-wing-box', 'right-wing-box', 'left-engine', 'right-engine'):
        base, sy = pid, 1
    dx, dy, dz = table(base, sy)
    return dx, dy, dz
