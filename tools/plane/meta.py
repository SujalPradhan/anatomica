BARREL = 'A barrel is one cylindrical section of the fuselage structure, built from frames and stringers under the skin.'
BARREL_F = ['Barrel sections are joined end to end to form the complete fuselage.',
            'The fuselage is pressurised in flight so passengers can breathe comfortably at altitude.']

M = {
    'fuselage-barrel-nose': (BARREL + ' This forward-most barrel houses the flight deck and, behind the radome, the weather radar.', BARREL_F),
    'fuselage-barrel-forward': (BARREL + ' The forward barrel holds the front of the cabin and the forward cargo hold.', BARREL_F),
    'fuselage-barrel-centre': (BARREL + ' The centre barrel sits over the wing box and carries the wing and main landing gear loads.', BARREL_F),
    'fuselage-barrel-aft': (BARREL + ' The aft barrel holds the rear cabin and aft cargo hold.', BARREL_F),
    'fuselage-barrel-tail-cone': ('The tapering rear section of the fuselage. It supports the tail surfaces and houses the auxiliary power unit.',
                                  ['The tail cone is usually outside the pressurised cabin.']),
    'fuselage-frame': ('Frames are ring-shaped ribs that hold the fuselage cross-section round and pass loads into the skin.',
                       ['Frames run around the fuselage; stringers run along it.']),
    'stringers': ('Stringers are long thin stiffeners that run along the fuselage under the skin. They stop the skin buckling and carry bending loads.',
                  ['Stringers and frames together form a light, strong grid under the skin.']),
    'passenger-floor-beams': ('Cross beams that support the cabin floor and tie the two sides of the fuselage together.', []),
    'cargo-floor-beams': ('Beams that support the floor of the cargo holds below the passenger cabin.', []),
    'cabin-floor-panels': ('Floor panels laid over the floor beams to carry passengers, seats and galleys.', []),
    'seat-tracks': ('Rails set into the cabin floor that the seats lock into, so the seat layout can be changed.', []),
    'keel-beam': ('A strong beam along the underside of the fuselage that carries bending loads past the large cut-outs for the wing box and landing gear.', []),
    'forward-pressure-bulkhead': ('A wall at the front of the pressurised cabin that seals the fuselage. The weather radar sits ahead of it.', []),
    'aft-pressure-bulkhead': ('A domed wall at the rear of the pressurised cabin that separates it from the unpressurised tail cone.',
                              ['A dome shape carries pressure loads efficiently.']),
    'wing-box': ('The wing box is the main load-carrying structure of the wing: the front and rear spars, the ribs between them and the skins above and below.',
                 ['The space inside the wing box is used for fuel.']),
    'front-spar': ('A spar is a main beam running along the wing. The front spar forms the forward wall of the wing box and carries bending and shear loads.',
                   ['Spars carry most of the bending load of the wing.']),
    'rear-spar': ('The rear spar forms the back wall of the wing box and is where flaps and other trailing-edge surfaces attach.',
                  ['Spars carry most of the bending load of the wing.']),
    'wing-ribs': ('Ribs run front to back inside the wing. They hold the airfoil shape and pass loads from the skin into the spars.',
                  ['Ribs also divide the wing into separate fuel compartments.']),
    'centre-wing-box': ('The central box where the left and right wings join each other and the fuselage.',
                        ['In many airliners it also holds a centre fuel tank.']),
    'radome': ('The nose cone that protects the weather radar. It is made of material that radar signals can pass through.',
               ['Radomes are made from non-metallic composite materials.']),
    'nose-skin': ('Outer skin of the nose section around the flight deck, split into upper and lower panels.', []),
    'fuselage-skin': ('Skin panels form the outer surface of the fuselage and carry pressure loads. They are fastened to the frames and stringers beneath.',
                      ['The skin is the outermost layer of the aircraft body.']),
    'tail-cone-skin': ('Outer skin of the tapering tail cone, which closes the rear of the fuselage, split into upper and lower panels.', []),
    'wing-skin-upper': ('The upper skin of the wing is the top surface of the airfoil and forms the upper wall of the wing box.',
                        ['In flight the upper skin is mainly in compression and the lower skin in tension.']),
    'wing-skin-lower': ('The lower skin of the wing is the underside of the airfoil and forms the lower wall of the wing box.',
                        ['In flight the upper skin is mainly in compression and the lower skin in tension.']),
    'wing-to-body-fairing': ('A smooth fairing that covers the join between wing and fuselage to reduce drag.', []),
    'cabin-windows': ('Passenger windows set into the fuselage skin.',
                      ['Windows have rounded corners because sharp corners concentrate stress in a pressurised skin.']),
    'slat': ('Slats are movable surfaces on the leading edge of the wing. They extend forward and down at low speed to increase lift.',
             ['Slats are used for take-off and landing.']),
    'inboard-flap': ('Flaps extend backwards and down from the trailing edge to increase wing area and curvature, giving more lift at low speed.',
                     ['Flaps are extended for take-off and landing and retracted for cruise.']),
    'outboard-flap': ('Flaps extend backwards and down from the trailing edge to increase wing area and curvature, giving more lift at low speed.',
                      ['Flaps are extended for take-off and landing and retracted for cruise.']),
    'aileron': ('Ailerons sit on the outer trailing edge of each wing and move in opposite directions to roll the aircraft.',
                ['When one aileron goes up the other goes down.']),
    'spoiler': ('Spoilers hinge up from the upper surface of the wing to reduce lift and increase drag.',
                ['They act as airbrakes in flight and dump lift after landing.', 'Some spoilers also help with roll control.']),
    'winglet': ('The winglet at the wingtip reduces the strength of the wingtip vortex, which lowers induced drag.',
                ['Winglets can improve fuel efficiency.']),
    'vertical-stabiliser': ('The vertical stabiliser, or fin, keeps the nose pointing into the airflow and gives stability in yaw.', []),
    'rudder': ('The rudder is the hinged rear part of the fin. It yaws the nose left or right.',
               ['It is used to counter the yaw if one engine fails and in crosswind landings.']),
    'horizontal-stabiliser': ('The horizontal stabiliser provides stability in pitch and balances the aircraft.',
                              ['On airliners its angle can be adjusted to trim the aircraft.']),
    'elevator': ('Elevators are hinged to the back of the horizontal stabiliser and control pitch, the nose-up or nose-down angle.', []),
    'engine': ('A high-bypass turbofan engine hung under the wing. Air is drawn in by the fan, part is compressed and burned in the core, and the rest bypasses the core.',
               ['The fan produces most of the thrust in a high-bypass turbofan.']),
    'engine-inlet': ('The inlet guides smooth air into the fan. Its rounded lip lets it cope with air arriving at different angles.',
                     ['Hot air can be fed to the lip to prevent ice build-up.']),
    'fan-cowl': ('Panels around the fan casing that form the smooth outer surface of the nacelle. They open for maintenance.', []),
    'thrust-reverser-cowl': ('The rear part of the nacelle. After landing it can redirect fan air forwards to help slow the aircraft.',
                             ['Thrust reversers work alongside the wheel brakes.']),
    'core-cowl': ('The inner fairing around the engine core. Bypass air flows between it and the nacelle.', []),
    'fan-spinner': ('The cone at the centre of the fan that guides air smoothly into the blades.', []),
    'fan': ('The fan is the large rotor at the front of the engine. It accelerates a large volume of air, most of which bypasses the core.',
            ['The fan is driven by the low-pressure turbine through a shaft.', 'Modern fan blades are made of titanium or carbon-fibre composite.']),
    'low-pressure-compressor': ('Also called the booster. It raises the pressure of the air that enters the core before it reaches the high-pressure compressor.',
                                ['It turns on the same shaft as the fan.']),
    'high-pressure-compressor': ('Alternating rows of rotating and fixed blades squeeze the air to many times atmospheric pressure before combustion.',
                                 ['It is driven by the high-pressure turbine.']),
    'combustor': ('Compressed air mixes with fuel and burns continuously here, producing the hot gas that drives the turbines.', []),
    'high-pressure-turbine': ('Hot gas from the combustor spins this turbine, which drives the high-pressure compressor.', []),
    'low-pressure-turbine': ('Gas leaving the high-pressure turbine spins this larger turbine, which drives the fan and low-pressure compressor.',
                             ['It is connected to the fan by the low-pressure shaft.']),
    'engine-shaft': ('The low-pressure shaft links the low-pressure turbine at the rear to the fan at the front. It runs through the centre of the engine.',
                     ['A turbofan has concentric shafts that turn at different speeds.']),
    'exhaust-nozzle': ('The core nozzle directs the hot exhaust gas rearwards.', []),
    'exhaust-plug': ('The cone in the middle of the exhaust shapes the flow of hot gas leaving the core.', []),
    'pylon': ('The pylon is the strut that attaches the engine to the wing. It carries thrust into the airframe along with fuel lines and electrical, hydraulic and air ducts.', []),
    'apu': ('The auxiliary power unit is a small gas turbine in the tail. It supplies electrical power and compressed air on the ground and can act as a backup in flight.',
            ['It is commonly used to start the main engines.']),
    'main-landing-gear': ('The main gear carries most of the aircraft weight on the ground.', []),
    'nose-landing-gear': ('The nose gear carries a smaller share of the weight and steers the aircraft on the ground.', []),
    'main-gear-strut': ('An oleo-pneumatic shock strut that absorbs the energy of landing, using oil and compressed gas.',
                        ['Main gear carries most of the aircraft weight.']),
    'main-wheel-inboard': ('Main wheel with a tyre and brake. The brakes are on the main wheels.', []),
    'main-wheel-outboard': ('Main wheel with a tyre and brake. The brakes are on the main wheels.', []),
    'main-gear-door': ('A door that closes over the wheel bay once the gear is retracted, keeping the airflow smooth.', []),
    'nose-gear-strut': ('Shock strut and wheel axle of the nose gear. It is turned by the pilots to steer the aircraft while taxiing.', []),
    'nose-wheel': ('Nose wheel with a tyre. It is used for steering on the ground.', []),
    'nose-gear-door': ('A door that closes over the nose wheel bay after the gear retracts.', []),
    'passenger-seats-forward': ('Rows of passenger seats in the forward cabin, locked into the floor seat tracks.',
                                ['Aircraft seats must meet strict strength certification standards.']),
    'passenger-seats-aft': ('Rows of passenger seats in the rear cabin, locked into the floor seat tracks.',
                            ['Aircraft seats must meet strict strength certification standards.']),
    'overhead-bins': ('Storage compartments above the seats for carry-on baggage.', []),
    'forward-galley': ('The galley is the kitchen area where meals and drinks are stored and prepared for service.', []),
    'aft-galley': ('The galley is the kitchen area where meals and drinks are stored and prepared for service.', []),
    'forward-lavatory': ('A lavatory in the forward cabin.', ['Water comes from an onboard tank and waste is held in a tank until landing.']),
    'aft-lavatory': ('A lavatory in the rear cabin.', ['Water comes from an onboard tank and waste is held in a tank until landing.']),
    'forward-passenger-door': ('A passenger door at the front of the cabin, used for boarding and as an emergency exit.',
                               ['Passenger doors typically hold an emergency escape slide.', 'Plug-type doors cannot be opened while the cabin is pressurised.']),
    'aft-passenger-door': ('A passenger door at the rear of the cabin, used for boarding and as an emergency exit.',
                           ['Passenger doors typically hold an emergency escape slide.']),
    'overwing-exit': ('An emergency exit over the wing that passengers can use if the aircraft must be evacuated.', []),
    'cockpit-windshield': ('Windshield panels give the pilots their forward view. They are built from several layers of glass.',
                           ['Cockpit windows are heated to prevent fogging and icing.']),
    'cockpit-side-window': ('A side window beside the pilot, giving a view out to the side.', []),
    'instrument-panel': ('The main panel in front of the pilots, with the flight and engine displays. It includes the glareshield above it.',
                         ['Most modern airliners use screen-based displays.']),
    'overhead-panel': ('The panel above the pilots with the switches for systems such as electrics, fuel, hydraulics and air.', []),
    'centre-pedestal': ('The console between the pilots. It carries the thrust levers and other controls.', []),
    'captain-seat': ('The captain sits on the left side of the flight deck.', ['Pilot seats can be adjusted in several directions.']),
    'first-officer-seat': ('The first officer sits on the right side of the flight deck.', ['Pilot seats can be adjusted in several directions.']),
    'control-yoke': ('The control yoke is the pilot\'s main flight control. Pushing and pulling it controls pitch, and turning it controls roll.', []),
    'wing-fuel-tank': ('Fuel is stored in tanks inside the wing box.', ['Fuel in the wings also reduces the bending load on the wing in flight.']),
    'centre-fuel-tank': ('A fuel tank in the centre section between the wings.', []),
    'avionics-bay': ('The electronics bay below the flight deck. It houses flight computers and communication and navigation equipment.', []),
    'forward-cargo-hold': ('A compartment below the cabin floor for baggage and freight.', []),
    'aft-cargo-hold': ('A compartment below the cabin floor for baggage and freight.', []),
    'forward-cargo-door': ('A hatch in the side of the fuselage for loading baggage and freight into the forward hold.', []),
    'aft-cargo-door': ('A hatch in the side of the fuselage for loading baggage and freight into the aft hold.', []),
    'fuselage-hydraulic-lines': ('Pressurised fluid lines that carry hydraulic power to flight controls, landing gear and brakes.',
                                 ['Airliners usually have several independent hydraulic systems for redundancy.']),
    'fuselage-wiring-loom': ('Bundles of cables that carry electrical power and data along the fuselage.', []),
}


def lookup(pid):
    base = pid
    for pre in ('left-', 'right-'):
        if base.startswith(pre):
            base = base[len(pre):]
    cands = [pid, base]
    if base.startswith('nose-fuselage-skin'):
        cands.append('nose-skin')
    if base.startswith('tail-cone-fuselage-skin'):
        cands.append('tail-cone-skin')
    if base.startswith('fuselage-frame-'):
        cands.append('fuselage-frame')
    if base.startswith('stringers-'):
        cands.append('stringers')
    if base.startswith('slat-'):
        cands.append('slat')
    if base.startswith('spoiler-'):
        cands.append('spoiler')
    if base.endswith('-fuselage-skin-upper') or base.endswith('-fuselage-skin-lower'):
        cands.append('fuselage-skin')
    if base.endswith('-engine') or pid.endswith('-engine'):
        cands.append('engine')
    if base == 'wing-box':
        cands.append('wing-box')
    for c in cands:
        if c in M:
            return M[c]
    return (None, [])
