LAYERS = [
    ('choroid', 'Choroid', '#ff5d73', 'Choroid', 'The vascular layer behind the retina. Its blood vessels, including a bed of capillaries beside Bruch\'s membrane, supply oxygen and nutrients to the outer retina.', ['Lies between the sclera and the retina', 'Rich in blood vessels']),
    ('bruchs-membrane', 'Bruch\'s membrane', '#ffe08a', 'Bruch\'s membrane', 'A thin sheet of extracellular matrix between the choroid and the retinal pigment epithelium. Nutrients and waste products pass across it.', ['Separates choroid from retina']),
    ('rpe', 'Retinal pigment epithelium', '#e08a3a', 'Retinal pigment epithelium', 'A single sheet of pigmented cells under the photoreceptors. The pigment absorbs scattered light, and the cells take up the old discs shed from photoreceptor outer segments.', ['Cells are packed with dark pigment', 'Takes up shed photoreceptor discs']),
    ('photoreceptor-layer', 'Photoreceptor layer', '#ffc233', 'Photoreceptor layer', 'The layer of rod and cone outer and inner segments. The outer segments, which detect light, point towards the pigmented epithelium, away from the incoming light.', ['Contains rods and cones', 'Light must pass through the inner retina first']),
    ('outer-limiting-membrane', 'Outer limiting membrane', '#f2e9a0', 'Outer limiting membrane', 'A thin line of junctions between Müller glia and the photoreceptor inner segments, marking the border between the inner segments and the cell bodies.', ['Formed by junctions with Müller glia']),
    ('outer-nuclear-layer', 'Outer nuclear layer', '#4aa3ff', 'Outer nuclear layer', 'The layer that holds the nuclei of the rods and cones.', ['Rod nuclei far outnumber cone nuclei']),
    ('outer-plexiform-layer', 'Outer plexiform layer', '#2de2e6', 'Outer plexiform layer', 'The layer where photoreceptor terminals form synapses with bipolar cells and horizontal cells.', ['A synaptic layer, with few cell bodies']),
    ('inner-nuclear-layer', 'Inner nuclear layer', '#36d39a', 'Inner nuclear layer', 'The layer that holds the nuclei of bipolar, horizontal and amacrine cells, together with the nuclei of Müller glia.', ['Home of the retinal interneurons']),
    ('inner-plexiform-layer', 'Inner plexiform layer', '#b6e04a', 'Inner plexiform layer', 'The layer where bipolar cells and amacrine cells form synapses with the dendrites of ganglion cells.', ['A synaptic layer, with few cell bodies']),
    ('ganglion-cell-layer', 'Ganglion cell layer', '#ff8fd0', 'Ganglion cell layer', 'The layer that holds the cell bodies of the ganglion cells, the output neurons of the retina.', ['Ganglion cell axons form the optic nerve']),
    ('nerve-fibre-layer', 'Nerve fibre layer', '#b07cff', 'Nerve fibre layer', 'The layer of ganglion cell axons running across the retina towards the optic disc, where they leave the eye as the optic nerve.', ['Axons run parallel to the retinal surface']),
    ('inner-limiting-membrane', 'Inner limiting membrane', '#c9e8ff', 'Inner limiting membrane', 'The innermost boundary of the retina, formed by the end feet of Müller glia. It faces the vitreous body, where incoming light arrives.', ['Light enters the retina from this side']),
]

GROUPS = [{'id': k, 'name': n, 'color': c, 'description': d} for (k, n, c, _, d, _f) in LAYERS]

D = {}
for (k, n, c, pn, d, f) in LAYERS:
    D[k] = (d, f)

D['choroid-capillaries'] = ('Capillaries and small vessels in the choroid. They carry blood to the outer retina, which includes the photoreceptors.', ['Supply the outer retina'])
D['photoreceptor-nuclei'] = ('The nuclei of rods and cones, packed together in the outer nuclear layer.', ['Rods and cones each have one nucleus'])
D['photoreceptor-terminals'] = ('The synaptic terminals of photoreceptors in the outer plexiform layer. They release glutamate onto bipolar and horizontal cells.', ['Rods end in spherules and cones in pedicles'])
D['ganglion-axons'] = ('Bundles of ganglion cell axons in the nerve fibre layer, converging towards the optic nerve. They are unmyelinated inside the retina.', ['Together they make up the optic nerve'])
D['other-rods'] = ('Other rod outer and inner segments. Rods work in dim light and give no colour information.', ['Rods are used for night vision', 'Rods far outnumber cones in the retina'])
D['other-cones'] = ('Other cone outer and inner segments in the three colour types. Cones work in bright light and give colour vision.', ['Cones are used in bright light', 'Concentrated in the fovea'])
D['rod-cell'] = ('A rod photoreceptor, highlighted. Rods respond to dim light and give no colour information. Go inside to see its outer segment discs, rhodopsin and organelles.', ['Rods are used for night vision', 'Visual pigment is rhodopsin'])
D['cone-s'] = ('A short-wavelength (blue) cone. Its pigment responds best to blue light.', ['Cones work in bright light'])
D['cone-m'] = ('A medium-wavelength (green) cone. Its pigment responds best to green light.', ['Cones work in bright light'])
D['cone-l'] = ('A long-wavelength (red) cone. Its pigment responds best to red light.', ['Cones work in bright light'])
D['bipolar-cell'] = ('A bipolar cell. Its dendrites receive input from photoreceptors in the outer plexiform layer, and its axon passes the signal to ganglion cells in the inner plexiform layer.', ['Links photoreceptors to ganglion cells'])
D['horizontal-cell'] = ('A horizontal cell. Its wide branches run sideways in the outer plexiform layer and link neighbouring photoreceptors and bipolar cells.', ['Helps sharpen contrast'])
D['amacrine-cell'] = ('An amacrine cell. It sends processes sideways in the inner plexiform layer and links bipolar cells and ganglion cells.', ['Modulates signals before the ganglion cells'])
D['ganglion-cell'] = ('A retinal ganglion cell. Its dendrites receive signals in the inner plexiform layer, and its axon runs through the nerve fibre layer towards the optic nerve.', ['Output neuron of the retina'])
D['muller-glia'] = ('Müller glia, supporting cells that span almost the whole thickness of the retina. Their end feet form the inner limiting membrane, and junctions with photoreceptors form the outer limiting membrane.', ['Span from the inner to the outer limiting membrane'])
