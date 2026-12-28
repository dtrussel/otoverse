import type { StructureDisplay } from '../domain/viewerState'
import { BONE, type CutPattern, FIBROUS, PLAIN } from './cutPatterns'
import type { ReferenceId } from './references'

/**
 * Educational content for each structure in the cochlea scene. Ids must match
 * mesh names in the generated model (enforced by content.test.ts).
 */
export const COCHLEA_STRUCTURE_IDS = [
  'scala-vestibuli',
  'scala-media',
  'scala-tympani',
  'basilar-membrane',
  'osseous-spiral-lamina',
  'spiral-limbus',
  'organ-of-corti',
  'tectorial-membrane',
  'spiral-ligament',
  'stria-vascularis',
  'helicotrema',
  'otic-capsule',
  'modiolus',
  'round-window',
  'spiral-ganglion',
  'cochlear-nerve',
] as const

export type CochleaStructureId = (typeof COCHLEA_STRUCTURE_IDS)[number]

/** What a structure is made of; sets its material response in the scene. */
export type Tissue = 'bone' | 'fluid' | 'membrane' | 'soft-tissue'

export const STRUCTURE_GROUPS = [
  'Fluid spaces',
  'Cochlear partition',
  'Lateral wall',
  'Neural',
  'Bone & openings',
] as const
export type StructureGroup = (typeof STRUCTURE_GROUPS)[number]

export type GeometryStatus = 'research-informed' | 'illustrative'

export interface StructureContent {
  id: CochleaStructureId
  name: string
  group: StructureGroup
  color: string
  tissue: Tissue
  fluid?: 'perilymph' | 'endolymph'
  /** The texture of its cut face in the section, as in a histological illustration. */
  cutPattern: CutPattern
  /**
   * At rest, its cut face takes this structure's colour: the two are one continuous tissue and
   * read as one face, without a seam. Selected or hovered, it shows its own colour.
   */
  cutFaceAs?: CochleaStructureId
  /** Shown as a solid cut face in the section even when faint, like bone in a histological slice. */
  solidCutFace?: boolean
  /**
   * Too small to label legibly at the scale of the whole cochlea: its label shows in the Section
   * close-up view, and wherever it is selected or hovered.
   */
  micro?: boolean
  /**
   * Carries the tonotopic map: its mesh's uv.x is the fraction along the partition from the base,
   * so the Tonotopy overlay colours it and the frequency probe reads it.
   */
  tonotopic?: boolean
  summary: string
  details: string[]
  clinical?: string
  geometry: { status: GeometryStatus; note: string }
  references: ReferenceId[]
  defaultDisplay: StructureDisplay
}

export const COCHLEA_STRUCTURES: Record<CochleaStructureId, StructureContent> = {
  'scala-vestibuli': {
    id: 'scala-vestibuli',
    name: 'Scala vestibuli',
    group: 'Fluid spaces',
    color: '#e6a873',
    tissue: 'fluid',
    cutPattern: PLAIN,
    fluid: 'perilymph',
    summary:
      'The upper perilymphatic chamber of the cochlear canal, continuous with the vestibule at the base.',
    details: [
      'Vibrations of the stapes footplate in the oval window set the perilymph of the vestibule and scala vestibuli in motion.',
      "It is separated from the scala media by Reissner's membrane and communicates with the scala tympani at the helicotrema.",
    ],
    geometry: {
      status: 'research-informed',
      note: "Its sectional area together with the scala media follows the human means of Agrawal 2026 at 180–720° (both ends extrapolated), so it outgrows the scala tympani from the second half of the basal turn on. The dome's shape, its tilt (higher laterally from the second turn, so the turns nest) and the straight Reissner's membrane are illustrative. Real sections vary between individuals.",
    },
    references: ['agrawal2026', 'wysocki1999'],
    defaultDisplay: { visible: true, opacity: 0.28 },
  },
  'scala-media': {
    id: 'scala-media',
    name: 'Scala media (cochlear duct)',
    group: 'Fluid spaces',
    color: '#5cc7b3',
    tissue: 'fluid',
    cutPattern: PLAIN,
    fluid: 'endolymph',
    summary:
      'The endolymph-filled membranous duct that houses the organ of Corti, the sensory epithelium of hearing.',
    details: [
      "Bounded by Reissner's membrane above, the basilar membrane below and the stria vascularis on the lateral wall.",
      'Endolymph is rich in potassium; the stria vascularis maintains a positive endocochlear potential that drives sensory transduction.',
      'The duct ends blindly near the apex, just short of the helicotrema.',
    ],
    geometry: {
      status: 'illustrative',
      note: "A triangle over the basilar membrane and the bridge to the lamina, under a straight Reissner's membrane. Its shape and the membrane's angle are illustrative: no per-angle human measurement was found (the scala media is measured together with the scala vestibuli). Its volume, about 8 mm³, lies within the range of 31 reconstructed human ducts (Morita 2009) but far above a smaller series (Kanaris 2026: 4.5 ± 0.5 mm³, about 7 SD); the two series disagree.",
    },
    references: ['morita2009', 'kanaris2026'],
    defaultDisplay: { visible: true, opacity: 0.85 },
  },
  'scala-tympani': {
    id: 'scala-tympani',
    name: 'Scala tympani',
    group: 'Fluid spaces',
    color: '#6b9edb',
    tissue: 'fluid',
    cutPattern: PLAIN,
    fluid: 'perilymph',
    summary:
      'The lower perilymphatic chamber, running from the round window membrane at the base to the helicotrema at the apex.',
    details: [
      'Pressure waves travelling through the cochlea are released into the middle ear through the compliant round window membrane.',
      'Its size and shape vary considerably between individuals and along the spiral.',
    ],
    clinical:
      'The scala tympani is the usual target compartment for cochlear implant electrode arrays, inserted through the round window or a cochleostomy.',
    geometry: {
      status: 'research-informed',
      note: 'Its sectional area follows the human means of Agrawal 2026 at 180–720° (both ends extrapolated), from rounded at the base to a wedge apically, deepest next to the modiolus and shallow laterally (Avci 2014). The exact curve of its floor is illustrative, and its vertical dips and jumps are not modelled. It ends at the round window, which closes it obliquely just past 0°; it does not run on into the hook.',
    },
    references: ['agrawal2026', 'avci2014', 'wysocki1999'],
    defaultDisplay: { visible: true, opacity: 0.28 },
  },
  'basilar-membrane': {
    id: 'basilar-membrane',
    name: 'Basilar membrane',
    group: 'Cochlear partition',
    color: '#ec6b73',
    tissue: 'membrane',
    cutPattern: FIBROUS,
    tonotopic: true,
    summary:
      'The flexible partition supporting the organ of Corti. Its mechanics sort sound by frequency along the spiral (tonotopy).',
    details: [
      'Narrow and stiff near the base, wider and more compliant towards the apex: high frequencies peak basally, low frequencies apically.',
      'Turn on Tonotopy to colour the membrane with the Greenwood frequency-position function and hover it to read the characteristic frequency.',
    ],
    geometry: {
      status: 'research-informed',
      note: 'About 0.13 mm wide at the base to 0.42 mm at the apex, after one human specimen (Liu 2015); the widening is confirmed by Raufer 2020. Drawn 0.03 mm thick (the real membrane is far thinner). It runs 2.38 mm past the round window into the basal hook, and from 180° to 720° its middle lies 0.44–0.63 mm inside the lateral wall, near the means measured in 100 cochleae (0.44–0.63 mm, Agrawal 2026), and closer to it towards the apex, where the canal narrows; the curve and height of the hook are illustrative. Its modelled length, about 34 mm with the hook, lies within the measured human range. Frequencies use the Greenwood (1990) human function applied by relative length along the modelled membrane, hook included.',
    },
    references: [
      'liu2015bm',
      'raufer2020',
      'agrawal2026',
      'helpard2021',
      'pietsch2017',
      'greenwood1990',
      'stakhovskaya2007',
    ],
    defaultDisplay: { visible: true, opacity: 1 },
  },
  'osseous-spiral-lamina': {
    id: 'osseous-spiral-lamina',
    name: 'Osseous spiral lamina',
    group: 'Cochlear partition',
    color: '#ede3cc',
    tissue: 'bone',
    cutPattern: BONE,
    summary:
      'A thin, double-layered shelf of bone projecting from the modiolus that forms the inner part of the cochlear partition.',
    details: [
      'Peripheral processes of spiral ganglion neurons run between its two plates to reach the hair cells of the organ of Corti.',
      'It spans a larger share of the canal width at the base than at the apex.',
    ],
    geometry: {
      status: 'illustrative',
      note: 'A flat plate 0.1 mm thick, as measured (Bom Braga 2023, three bones); its two bony plates are not drawn. It reaches to the basilar membrane, so it also stands for the soft-tissue bridge between the two, and it narrows towards the apex as the membrane widens.',
    },
    references: ['bombraga2023', 'raufer2020'],
    defaultDisplay: { visible: true, opacity: 1 },
  },
  'spiral-limbus': {
    id: 'spiral-limbus',
    name: 'Spiral limbus',
    group: 'Cochlear partition',
    color: '#f2cc8c',
    tissue: 'soft-tissue',
    cutPattern: FIBROUS,
    summary:
      'A thickened pad of connective tissue on the osseous spiral lamina, at the inner edge of the cochlear duct.',
    details: [
      'The tectorial membrane, the gel layer that lies over the hair cells, is anchored to it by its surface (interdental) cells.',
      "In this model Reissner's membrane attaches at its upper lateral edge.",
    ],
    geometry: {
      status: 'illustrative',
      note: 'A low mound on the lamina; its width and height are illustrative, as no human measurement was found. The tectorial membrane hangs from its lateral face; the inner sulcus beside it is drawn as part of the scala media.',
    },
    references: ['andrade2016', 'raufer2019'],
    defaultDisplay: { visible: true, opacity: 1 },
  },
  'organ-of-corti': {
    id: 'organ-of-corti',
    name: 'Organ of Corti',
    group: 'Cochlear partition',
    color: '#f59ea8',
    tissue: 'soft-tissue',
    cutPattern: { kind: 'cellular', scale: 0.01, strength: 0.16 },
    micro: true,
    tonotopic: true,
    summary:
      'The sensory epithelium of the cochlea, on the basilar membrane: the hair cells and the cells that hold them.',
    details: [
      'One row of inner hair cells, the true sensory receptors, sits over the bony lip of the lamina; three rows of outer hair cells, which amplify the membrane’s motion, sit on the membrane itself. Human ears sometimes have a fourth, irregular row.',
      'Between the two, inner and outer pillar cells frame a triangular, fluid-filled space: the tunnel of Corti.',
      'Towards the apex the human organ grows wider and taller, its tunnel wider and its top (the reticular lamina) steeper.',
    ],
    clinical:
      'In a large study of ageing human ears, the loss of hair cells predicted the degree of hearing loss. A cochlear implant bypasses the hair cells and stimulates the nerve directly.',
    geometry: {
      status: 'research-informed',
      note: 'One solid without individual cells. The tunnel of Corti follows the measured human pillar geometry (floor 30–37 % of the basilar membrane’s width, angle between the pillars 58–86°, Giese 2024), and so do the slope of its top (10–29°) and the organ’s width-to-height ratio (2.1–2.6, Jang 2026); each rests on a single specimen. Its absolute width, the shape of its top and the gap left under the tectorial membrane are illustrative.',
    },
    references: ['giese2024', 'jang2026', 'glueckert2005', 'wu2020'],
    defaultDisplay: { visible: true, opacity: 1 },
  },
  'tectorial-membrane': {
    id: 'tectorial-membrane',
    name: 'Tectorial membrane',
    group: 'Cochlear partition',
    color: '#cce0f2',
    tissue: 'membrane',
    // An acellular gel: fine fibrils (collagen), faint.
    cutPattern: { kind: 'fibrous', scale: 0.012, strength: 0.08 },
    micro: true,
    summary:
      'An acellular gel of collagen and tectorins that lies over the hair cells, anchored to the spiral limbus.',
    details: [
      'When the basilar membrane moves, the organ of Corti and the tectorial membrane slide against each other, bending the hair cells’ stereocilia.',
      'In human ears the outer hair cells’ stereocilia leave imprints in its underside, and laterally a fine marginal net holds it to the organ.',
    ],
    clinical:
      'In temporal bones of people with sensorineural hearing loss (after sudden deafness, from genetic causes or ototoxic drugs), it is often deformed, shrunken, detached from the limbus or missing.',
    geometry: {
      status: 'illustrative',
      note: 'Its attachments are sourced (to the limbus, Andrade 2016 and Raufer 2019; to the organ’s lateral edge, Glueckert 2005), but no human width or thickness was found: the thickness is drawn as half the organ’s height. A small gap is left between it and the organ, where in life the stereocilia touch it.',
    },
    references: ['andrade2016', 'raufer2019', 'glueckert2005', 'hayashi2015', 'ishai2019'],
    defaultDisplay: { visible: true, opacity: 0.6 },
  },
  'spiral-ligament': {
    id: 'spiral-ligament',
    name: 'Spiral ligament',
    group: 'Lateral wall',
    color: '#cc9980',
    tissue: 'soft-tissue',
    cutPattern: FIBROUS,
    summary:
      'A band of fibrous connective tissue lining the bony outer wall of the cochlear canal, above and below the cochlear duct.',
    details: [
      'Its cells (fibrocytes) take potassium back up from the fluid around the hair cells and pass it towards the stria vascularis, to be used again.',
      'The basilar membrane is anchored to it on the outer side.',
    ],
    clinical:
      'In cochlear otosclerosis the spiral ligament can become scarred (hyalinized), together with atrophy of the stria vascularis and sensorineural hearing loss.',
    geometry: {
      status: 'illustrative',
      note: 'A crescent on the outer side of the canal, thickest at the partition, and a thin basilar crest reaching in from the lateral wall to the basilar membrane, whose middle thus lies 0.44–0.63 mm inside the wall from 180° to 720°, near the means measured in 100 cochleae (0.44–0.63 mm, Agrawal 2026). The thicknesses are illustrative: no human measurement was found. The spiral prominence is not modelled.',
    },
    references: ['liu2017', 'spicer1996', 'doherty2004', 'agrawal2026'],
    defaultDisplay: { visible: true, opacity: 0.35 },
  },
  'stria-vascularis': {
    id: 'stria-vascularis',
    name: 'Stria vascularis',
    group: 'Lateral wall',
    color: '#c74073',
    tissue: 'soft-tissue',
    cutPattern: { kind: 'cellular', scale: 0.012, strength: 0.16 },
    summary:
      'A thin layer of three cell types, rich in blood vessels, on the outer wall of the cochlear duct.',
    details: [
      'It pumps potassium into the endolymph and creates the endocochlear potential, about +80 to +100 mV: the “battery” that drives the hair cells.',
      'Drawn a few hundredths of a millimetre thick: measured human cross-sectional areas, spread over an illustrative height, give a thickness of this order.',
    ],
    clinical:
      'With age the stria can shrink (strial presbycusis), classically linked to a flat hearing loss; a large human study found, however, that loss of hair cells explains most age-related hearing loss.',
    geometry: {
      status: 'illustrative',
      note: 'A band of constant thickness, from above the spiral prominence up to Reissner’s membrane. Its thickness is roughly true (human strial areas, Kurata 2016, divided by the drawn height); its height is illustrative.',
    },
    references: ['thulasiram2022', 'pillutla2019', 'kurata2016', 'schuknecht1993', 'wu2020'],
    defaultDisplay: { visible: true, opacity: 0.9 },
  },
  helicotrema: {
    id: 'helicotrema',
    name: 'Helicotrema',
    group: 'Fluid spaces',
    color: '#b39ae6',
    tissue: 'fluid',
    cutPattern: PLAIN,
    fluid: 'perilymph',
    summary:
      'The opening at the apex where the cochlear partition ends and scala vestibuli and scala tympani communicate.',
    details: [
      'It allows very slow pressure changes to equalise between the two perilymphatic scalae.',
    ],
    geometry: {
      status: 'illustrative',
      note: 'Represented as the last 25° of the canal without a partition.',
    },
    references: [],
    defaultDisplay: { visible: true, opacity: 0.45 },
  },
  'otic-capsule': {
    id: 'otic-capsule',
    name: 'Otic capsule',
    group: 'Bone & openings',
    color: '#d9c7a3',
    tissue: 'bone',
    cutPattern: BONE,
    solidCutFace: true,
    summary:
      'The hard bone that encloses the inner ear. The cochlea is a spiral tunnel inside it, not a free-floating tube.',
    details: [
      'The modiolus and the osseous spiral lamina belong to the same bony framework.',
      'Most of it forms from a cartilage model that turns into bone (endochondral ossification), before birth and continuing into childhood.',
      'Turn on the section to see the canal as a tunnel in bone; its slider fades the outer shell in and out.',
    ],
    clinical:
      'Otosclerosis, a cause of conductive hearing loss, is a disorder of bone remodelling in the otic capsule.',
    geometry: {
      status: 'illustrative',
      note: 'A shell of illustrative thickness that bulges over each turn and the modiolus, like a snail’s shell. The real capsule merges into the temporal bone without an outer surface of its own. It meets the modiolus without a gap: in the section the two read as one bone. It ends in a flat face just past the tip of the basal hook: the round window niche and the vestibule are not modelled. Basal to the round window bone fills the hook under its partition, and closes round its tapering tip; that taper is illustrative, as in life the scala vestibuli opens into the vestibule there.',
    },
    references: ['declau1989', 'babcock2018'],
    defaultDisplay: { visible: true, opacity: 0.15 },
  },
  modiolus: {
    id: 'modiolus',
    name: 'Modiolus',
    group: 'Bone & openings',
    color: '#dcd1bd',
    tissue: 'bone',
    cutPattern: BONE,
    // One continuous bone with the capsule: in the section they read as one face.
    cutFaceAs: 'otic-capsule',
    summary:
      'The conical bony core around which the cochlear canal winds. It carries the cochlear nerve and the spiral ganglion.',
    details: [
      "The spiral ganglion lies in Rosenthal's canal at the periphery of the modiolus; its central processes form the cochlear nerve.",
      'Its axis defines the z-axis of the consensus cochlear coordinate system.',
    ],
    clinical:
      'Perimodiolar electrode arrays are designed to sit close to the modiolus, nearer to the spiral ganglion neurons.',
    geometry: {
      status: 'illustrative',
      note: 'A smooth core that follows the canal round: beside each turn it curves along the inner wall, carrying the osseous spiral lamina, and rounds under the turn above, narrowing to a point under the apex. Its shape is illustrative. It houses the spiral ganglion and the cochlear nerve; the small channels the nerve fibres take through the bone are not modelled. Where it meets the otic capsule is a modelling choice: in the section they read as one bone.',
    },
    references: ['verbist2010'],
    defaultDisplay: { visible: true, opacity: 1 },
  },
  'round-window': {
    id: 'round-window',
    name: 'Round window',
    group: 'Bone & openings',
    color: '#bf80d9',
    tissue: 'membrane',
    cutPattern: FIBROUS,
    summary:
      'A thin membrane that closes the scala tympani at the base of the cochlea, facing the middle ear.',
    details: [
      'Its membrane bulges outward as the stapes pushes inward, allowing the incompressible cochlear fluids to move.',
      'It is about 2.2 × 1.6 mm, oval and saddle-shaped rather than round and flat. It lies obliquely, at about 28° to the scala tympani, not across it.',
      'Angles in the consensus cochlear coordinate system are measured from its centre (0°). The basilar membrane runs on about 2.4 mm beyond it, into the basal hook.',
    ],
    clinical:
      'Round window insertion is a common, minimally traumatic route for cochlear implant electrode arrays.',
    geometry: {
      status: 'illustrative',
      note: 'Only its centre and the size of its tilt are sourced: centred at 0° (Verbist 2010) and tilted 28° to the scala tympani, the measured mean (Anschuetz 2019). Which way it tilts was not found in text and is illustrative. Its outline is a flat ellipse (illustrative) with the measured proportions (Agrawal 2026); its size, about 1.81 × 1.35 mm, is fitted to the modelled scala tympani, smaller than the measured mean diameters. Its saddle shape, the crista fenestrae and the round window niche are not modelled.',
    },
    references: [
      'verbist2010',
      'anschuetz2019',
      'agrawal2026',
      'atturo2014rw',
      'okuno1988',
      'cornwall2021',
      'escude2006',
    ],
    defaultDisplay: { visible: true, opacity: 0.9 },
  },
  'spiral-ganglion': {
    id: 'spiral-ganglion',
    name: 'Spiral ganglion',
    group: 'Neural',
    color: '#e8c245',
    tissue: 'soft-tissue',
    cutPattern: { kind: 'cellular', scale: 0.035, strength: 0.18 },
    summary:
      "The cell bodies of the hearing nerve's neurons, in Rosenthal's canal: a spiral channel in the modiolus, beside the root of the osseous spiral lamina.",
    details: [
      'It runs only about the first two turns (about 700° from the round window), while the cochlear duct makes about two and a half. In one specimen studied in 3D, the neurons serving the apex lay together in the core of the modiolus.',
      'About 96 % of its neurons (type I) carry signals from the inner hair cells. Their peripheral processes run out through the osseous spiral lamina and enter the organ of Corti through the habenula perforata.',
    ],
    clinical:
      "A cochlear implant's contacts, in the scala tympani, stimulate these neurons directly, and can still be stimulated after the hair cells are lost. The neurons themselves are gradually lost with age (about 100 a year in one human study).",
    geometry: {
      status: 'illustrative',
      note: 'Its angular extent follows human measurements (Li 2021; Danielian 2020). Its distance from the canal and its thickness are illustrative: no human measurement of Rosenthal’s canal’s cross-section was found. Apically it tapers to a coil about 0.2 mm across (one specimen, Li 2025).',
    },
    references: ['li2021', 'danielian2020', 'li2025', 'liu2015', 'makary2011'],
    defaultDisplay: { visible: true, opacity: 1 },
  },
  'cochlear-nerve': {
    id: 'cochlear-nerve',
    name: 'Cochlear nerve',
    group: 'Neural',
    color: '#f2db80',
    tissue: 'soft-tissue',
    cutPattern: { kind: 'fibres', scale: 0.02, strength: 0.14 },
    summary:
      'The central processes of the spiral ganglion neurons, gathered into a trunk that runs down the core of the modiolus and leaves the cochlea for the internal auditory canal.',
    details: [
      'In the internal auditory canal it is about 1 to 1.4 mm across on MRI in adults with normal hearing.',
      'In one specimen studied in 3D, fibres from the apex (low pitches) formed its central trunk.',
      'It carries about 30,000 nerve fibres.',
    ],
    geometry: {
      status: 'illustrative',
      note: 'Its diameter in the internal auditory canal follows MRI measurements (Jaryszak 2009; Kang 2012; Nakamichi 2013). Its shape is illustrative: from the base of the modiolus it fans out towards the spiral ganglion, lobed and twisting with the turns, and tapers upwards. The fibres joining it to the ganglion are not drawn. Below the capsule a short, slightly twisted piece stands for the nerve in the internal auditory canal; the bone of the modiolus’s base, which the fibres cross through small holes, is drawn solid between the two.',
    },
    references: ['jaryszak2009', 'kang2012', 'nakamichi2013', 'li2025', 'spoendlin1989'],
    defaultDisplay: { visible: true, opacity: 1 },
  },
}

export const DEFAULT_DISPLAY = Object.fromEntries(
  COCHLEA_STRUCTURE_IDS.map((id) => [id, COCHLEA_STRUCTURES[id].defaultDisplay]),
) as Record<CochleaStructureId, StructureDisplay>

export function isCochleaStructureId(value: string): value is CochleaStructureId {
  return (COCHLEA_STRUCTURE_IDS as readonly string[]).includes(value)
}
