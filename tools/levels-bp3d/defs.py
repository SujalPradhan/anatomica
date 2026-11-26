import json,re,os

ATTR='BodyParts3D, (c) The Database Center for Life Science, licensed under CC BY 4.0 (originally CC BY-SA 2.1 Japan)'

def fjs(*items):
    out=[]
    for it in items:
        if isinstance(it,tuple):
            out+=['FJ%d'%n for n in range(it[0],it[1]+1)]
        elif isinstance(it,int):
            out.append('FJ%d'%it)
        else:
            out.append(it)
    return out

def P(id,name,group,layer,files,desc=None,facts=None,drill=None,**kw):
    d=dict(id=id,name=name,group=group,layer=layer,fjs=files,desc=desc,facts=facts or [],drill=drill)
    d.update(kw)
    return d

def G(id,name,color,desc):
    return dict(id=id,name=name,color=color,description=desc)

def build(root):
    meta=json.load(open(root+'/tools/body/meta.json'))
    byfj={m['fj']:m for m in meta}
    def nm(fj):
        n=byfj[fj]['name']
        if not n and fj+'M' in byfj:n=byfj[fj+'M']['name']
        return n
    def num(fj):return int(re.match(r'FJ(\d+)',fj).group(1))
    def pick(lo,hi,rx,excl=None):
        r=[]
        for m in meta:
            n=num(m['fj'])
            if lo<=n<=hi and re.search(rx,nm(m['fj']),re.I) and not (excl and re.search(excl,nm(m['fj']),re.I)):r.append(m['fj'])
        return sorted(r)
    L={}

    teeth=fjs((1254,1281))
    carotid_excl={1682,1695,1725,1672}
    cerebral=[f for f in pick(1654,1729,'artery') if num(f) not in carotid_excl and not (f.endswith('M') and num(f) in carotid_excl)]
    cerebral=[f for f in cerebral if re.sub('M$','',f) not in ['FJ1682','FJ1695','FJ1725','FJ1672']]
    head=dict(
     subject='head',title='Head',parentLevel='body',scale_factor=4.0,
     scale='Head, about 24 cm tall; shown at 4 times life size',
     tris=480000,
     groups=[
      G('skeleton','Skull, jaw and teeth','#EADFC2','The bones of the skull and face, the mandible, the teeth and the hyoid bone.'),
      G('brain','Brain','#FF7AA8','The cerebral hemispheres, cerebellum and brainstem.'),
      G('eye','Eyes and optic pathway','#4CC9F0','The eyeballs, optic nerves and optic chiasm.'),
      G('muscle','Muscles and tongue','#F0803C','The extraocular muscles, the tongue and muscles of the floor of the mouth.'),
      G('vessel','Arteries','#E5303F','The arteries that supply the brain and eyes.')],
     parts=[
      P('frontal-bone','Frontal bone','skeleton',3,fjs(3200),'Forms the forehead and the roof of each orbit.'),
      P('parietal-bone-right','Right parietal bone','skeleton',3,fjs(3380),'The parietal bones form most of the roof and upper sides of the cranium.'),
      P('parietal-bone-left','Left parietal bone','skeleton',3,fjs(3274),'The parietal bones form most of the roof and upper sides of the cranium.'),
      P('occipital-bone','Occipital bone','skeleton',3,fjs(3309),'Forms the back and base of the skull. The spinal cord passes through its large opening, the foramen magnum.'),
      P('temporal-bone-right','Right temporal bone','skeleton',3,fjs(3386),'The temporal bones form the lower sides of the skull and house the structures of the middle and inner ear.'),
      P('temporal-bone-left','Left temporal bone','skeleton',3,fjs(3281),'The temporal bones form the lower sides of the skull and house the structures of the middle and inner ear.'),
      P('sphenoid-bone','Sphenoid bone','skeleton',3,fjs(3394),'A bat-shaped bone in the base of the skull that meets all the other cranial bones.'),
      P('ethmoid-bone','Ethmoid bone','skeleton',3,fjs(3199),'Forms part of the nasal cavity, the medial wall of each orbit and part of the floor of the cranial cavity.'),
      P('maxilla-right','Right maxilla','skeleton',3,fjs(3375),'The maxillae form the upper jaw and hold the upper teeth.'),
      P('maxilla-left','Left maxilla','skeleton',3,fjs(3269),'The maxillae form the upper jaw and hold the upper teeth.'),
      P('zygomatic-bone-right','Right zygomatic bone','skeleton',3,fjs(3392),'The cheekbone; it forms part of the lateral wall and floor of the orbit.'),
      P('zygomatic-bone-left','Left zygomatic bone','skeleton',3,fjs(3287),'The cheekbone; it forms part of the lateral wall and floor of the orbit.'),
      P('small-facial-bones','Nasal, lacrimal, palatine and vomer bones','skeleton',3,fjs(3272,3378,3265,3371,3273,3379,3395,3263,3369),'The small bones of the face that form the bridge of the nose, the nasal septum, the hard palate and the medial orbit.'),
      P('mandible','Mandible','skeleton',3,fjs(3289),'The lower jaw, the only movable bone of the skull.'),
      P('teeth','Teeth','skeleton',3,teeth,'The upper and lower teeth cut and grind food during chewing.'),
      P('hyoid-bone','Hyoid bone','skeleton',3,fjs(2772),'A U-shaped bone in the neck that does not articulate directly with any other bone.'),
      P('cerebral-hemisphere-right','Right cerebral hemisphere','brain',0,fjs(1834,1788,1745,1801,1798,1842,1733,1836,1838,1840,1790,1747,1784,1786,1740,1749,1792,1794),'The largest part of the brain. Each hemisphere mainly controls the opposite side of the body.',drill='brain',sub='hemR'),
      P('cerebral-hemisphere-left','Left cerebral hemisphere','brain',0,fjs(1833,1787,1744,1800,1797,1841,1732,1835,1837,1839,1789,1746,1783,1785,1739,1748,1791,1793),'The largest part of the brain. Each hemisphere mainly controls the opposite side of the body.',drill='brain',sub='hemL'),
      P('cerebellum','Cerebellum','brain',0,fjs(1781,1830),'Coordinates movement and helps maintain balance and posture.',drill='brain'),
      P('brainstem','Brainstem','brain',0,fjs(1770,1817,1775,1822,1769,1831),'Made of the midbrain, pons and medulla oblongata. It connects the brain to the spinal cord.',drill='brain'),
      P('eyeball-right','Right eyeball','eye',1,fjs(1368,1340,1348,1356),'Sits in the bony orbit and focuses light onto the retina.',drill='eye',sub='eyeR'),
      P('eyeball-left','Left eyeball','eye',1,fjs(1317,1289,1297,1305),'Sits in the bony orbit and focuses light onto the retina.',drill='eye',sub='eyeL'),
      P('optic-nerve-right','Right optic nerve','eye',1,fjs(1819),'Carries visual signals from the retina to the brain.'),
      P('optic-nerve-left','Left optic nerve','eye',1,fjs(1772),'Carries visual signals from the retina to the brain.'),
      P('optic-chiasm','Optic chiasm','eye',1,fjs(1771,1818),'Where the optic nerves meet and fibres from the nasal half of each retina cross to the opposite side.'),
      P('superior-rectus-right','Right superior rectus','muscle',1,fjs(1374),'Raises the eye.'),
      P('inferior-rectus-right','Right inferior rectus','muscle',1,fjs(1346),'Lowers the eye.'),
      P('medial-rectus-right','Right medial rectus','muscle',1,fjs(1359),'Turns the eye toward the nose.'),
      P('lateral-rectus-right','Right lateral rectus','muscle',1,fjs(1355),'Turns the eye away from the nose.'),
      P('superior-oblique-right','Right superior oblique','muscle',1,fjs(1373),'Rotates the eye downward and outward.'),
      P('inferior-oblique-right','Right inferior oblique','muscle',1,fjs(1345),'Rotates the eye upward and outward.'),
      P('superior-rectus-left','Left superior rectus','muscle',1,fjs(1323),'Raises the eye.'),
      P('inferior-rectus-left','Left inferior rectus','muscle',1,fjs(1295),'Lowers the eye.'),
      P('medial-rectus-left','Left medial rectus','muscle',1,fjs(1308),'Turns the eye toward the nose.'),
      P('lateral-rectus-left','Left lateral rectus','muscle',1,fjs(1304),'Turns the eye away from the nose.'),
      P('superior-oblique-left','Left superior oblique','muscle',1,fjs(1322),'Rotates the eye downward and outward.'),
      P('inferior-oblique-left','Left inferior oblique','muscle',1,fjs(1294),'Rotates the eye upward and outward.'),
      P('tongue','Tongue','muscle',2,fjs(2761,2738,2750,2739,2751),'A muscular organ used in tasting, chewing, swallowing and speech.'),
      P('mylohyoid-right','Right mylohyoid','muscle',2,fjs(1583),'Forms the muscular floor of the mouth.'),
      P('mylohyoid-left','Left mylohyoid','muscle',2,fjs(1562),'Forms the muscular floor of the mouth.'),
      P('geniohyoid','Geniohyoid','muscle',2,fjs(1559,1580),'A narrow muscle above the mylohyoid that runs from the chin to the hyoid bone.'),
      P('digastric-right','Right digastric','muscle',2,fjs(1556,1579,1581),'Has two bellies; it helps open the mouth and raises the hyoid bone.'),
      P('digastric-left','Left digastric','muscle',2,fjs(1555,1560,1578),'Has two bellies; it helps open the mouth and raises the hyoid bone.'),
      P('internal-carotid-right','Right internal carotid artery','vessel',1,fjs(1682),'Supplies the brain and, through the ophthalmic artery, the eye.'),
      P('internal-carotid-left','Left internal carotid artery','vessel',1,fjs('FJ1682M'),'Supplies the brain and, through the ophthalmic artery, the eye.'),
      P('vertebral-artery-right','Right vertebral artery','vessel',1,fjs(1725),'Runs up the neck to supply the brainstem and cerebellum.'),
      P('vertebral-artery-left','Left vertebral artery','vessel',1,fjs('FJ1725M'),'Runs up the neck to supply the brainstem and cerebellum.'),
      P('basilar-artery','Basilar artery','vessel',1,fjs(1672,1844),'Formed by the two vertebral arteries; it runs along the front of the brainstem.'),
      P('ophthalmic-artery-right','Right ophthalmic artery','vessel',1,fjs(1695),'A branch of the internal carotid artery that supplies the eye.'),
      P('ophthalmic-artery-left','Left ophthalmic artery','vessel',1,fjs('FJ1695M'),'A branch of the internal carotid artery that supplies the eye.'),
      P('cerebral-arteries','Cerebral and cerebellar arteries','vessel',1,cerebral,'The branches that spread over the brain and cerebellum.'),
     ])
    L['head']=head

    eye_muscles=[
      P('superior-rectus','Superior rectus','muscle',4,fjs(1374),'Raises the eye.',['Supplied by the oculomotor nerve (cranial nerve III).']),
      P('inferior-rectus','Inferior rectus','muscle',4,fjs(1346),'Lowers the eye.',['Supplied by the oculomotor nerve (cranial nerve III).']),
      P('medial-rectus','Medial rectus','muscle',4,fjs(1359),'Turns the eye toward the nose.',['Supplied by the oculomotor nerve (cranial nerve III).']),
      P('lateral-rectus','Lateral rectus','muscle',4,fjs(1355),'Turns the eye away from the nose.',['Supplied by the abducens nerve (cranial nerve VI).']),
      P('superior-oblique','Superior oblique','muscle',4,fjs(1373),'Rotates the eye downward and outward.',['Supplied by the trochlear nerve (cranial nerve IV).']),
      P('inferior-oblique','Inferior oblique','muscle',4,fjs(1345),'Rotates the eye upward and outward.',['Supplied by the oculomotor nerve (cranial nerve III).'])]
    L['eye']=dict(
     subject='eye',title='Right eye',parentLevel='head',scale_factor=40.0,
     scale='Eyeball, about 24 mm across; shown at 40 times life size',
     tris=300000,
     groups=[
      G('outer','Outer tunic','#F2EFE6','The sclera and cornea, the tough protective outer layer of the eyeball.'),
      G('vascular','Vascular tunic','#E8892B','The choroid, iris and the zonule that holds the lens.'),
      G('neural','Neural tunic','#FFD23F','The retina, which contains the photoreceptors.'),
      G('media','Transparent media','#6EC6FF','The lens, the vitreous body and the aqueous humour in the anterior chamber.'),
      G('muscle','Extraocular muscles','#E5533D','The six muscles that move the eye in the orbit.'),
      G('nerve','Optic nerve','#9BE564','Carries visual signals from the retina to the brain.')],
     parts=[
      P('cornea','Cornea','outer',3,fjs(1340),'The clear front window of the eye. It does most of the focusing of incoming light.'),
      P('sclera','Sclera','outer',3,fjs(1368),'The tough white outer coat of the eyeball that gives it shape.'),
      P('choroid','Choroid','vascular',2,fjs(1336,1337),'A blood vessel-rich layer between the sclera and the retina that nourishes the outer retina.'),
      P('iris','Iris','vascular',1,fjs(1348),'The coloured ring of muscle that changes the size of the pupil.'),
      P('zonule','Suspensory ligament of lens (zonule)','vascular',1,fjs(1371),'Fibres that hold the lens in place behind the iris.'),
      P('lens','Lens','media',0,fjs(1356),'A clear, flexible structure that changes shape to fine-tune focus for near and far objects.'),
      P('vitreous-body','Vitreous body','media',0,fjs(1382),'The clear gel that fills the large chamber behind the lens and helps hold the retina against the wall of the eye.'),
      P('anterior-chamber','Anterior chamber','media',0,fjs(1332),'The space between the cornea and the iris, filled with aqueous humour.'),
      P('retina','Optic part of retina','neural',1,fjs(1367),'The light-sensitive layer at the back of the eye, containing the rods and cones.',drill='retina'),
      P('optic-nerve','Optic nerve','nerve',3,fjs(1819),'Carries visual signals from the retina to the brain.')]+eye_muscles)

    vein_set=pick(2631,2737,r'cardiac vein|coronary sinus|marginal vein|interventricular vein')
    rca=pick(2631,2737,r'right coronary artery')
    lca=pick(2631,2737,r'left coronary artery')
    lad=[f for f in lca if re.search('anterior interventricular|diagonal|conus',nm(f),re.I)]
    cx=[f for f in lca if re.search('circumflex',nm(f),re.I)]
    lcm=[f for f in lca if f not in lad and f not in cx]
    sinus=fjs(2655);gcv=fjs(2656);mcv=pick(2631,2737,'middle cardiac vein')
    other_v=[f for f in vein_set if f not in sinus+gcv+mcv]
    L['heart']=dict(
     subject='heart',title='Heart',parentLevel='body',scale_factor=7.0,
     scale='Heart, about 12 cm long; shown at 7 times life size',
     tris=300000,
     groups=[
      G('atria','Atria','#FF8FA3','The two upper chambers that receive blood returning to the heart.'),
      G('ventricles','Ventricles','#D7263D','The two lower chambers that pump blood out of the heart.'),
      G('valves','Valves','#FFE66D','The four valves that keep blood flowing in one direction.'),
      G('papillary','Papillary muscles','#FF9F43','Muscle columns inside the ventricles that anchor the atrioventricular valves.'),
      G('arteries','Great arteries','#FF6A3D','The aorta, pulmonary trunk and pulmonary arteries.'),
      G('veins','Great veins','#3F7CFF','The venae cavae and pulmonary veins.'),
      G('coronary-a','Coronary arteries','#FF3D9A','Arteries that supply the heart muscle itself.'),
      G('coronary-v','Cardiac veins','#7A5CFF','Veins that drain the heart muscle into the coronary sinus.')],
     parts=[
      P('right-atrium','Right atrium','atria',1,fjs(2439),'Receives deoxygenated blood from the superior and inferior venae cavae and the coronary sinus.',drill='heartwall'),
      P('left-atrium','Left atrium','atria',1,fjs(2438),'Receives oxygenated blood from the lungs through the pulmonary veins.',drill='heartwall'),
      P('right-ventricle','Right ventricle','ventricles',1,[],'Pumps deoxygenated blood to the lungs through the pulmonary trunk.',drill='heartwall',split=('FJ2428','FJ2423','FJ2422',0)),
      P('left-ventricle','Left ventricle','ventricles',1,[],'Pumps oxygenated blood into the aorta. It has the thickest wall of the four chambers.',drill='heartwall',split=('FJ2428','FJ2423','FJ2422',1)),
      P('tricuspid-valve','Tricuspid valve','valves',0,fjs(2421,2433,2436),'Lies between the right atrium and right ventricle and has three leaflets.'),
      P('mitral-valve','Mitral valve','valves',0,fjs(2420,2432),'Lies between the left atrium and left ventricle and has two leaflets.'),
      P('aortic-valve','Aortic valve','valves',0,fjs(2426,2431,2435),'Lies between the left ventricle and the aorta and has three cusps.'),
      P('pulmonary-valve','Pulmonary valve','valves',0,fjs(2417,2427,2434),'Lies between the right ventricle and the pulmonary trunk and has three cusps.'),
      P('papillary-muscles-right','Papillary muscles of right ventricle','papillary',0,fjs(2419,2430,2437),'Anchor the tricuspid valve leaflets through the chordae tendineae.'),
      P('papillary-muscles-left','Papillary muscles of left ventricle','papillary',0,fjs(2418,2429),'Anchor the mitral valve leaflets through the chordae tendineae.'),
      P('aorta','Ascending aorta and aortic arch','arteries',2,fjs(3413,3411),'The aorta carries oxygenated blood from the left ventricle to the body.'),
      P('pulmonary-trunk','Pulmonary trunk','arteries',2,fjs(2966),'Carries deoxygenated blood from the right ventricle toward the lungs.'),
      P('pulmonary-artery-left','Left pulmonary artery','arteries',2,fjs(2924),'Carries deoxygenated blood to the left lung.'),
      P('pulmonary-artery-right','Right pulmonary artery','arteries',2,fjs(3019),'Carries deoxygenated blood to the right lung.'),
      P('superior-vena-cava','Superior vena cava','veins',2,fjs(3645),'Returns deoxygenated blood from the upper body to the right atrium.'),
      P('inferior-vena-cava','Inferior vena cava','veins',2,fjs(3441),'Returns deoxygenated blood from the lower body to the right atrium.'),
      P('pulmonary-vein-left-superior','Left superior pulmonary vein','veins',2,fjs(2925,2933),'Carries oxygenated blood from the lung to the left atrium.'),
      P('pulmonary-vein-left-inferior','Left inferior pulmonary vein','veins',2,fjs(2944,2950,2955),'Carries oxygenated blood from the lung to the left atrium.'),
      P('pulmonary-vein-right-superior','Right superior pulmonary vein','veins',2,fjs(3020),'Carries oxygenated blood from the lung to the left atrium.'),
      P('pulmonary-vein-right-inferior','Right inferior pulmonary vein','veins',2,fjs(3040),'Carries oxygenated blood from the lung to the left atrium.'),
      P('right-coronary-artery','Right coronary artery and branches','coronary-a',3,rca,'Arises from the aorta and supplies the right side of the heart and parts of the back of the heart.'),
      P('left-anterior-descending','Anterior interventricular branch of left coronary artery','coronary-a',3,lad,'Runs down the front of the heart in the groove between the ventricles.'),
      P('circumflex-artery','Circumflex branch of left coronary artery','coronary-a',3,cx,'Curves around the left side of the heart in the groove between the left atrium and ventricle.'),
      P('left-coronary-trunk','Trunk of left coronary artery','coronary-a',3,lcm,'Arises from the aorta and divides into the anterior interventricular and circumflex branches.'),
      P('coronary-sinus','Coronary sinus','coronary-v',3,sinus,'Collects blood from the cardiac veins and empties into the right atrium.'),
      P('great-cardiac-vein','Great cardiac vein','coronary-v',3,gcv,'Drains the front of the heart and empties into the coronary sinus.'),
      P('middle-cardiac-vein','Middle cardiac vein','coronary-v',3,mcv,'Runs in the groove between the ventricles on the back of the heart and drains into the coronary sinus.'),
      P('other-cardiac-veins','Small, anterior and marginal cardiac veins','coronary-v',3,other_v,'Smaller veins that drain the heart wall.'),
     ])

    L['brain']=dict(
     subject='brain',title='Brain',parentLevel='head',scale_factor=6.0,
     scale='Brain, about 15 cm long; shown at 6 times life size',
     tris=380000,
     groups=[
      G('frontal','Frontal lobe','#FF6B6B','The front part of the cerebral cortex, involved in movement, planning and speech.'),
      G('parietal','Parietal lobe','#F7E048','The cerebral cortex behind the central sulcus, involved in sensation and spatial awareness.'),
      G('temporal','Temporal lobe','#4CC9F0','The cerebral cortex at the side of the brain, involved in hearing and memory.'),
      G('occipital','Occipital lobe','#B76CFF','The cerebral cortex at the back of the brain, involved in vision.'),
      G('limbic','Limbic lobe and insula','#FF5DA2','The cingulate and parahippocampal gyri and the insula.'),
      G('deep','Deep structures','#46E0A0','Nuclei, fibre bundles and glands deep in the brain.'),
      G('ventricles','Ventricles','#2F6BFF','The fluid-filled spaces inside the brain.'),
      G('brainstem','Brainstem','#E8D5A8','The midbrain, pons and medulla oblongata.'),
      G('cerebellum','Cerebellum','#FF9F1C','The structure behind the brainstem that coordinates movement.')],
     parts=[])
    B=L['brain']['parts']
    def add(id,right_name,left_name,group,r,l,desc=None):
        B.append(P(id+'-right',right_name,group,3,fjs(r),desc,drill='cortex'))
        B.append(P(id+'-left',left_name,group,3,fjs(l),desc,drill='cortex'))
    add('superior-frontal-gyrus','Right superior frontal gyrus','Left superior frontal gyrus','frontal',1834,1833,'A long gyrus along the top of the frontal lobe.')
    add('middle-frontal-gyrus','Right middle frontal gyrus','Left middle frontal gyrus','frontal',1788,1787,'The gyrus between the superior and inferior frontal gyri.')
    add('inferior-frontal-gyrus','Right inferior frontal gyrus','Left inferior frontal gyrus','frontal',1745,1744,'In most people the left inferior frontal gyrus contains Broca\'s area, which is important for producing speech.')
    add('precentral-gyrus','Right precentral gyrus','Left precentral gyrus','frontal',1801,1800,'The primary motor cortex lies in this gyrus. It sends commands for voluntary movement.')
    add('orbital-gyrus','Right orbital gyrus','Left orbital gyrus','frontal',1794,1793,'Part of the frontal lobe on the underside, above the orbit.')
    add('postcentral-gyrus','Right postcentral gyrus','Left postcentral gyrus','parietal',1798,1797,'The primary somatosensory cortex lies in this gyrus. It receives touch and body position information.')
    add('supramarginal-gyrus','Right supramarginal gyrus','Left supramarginal gyrus','parietal',1842,1841,'Part of the inferior parietal lobe.')
    add('angular-gyrus','Right angular gyrus','Left angular gyrus','parietal',1733,1732,'Part of the inferior parietal lobe.')
    add('superior-parietal-lobule','Right superior parietal lobule','Left superior parietal lobule','parietal',1836,1835,'Part of the parietal lobe above the intraparietal sulcus.')
    B.append(P('superior-temporal-gyrus-anterior-right','Anterior part of right superior temporal gyrus','temporal',3,fjs(1838),'The superior temporal gyrus contains the primary auditory cortex.',drill='cortex'))
    B.append(P('superior-temporal-gyrus-anterior-left','Anterior part of left superior temporal gyrus','temporal',3,fjs(1837),'The superior temporal gyrus contains the primary auditory cortex.',drill='cortex'))
    B.append(P('superior-temporal-gyrus-posterior-right','Posterior part of right superior temporal gyrus','temporal',3,fjs(1840),'The superior temporal gyrus contains the primary auditory cortex.',drill='cortex'))
    B.append(P('superior-temporal-gyrus-posterior-left','Posterior part of left superior temporal gyrus','temporal',3,fjs(1839),'The superior temporal gyrus contains the primary auditory cortex.',drill='cortex'))
    add('middle-temporal-gyrus','Right middle temporal gyrus','Left middle temporal gyrus','temporal',1790,1789,'A gyrus on the side of the temporal lobe.')
    add('inferior-temporal-gyrus','Right inferior temporal gyrus','Left inferior temporal gyrus','temporal',1747,1746,'A gyrus on the underside of the temporal lobe.')
    add('fusiform-gyrus','Right fusiform gyrus','Left fusiform gyrus','temporal',1784,1783,'A gyrus on the underside of the temporal and occipital lobes.')
    add('occipital-lobe','Right occipital lobe','Left occipital lobe','occipital',1792,1791,'The occipital lobe processes visual information. The primary visual cortex lies here.')
    add('cingulate-gyrus','Right cingulate gyrus','Left cingulate gyrus','limbic',1740,1739,'Curves above the corpus callosum on the medial surface of the hemisphere. It is part of the limbic system.')
    add('parahippocampal-gyrus','Right parahippocampal gyrus','Left parahippocampal gyrus','limbic',1786,1785,'A gyrus on the underside of the temporal lobe next to the hippocampus.')
    add('insula','Right insula','Left insula','limbic',1749,1748,'A region of cortex folded deep within the lateral sulcus.')
    def pair(id,rn,ln,group,layer,r,l,desc=None,drill=None):
        B.append(P(id+'-right',rn,group,layer,fjs(*r) if isinstance(r,tuple) else fjs(r),desc,drill=drill))
        B.append(P(id+'-left',ln,group,layer,fjs(*l) if isinstance(l,tuple) else fjs(l),desc,drill=drill))
    B.append(P('corpus-callosum','Corpus callosum','deep',1,fjs(1742),'A thick band of nerve fibres that connects the two cerebral hemispheres.'))
    pair('fornix','Right fornix','Left fornix','deep',1,1804,1756,'A C-shaped bundle of fibres that carries signals out of the hippocampus.')
    pair('thalamus','Right thalamus','Left thalamus','deep',0,1827,1782,'Relays sensory information to the cerebral cortex.')
    B.append(P('hypothalamus','Hypothalamus','deep',0,fjs(1760,1808),'Helps keep the internal environment stable and controls the pituitary gland.'))
    pair('hippocampus','Right hippocampus','Left hippocampus','deep',0,1807,1759,'Important for forming new long-term memories.')
    pair('amygdala','Right amygdala','Left amygdala','deep',0,1829,1753,'Involved in emotion, especially fear.')
    pair('caudate-nucleus','Right caudate nucleus','Left caudate nucleus','deep',0,1802,1754,'One of the basal nuclei, involved in the control of movement.')
    pair('putamen','Right putamen','Left putamen','deep',0,1823,1776,'One of the basal nuclei, involved in the control of movement.')
    pair('globus-pallidus','Right globus pallidus','Left globus pallidus','deep',0,1805,1757,'One of the basal nuclei, involved in the control of movement.')
    B.append(P('pituitary-gland','Pituitary gland','deep',0,fjs(1796),'An endocrine gland attached to the underside of the hypothalamus.'))
    B.append(P('pineal-body','Pineal body','deep',0,fjs(1795),'An endocrine gland that secretes melatonin.'))
    B.append(P('optic-chiasm','Optic chiasm','deep',1,fjs(1771,1818),'Where fibres from the nasal half of each retina cross to the opposite side.'))
    pair('optic-nerve','Right optic nerve','Left optic nerve','deep',1,1819,1772,'Carries visual signals from the retina toward the brain.')
    pair('optic-tract','Right optic tract','Left optic tract','deep',1,1820,1773,'Carries visual signals from the optic chiasm to the thalamus.')
    pair('lateral-ventricle','Right lateral ventricle','Left lateral ventricle','ventricles',0,1814,1767,'A fluid-filled cavity inside a cerebral hemisphere that contains cerebrospinal fluid.')
    B.append(P('third-ventricle','Third ventricle','ventricles',0,fjs(1730),'A narrow fluid-filled cavity between the two halves of the thalamus.'))
    B.append(P('fourth-ventricle','Fourth ventricle','ventricles',0,fjs(1731),'A fluid-filled cavity between the brainstem and the cerebellum.'))
    B.append(P('midbrain','Midbrain','brainstem',1,fjs(1770,1817),'The uppermost part of the brainstem.'))
    B.append(P('pons','Pons','brainstem',1,fjs(1775,1822),'The part of the brainstem between the midbrain and the medulla oblongata.'))
    B.append(P('medulla-oblongata','Medulla oblongata','brainstem',1,fjs(1769,1831),'The lowest part of the brainstem. It contains centres that regulate breathing and heart rate.'))
    B.append(P('cerebellum','Cerebellum','cerebellum',2,fjs(1781,1830),'Coordinates movement and helps maintain balance and posture.'))
    for lv in L.values():
        for p in lv['parts']:p['mesh']=p['id']
    return L
