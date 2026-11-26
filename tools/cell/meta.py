import re

GROUPS = [
    {'id': 'envelope', 'name': 'Cell envelope', 'color': '#9fe870',
     'description': 'The outer boundary of the cell: a rigid cellulose cell wall outside a selectively permeable plasma membrane, crossed by plasmodesmata. The cell wall and plasmodesmata are found only in plant cells, not in animal cells.'},
    {'id': 'nucleus', 'name': 'Nucleus', 'color': '#9b7bff',
     'description': 'The control centre of the cell. A double-membrane envelope with pores surrounds the nucleoplasm, which holds the nucleolus and the chromatin (DNA with proteins). Plant and animal cells both have one nucleus.'},
    {'id': 'endomembrane', 'name': 'Endomembrane system', 'color': '#3b82ff',
     'description': 'The membrane factory and delivery network: rough and smooth endoplasmic reticulum, the Golgi apparatus and the vesicles that shuttle material between them and out to the plasma membrane. Animal cells share this system and also contain lysosomes, which are not shown here.'},
    {'id': 'energy', 'name': 'Energy organelles', 'color': '#ff8a3d',
     'description': 'Mitochondria release energy from food molecules as ATP in cell respiration. Chloroplasts capture light energy and build sugars in photosynthesis. Chloroplasts are found only in plants and algae; animal cells have mitochondria but no chloroplasts.'},
    {'id': 'storage', 'name': 'Storage and recycling', 'color': '#4cc3ff',
     'description': 'The large central vacuole with its membrane (the tonoplast), peroxisomes and starch granules. A large central vacuole and starch storage are typical of plant cells; animal cells store carbohydrate as glycogen and have only small vacuoles, if any.'},
    {'id': 'cytoskeleton', 'name': 'Cytoskeleton', 'color': '#ffd23f',
     'description': 'A network of protein filaments that supports the cell, moves organelles and guides growth. Microtubules and actin filaments are shown as representative examples. Centrioles, which help organise cell division in animal cells, are absent from most plant cells and are not modelled.'},
    {'id': 'cytoplasm', 'name': 'Cytoplasm', 'color': '#f6c9a1',
     'description': 'The jelly-like cytosol that fills the space between the plasma membrane and the organelles, plus the free ribosomes within it. It is drawn here as a floor so the organelles above it stay visible.'},
]

D = {
    'cell-wall': ('A rigid outer layer made mainly of cellulose fibres that lies outside the plasma membrane. It gives the plant cell its fixed shape and stops the cell bursting when water pushes in.',
                  ['Plant-only structure; animal cells have none', 'Made mainly of cellulose', 'Fully permeable to water and small molecules']),
    'plasma-membrane': ('A thin, flexible layer of phospholipids and proteins just inside the cell wall. It controls which substances enter and leave the cell.',
                        ['Selectively permeable', 'Embedded proteins act as channels, pumps and carriers', 'Found in every cell, plant or animal']),
    'plasmodesmata': ('Tiny channels that pass through the cell wall and link the cytoplasm of neighbouring plant cells. Water, small molecules and signals can move between cells through them. A few are shown as a representative set.',
                      ['Plant-only structure; animal cells use gap junctions instead', 'Lined by the plasma membrane', 'A thin strand of ER runs through each channel']),
    'nucleus': ('The nucleus stores the cell\'s DNA and controls its activities. It is shown cut open so the inside is visible.',
                ['Surrounded by a double membrane', 'Holds the genetic information as DNA']),
    'nuclear-envelope-outer-membrane': ('The outer layer of the double membrane around the nucleus. It is continuous with the rough ER and can carry ribosomes on its outer face.',
                                        ['Continuous with the endoplasmic reticulum', 'Separated from the inner membrane by a narrow gap']),
    'nuclear-envelope-inner-membrane': ('The inner layer of the nuclear envelope, facing the nucleoplasm. A meshwork of proteins called the nuclear lamina lines it and supports the shape of the nucleus.',
                                        ['Forms the second membrane of the double envelope', 'Lined by the nuclear lamina']),
    'nuclear-pores': ('Ring-shaped protein channels that cross both membranes of the nuclear envelope. They control which molecules move between the nucleus and the cytoplasm.',
                      ['Let mRNA leave the nucleus to be read by ribosomes', 'Let proteins needed in the nucleus move in', 'Act as selective gatekeepers']),
    'nucleoplasm': ('The jelly-like fluid inside the nucleus. It surrounds the nucleolus and the chromatin and holds the molecules needed to copy and read DNA.',
                    ['Also called nuclear sap', 'Contains enzymes and nucleotides']),
    'nucleolus': ('A dense region inside the nucleus where ribosomal RNA is made and ribosome subunits are assembled.',
                  ['Has no membrane around it', 'Ribosome parts made here leave through the nuclear pores']),
    'chromatin': ('DNA wound around histone proteins. It is spread out and thread-like when the cell is not dividing, and coils into visible chromosomes before cell division.',
                  ['Carries the cell\'s genes', 'Made of DNA and histone proteins']),
    'rough-er': ('A network of flattened, membrane-bound sacs continuous with the nuclear envelope. Its surface is studded with ribosomes that make proteins which enter the ER to be folded and processed.',
                 ['Called rough because of its ribosomes', 'Proteins made here can be sent on to the Golgi apparatus in vesicles']),
    'rough-er-ribosomes': ('Ribosomes attached to the outer surface of the rough ER. They make proteins that are threaded into the ER as they are built.',
                           ['Built from RNA and protein', 'Have no membrane around them', 'Identical to free ribosomes; their location decides where the protein goes']),
    'smooth-er': ('A branching network of membrane tubes with no ribosomes on its surface. It makes lipids for the cell\'s membranes.',
                  ['Continuous with the rough ER', 'No ribosomes on its surface']),
    'golgi-apparatus': ('A stack of flat membrane sacs called cisternae. It modifies, sorts and packages proteins and lipids that arrive from the ER.',
                        ['The side facing the ER is the cis face; the shipping side is the trans face', 'In plant cells it also makes some of the materials used to build the cell wall']),
    'transport-vesicle': ('A small membrane-bound bubble that carries proteins and lipids from one compartment to another, such as from the ER to the Golgi apparatus.',
                          ['Buds from one membrane and fuses with the next', 'Keeps its cargo enclosed while it travels']),
    'secretory-vesicle': ('A vesicle that buds from the trans face of the Golgi apparatus and carries its contents to the plasma membrane. When it fuses with the membrane the contents are released outside the cell.',
                          ['Fusing adds membrane to the cell surface', 'In plants it delivers cell wall materials']),
    'mitochondrion-1': ('A mitochondrion cut open to show its layers. Mitochondria release usable energy as ATP from food molecules in cell respiration.',
                        ['Present in plant and animal cells', 'Has its own small circular DNA']),
    'mitochondrion-2': ('A second mitochondrion cut open to show its layers. Cells that need more energy tend to have more mitochondria.',
                        ['Present in plant and animal cells', 'Divides by splitting in two']),
    'mito-outer': ('The smooth outer membrane of the mitochondrion. It is the boundary of the organelle and lets small molecules pass.',
                   ['Part of the double membrane', 'The gap between the two membranes is the intermembrane space']),
    'mito-inner': ('The inner membrane of the mitochondrion. It is folded into cristae and carries the enzymes of the electron transport chain and ATP synthase.',
                   ['Most ATP is made at this membrane', 'Much more selective than the outer membrane']),
    'mito-cristae': ('The folds of the inner membrane. They greatly increase the surface area available for making ATP.',
                     ['More folds mean more room for ATP-making enzymes', 'Shown as plates for clarity']),
    'mito-matrix': ('The fluid space enclosed by the inner membrane. It contains enzymes for the Krebs cycle, along with mitochondrial DNA and ribosomes.',
                    ['The Krebs cycle takes place here', 'Holds the mitochondrion\'s own DNA']),
    'mito-whole': ('A whole mitochondrion seen from outside. Mitochondria release energy as ATP in cell respiration. Plant cells have mitochondria as well as chloroplasts.',
                   ['Present in plant and animal cells', 'Have a double membrane']),
    'chloroplast-1': ('A chloroplast cut open to show its layers. Chloroplasts carry out photosynthesis, turning light energy into chemical energy stored in sugars. This organelle is found only in plants and algae.',
                      ['Plant-only organelle; animal cells have none', 'Has its own small circular DNA']),
    'chloroplast-2': ('A second chloroplast cut open to show its layers. Cells in the green parts of a plant, especially leaves, contain many chloroplasts.',
                      ['Plant-only organelle; animal cells have none', 'Gives plants their green colour through chlorophyll']),
    'chl-outer': ('The outer membrane of the chloroplast envelope. It is the outer boundary of the organelle and is permeable to small molecules.',
                  ['Plant-only structure', 'Part of the double-membrane envelope']),
    'chl-inner': ('The inner membrane of the chloroplast envelope. It controls which substances move into and out of the stroma.',
                  ['Plant-only structure', 'Lies just inside the outer envelope']),
    'chl-stroma': ('The fluid inside the inner envelope. The reactions that build sugars from carbon dioxide (the Calvin cycle) take place here.',
                   ['Surrounds the grana', 'Also holds chloroplast DNA, ribosomes and starch grains']),
    'chl-grana': ('Stacks of flattened, disc-shaped sacs called thylakoids that contain chlorophyll. The light-dependent reactions of photosynthesis happen on their membranes.',
                  ['One stack is a granum; several are grana', 'Chlorophyll in the membranes absorbs light']),
    'chl-lamellae': ('Thylakoid membranes that run through the stroma and link one granum to the next.',
                     ['Join the grana into one connected membrane system']),
    'chl-whole': ('A whole chloroplast seen from outside. Chloroplasts carry out photosynthesis and are found only in plants and algae.',
                  ['Plant-only organelle', 'Has a double membrane envelope']),
    'central-vacuole': ('A large fluid-filled sac that can take up most of a mature plant cell. It stores water, sugars, ions and waste, and its pressure pushes the cell against the wall to keep it firm.',
                        ['Plant-only feature; animal cells have only small vacuoles, if any', 'Its fluid is called cell sap', 'Water pressure inside it helps keep non-woody plants upright']),
    'tonoplast': ('The membrane that surrounds the central vacuole. Pumps and channels in it control the movement of water and ions between the cytoplasm and the vacuole.',
                  ['Plant-only structure', 'Controls what enters and leaves the vacuole']),
    'peroxisome': ('A small membrane-bound organelle that contains enzymes for breaking down fatty acids and for dealing with hydrogen peroxide, a harmful by-product.',
                   ['The enzyme catalase breaks hydrogen peroxide into water and oxygen', 'In leaves they work alongside chloroplasts and mitochondria']),
    'starch-granule': ('A compact store of starch, a polymer of glucose. It builds up in chloroplasts when the plant makes more sugar than it needs and is broken down again when energy is needed.',
                       ['Plants store carbohydrate as starch; animals store it as glycogen', 'Not surrounded by its own membrane']),
    'microtubules': ('Hollow tubes of the protein tubulin. In plant cells they lie just under the plasma membrane, where they help guide how cellulose is laid down in the cell wall, and they form the spindle during cell division.',
                     ['Made of tubulin', 'Hollow, and thicker than actin filaments', 'Shown as representative bundles']),
    'actin-filaments': ('Thin threads of the protein actin. They help move organelles around the cell and take part in the streaming of cytoplasm seen in many plant cells.',
                        ['Made of actin', 'Thinner than microtubules', 'Shown as representative filaments']),
    'cytoplasm-floor': ('The cytoplasm is the jelly-like cytosol that fills the cell between the plasma membrane and the nucleus, and it holds all the organelles. It is drawn as a floor here so the organelles stay visible.',
                        ['Mostly water with dissolved salts and molecules', 'Many reactions, such as glycolysis, take place in the cytosol']),
    'free-ribosomes': ('Ribosomes that float loose in the cytosol. They make proteins that are used inside the cell, such as enzymes of the cytosol.',
                       ['Built from RNA and protein', 'Have no membrane around them']),
    'polysomes': ('Several ribosomes reading the same strand of messenger RNA at the same time. Each ribosome makes its own copy of the protein.',
                  ['Let many copies of a protein be made quickly from one mRNA', 'Shown as beads on a thread']),
}


def lookup(i):
    m = re.match(r'^golgi-cisterna-(\d)$', i)
    if m:
        k = int(m.group(1))
        if k == 1:
            return ('The first cisterna of the Golgi stack, on the cis face. It receives vesicles arriving from the ER.', ['The cis face points towards the ER'])
        if k == 5:
            return ('The last cisterna of the Golgi stack, on the trans face. Finished products are sorted here and packed into vesicles to be sent on.', ['The trans face points towards the plasma membrane'])
        return ('A middle cisterna of the Golgi stack. Enzymes here modify proteins and lipids as they pass through from the cis to the trans face.', ['Products move through the stack one cisterna to the next'])
    m = re.match(r'^(mitochondrion)-(\d)-(outer-membrane|inner-membrane|cristae|matrix)$', i)
    if m:
        key = {'outer-membrane': 'mito-outer', 'inner-membrane': 'mito-inner', 'cristae': 'mito-cristae', 'matrix': 'mito-matrix'}[m.group(3)]
        return D[key]
    if re.match(r'^mitochondrion-[345]$', i):
        return D['mito-whole']
    m = re.match(r'^chloroplast-(\d)-(.+)$', i)
    if m:
        t = m.group(2)
        key = {'outer-envelope': 'chl-outer', 'inner-envelope': 'chl-inner', 'stroma': 'chl-stroma', 'grana-thylakoid-stacks': 'chl-grana', 'stroma-lamellae': 'chl-lamellae'}[t]
        return D[key]
    if re.match(r'^chloroplast-[3456]$', i):
        return D['chl-whole']
    for pre, key in (('transport-vesicle', 'transport-vesicle'), ('secretory-vesicle', 'secretory-vesicle'), ('peroxisome', 'peroxisome'), ('starch-granule', 'starch-granule'), ('microtubules', 'microtubules'), ('actin-filaments', 'actin-filaments')):
        if i.startswith(pre + '-'):
            return D[key]
    if i in D:
        return D[i]
    raise KeyError('no meta for ' + i)
