GROUPS = [
    ('surface', 'Surface', '#3aa0f0', 'The part of Earth we live on: oceans, continents, polar ice and the thin blanket of atmosphere. Continents are simplified outlines.'),
    ('plates', 'Tectonic plates', '#f2a33a', 'The rigid pieces of the lithosphere that slowly move over the asthenosphere. Plate boundaries here are approximate, smaller plates such as Nazca, Cocos, Arabian and Caribbean are merged into their larger neighbours, and the ridge and trench are representative examples.'),
    ('crust', 'Crust', '#c98a52', 'Earth\'s thin, rocky outer skin. The crust is drawn many times thicker than true scale so it can be seen.'),
    ('mantle', 'Mantle', '#e5503a', 'The thick layer of hot, slowly flowing rock between the crust and the core, about 84% of Earth\'s volume. Shallow layers are exaggerated in thickness.'),
    ('core', 'Core', '#ffc233', 'Earth\'s metal heart: a liquid iron-nickel outer core around a solid inner core. Core radii are drawn to true proportion.'),
    ('features', 'Cutaway features', '#ff5fa2', 'Representative features shown in the cut faces: a rising mantle plume, a sinking slab and the volcanoes they feed. Their sizes and positions are schematic.'),
]

M = {}

M['oceans'] = ('Oceans', 'A shell of salt water covering most of Earth\'s surface. It is drawn thicker than true scale so it reads as a layer.',
               ['Oceans cover about 71% of Earth\'s surface.', 'The average depth is about 3.7 km; the deepest point, Challenger Deep, is almost 11 km down.', 'Around 97% of Earth\'s water is in the oceans.'])
M['north-america'] = ('North America', 'The continent stretching from the Arctic to Central America. In this simplified model Greenland and the Canadian Arctic islands are drawn as part of it.',
                      ['About 24.7 million km2, the third-largest continent.', 'Most of it sits on the North American Plate.'])
M['south-america'] = ('South America', 'The continent between the Pacific and Atlantic oceans, running from the Caribbean coast to Cape Horn. Its outline here is simplified.',
                      ['About 17.8 million km2, the fourth-largest continent.', 'The Andes are the longest continental mountain range, about 7,000 km.', 'The Amazon carries more water than any other river.'])
M['europe'] = ('Europe', 'A continent on the western end of the Eurasian landmass, including the British Isles and Iceland here. The Europe-Asia border is a convention, drawn roughly along the Urals and Caucasus.',
               ['About 10 million km2, the second-smallest continent.', 'Europe and Asia form one connected landmass called Eurasia.'])
M['africa'] = ('Africa', 'The continent that straddles the equator, with Madagascar included here. It is the second-largest continent.',
               ['About 30 million km2.', 'The Sahara is the largest hot desert in the world.', 'The East African Rift is a zone where the African Plate is slowly pulling apart.'])
M['asia'] = ('Asia', 'The largest continent, covering the east of the Eurasian landmass plus Arabia and the large island groups of south-east Asia and Japan.',
             ['About 44.6 million km2, roughly 30% of Earth\'s land.', 'Mount Everest, at about 8,849 m, is the highest point above sea level.', 'The Himalayas rose where the Indian and Eurasian plates collided.'])
M['australia'] = ('Australia', 'The smallest continent, drawn here with Tasmania and New Guinea, which share its continental shelf.',
                  ['About 7.7 million km2 for the mainland.', 'It is drifting north by several centimetres a year on the Indo-Australian Plate.'])
M['antarctica'] = ('Antarctica', 'The continent around the South Pole. The rocky land is shown here under its ice sheet, with a simplified outline.',
                   ['About 14 million km2, almost entirely covered by ice.', 'The coldest temperature ever recorded on Earth, -89.2 C, was measured here.'])
M['arctic-ice-cap'] = ('Arctic sea ice', 'A cap of floating sea ice on the Arctic Ocean. Unlike Antarctica there is no continent beneath it, and its extent changes with the seasons.',
                       ['Arctic sea ice is frozen ocean water, usually only a few metres thick.', 'It grows in winter and shrinks in summer.'])
M['antarctic-ice-sheet'] = ('Antarctic ice sheet', 'A huge sheet of ice resting on the Antarctic continent, built up from snow over millions of years. Its thickness is exaggerated here.',
                            ['It is more than 4 km thick in places.', 'It holds the majority of the world\'s fresh water.', 'If it all melted, global sea level would rise by about 58 m.'])
M['atmosphere'] = ('Atmosphere', 'The thin blanket of gases held around Earth by gravity. It is drawn as a shell much thicker than true scale.',
                   ['Dry air is about 78% nitrogen and 21% oxygen.', 'Most weather happens in the lowest layer, the troposphere, which is roughly 8 to 15 km deep.', 'The Karman line at 100 km is a common boundary with space.'])

M['pacific-plate'] = ('Pacific Plate', 'The largest tectonic plate, made mostly of oceanic lithosphere. It is ringed by subduction zones, volcanoes and earthquakes known as the Ring of Fire. Its outline here is approximate.',
                      ['About 103 million km2.', 'Hawaii sits in the middle of this plate, over a hotspot.'])
M['north-american-plate'] = ('North American Plate', 'The plate carrying North America, Greenland and part of the North Atlantic seafloor. Its outline here is approximate.',
                             ['About 76 million km2.', 'Its eastern edge is the Mid-Atlantic Ridge, where it moves away from Eurasia.', 'The San Andreas Fault marks part of its boundary with the Pacific Plate.'])
M['south-american-plate'] = ('South American Plate', 'The plate carrying South America and part of the South Atlantic seafloor. Its outline here is approximate.',
                             ['About 44 million km2.', 'The Nazca Plate (merged into the Pacific Plate here) sinks beneath its western edge, building the Andes.'])
M['eurasian-plate'] = ('Eurasian Plate', 'The plate carrying most of Europe and Asia. Its outline here is approximate.',
                       ['About 68 million km2.', 'It collides with the Indo-Australian Plate along the Himalayas.'])
M['african-plate'] = ('African Plate', 'The plate carrying Africa and surrounding ocean floor. Its outline here is approximate.',
                      ['About 61 million km2.', 'The East African Rift is slowly splitting it into smaller plates.'])
M['indo-australian-plate'] = ('Indo-Australian Plate', 'The plate carrying India, Australia and the seafloor between and around them. Some scientists treat India and Australia as two separate plates. Its outline here is approximate.',
                              ['About 59 million km2.', 'It moves north at roughly 6 to 7 cm a year.'])
M['antarctic-plate'] = ('Antarctic Plate', 'The plate carrying Antarctica and the seafloor around it. It is almost entirely bordered by spreading ridges. Its outline here is approximate.',
                        ['About 61 million km2.'])
M['mid-ocean-ridge'] = ('Mid-ocean ridge', 'A chain of underwater mountains where plates move apart and magma wells up to make new oceanic crust. Shown schematically along the line of the East Pacific Rise.',
                        ['The global ridge system is about 65,000 km long.', 'Plates spread apart at a few centimetres a year, about as fast as fingernails grow.', 'The youngest seafloor is at the ridge and gets older farther away.'])
M['oceanic-trench'] = ('Oceanic trench', 'A long, narrow, very deep trough where one plate bends and sinks beneath another. Shown schematically along the line of the Peru-Chile Trench.',
                       ['The Peru-Chile Trench is about 8 km deep.', 'The deepest trench, the Mariana Trench, is nearly 11 km deep.', 'Trenches mark subduction zones, which produce many of the largest earthquakes.'])

M['oceanic-crust'] = ('Oceanic crust', 'The dark, dense basalt rock that forms the ocean floor. It is made at mid-ocean ridges and is much thinner than continental crust, though drawn thicker here.',
                      ['Typically about 5 to 10 km thick.', 'No ocean floor is older than about 200 million years because it is recycled at subduction zones.', 'It is denser than continental crust, so it sinks beneath it.'])
M['continental-crust'] = ('Continental crust', 'The thick, lighter granite-like crust that makes up the continents, with deeper roots under the continents. Shown as the footprint of the continents on the crust layer.',
                          ['Typically about 30 to 50 km thick, and thicker under mountain ranges.', 'Its oldest rocks are around 4 billion years old.', 'It is less dense than oceanic crust, so it floats higher and is rarely recycled.'])

M['lithospheric-mantle'] = ('Lithospheric mantle', 'The cool, rigid top of the mantle that is attached to the crust. Crust plus this layer forms the lithosphere, which is what tectonic plates are made of.',
                            ['The lithosphere averages roughly 100 km thick.', 'The boundary between crust and mantle is called the Moho.'])
M['asthenosphere'] = ('Asthenosphere', 'A hotter, weaker part of the upper mantle beneath the lithosphere. It is solid rock but can flow very slowly, which lets the plates above it move.',
                      ['It begins at roughly 100 km depth.', 'Seismic waves slow down in this region.'])
M['upper-mantle'] = ('Upper mantle', 'The rest of the upper mantle between the asthenosphere and a depth of about 410 km. It is mostly peridotite, a rock rich in the mineral olivine.',
                     ['Olivine is its main mineral.', 'At about 410 km depth olivine changes into a denser crystal structure under pressure.'])
M['transition-zone'] = ('Transition zone', 'The layer of the mantle between about 410 and 660 km depth. Its minerals change into denser forms as pressure rises, which creates sharp changes in seismic waves.',
                        ['It lies between depths of roughly 410 km and 660 km.', 'Its minerals can hold small amounts of water.'])
M['lower-mantle'] = ('Lower mantle', 'The largest layer of Earth by volume, running from about 660 km down to the core-mantle boundary. The rock is hot and under enormous pressure, yet it still flows very slowly.',
                     ['It extends to about 2,890 km depth.', 'It makes up more than half of Earth\'s volume.', 'Bridgmanite, its main mineral, is the most abundant mineral on Earth.'])
M['d-double-prime'] = ('D″ layer', 'The lowest few hundred kilometres of the mantle, just above the core. Seismic waves behave unusually here, so it is thought to be a hot, complex boundary region.',
                       ['It is roughly the lowest 200 km of the mantle.', 'The core-mantle boundary at about 2,890 km depth is where solid rock meets liquid metal.'])

M['outer-core'] = ('Outer core', 'A layer of liquid iron and nickel about 2,260 km thick. Its swirling, convecting motion generates Earth\'s magnetic field.',
                   ['It lies between roughly 2,890 and 5,150 km depth.', 'It is liquid because S-waves from earthquakes cannot pass through it.', 'Temperatures are roughly 4,000 to 5,000 C.'])
M['inner-core'] = ('Inner core', 'A solid ball of iron and nickel about 1,220 km in radius. It stays solid despite the heat because the pressure at Earth\'s centre is immense.',
                   ['It begins at about 5,150 km depth and reaches Earth\'s centre at about 6,371 km.', 'Its existence was discovered by Inge Lehmann in 1936.', 'It is about as hot as the surface of the Sun, roughly 5,000 to 6,000 C.'])

M['mantle-plume'] = ('Mantle plume', 'A narrow column of unusually hot rock thought to rise from deep in the mantle, with a bulbous head near the top. It rises by very slow solid flow, not like liquid magma.',
                     ['Plumes are thought to feed hotspot volcanoes such as Hawaii.', 'Their origin depth is still debated by scientists.'])
M['subducting-slab'] = ('Subducting slab', 'A sheet of cold, dense oceanic lithosphere sinking back into the mantle at a subduction zone. Its size and angle are schematic here.',
                        ['Earthquakes occur along sinking slabs down to about 700 km depth.', 'The pull of sinking slabs is one of the main forces driving plate motion.'])
M['hotspot-volcano'] = ('Hotspot volcano', 'A volcano that forms over a mantle plume. As the plate drifts over the plume, new volcanoes form and old ones go extinct, leaving a chain of islands.',
                        ['The Hawaiian-Emperor chain is about 6,000 km long.', 'Mauna Kea rises more than 10 km from the seafloor to its summit.'])
M['arc-volcano'] = ('Subduction-zone volcano', 'A volcano above a sinking slab. Water released from the slab lowers the melting point of the mantle above it, and the magma rises to the surface.',
                    ['Examples include the Andes, the Cascades and Japan.', 'About 75% of the world\'s volcanoes lie in the Pacific Ring of Fire.'])
