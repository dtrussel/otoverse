/**
 * Bibliography. `verified` records how the citation was checked; see
 * docs/science/references.md before adding a reference.
 */
export interface Reference {
  id: string
  citation: string
  url: string
  verified: 'bibliographic' | 'values-from-abstract' | 'values-from-full-text'
}

export const REFERENCES = {
  escude2006: {
    id: 'escude2006',
    citation:
      'Escudé B, James C, Deguine O, Cochard N, Eter E, Fraysse B. The size of the cochlea and predictions of insertion depth angles for cochlear implant electrodes. Audiol Neurootol. 2006;11 Suppl 1:27–33.',
    url: 'https://pubmed.ncbi.nlm.nih.gov/?term=Escud%C3%A9+size+of+the+cochlea+predictions+of+insertion+depth+angles',
    verified: 'values-from-abstract',
  },
  erixon2009: {
    id: 'erixon2009',
    citation:
      'Erixon E, Högstorp H, Wadin K, Rask-Andersen H. Variational anatomy of the human cochlea: implications for cochlear implantation. Otol Neurotol. 2009;30(1):14–22.',
    url: 'https://pubmed.ncbi.nlm.nih.gov/?term=Erixon+Variational+anatomy+of+the+human+cochlea',
    verified: 'values-from-abstract',
  },
  verbist2010: {
    id: 'verbist2010',
    citation:
      'Verbist BM, Skinner MW, Cohen LT, et al. Consensus panel on a cochlear coordinate system applicable in histologic, physiologic, and radiologic studies of the human cochlea. Otol Neurotol. 2010;31(5):722–730.',
    url: 'https://doi.org/10.1097/MAO.0b013e3181d279e0',
    verified: 'bibliographic',
  },
  greenwood1990: {
    id: 'greenwood1990',
    citation:
      'Greenwood DD. A cochlear frequency-position function for several species — 29 years later. J Acoust Soc Am. 1990;87(6):2592–2605.',
    url: 'https://pubmed.ncbi.nlm.nih.gov/?term=Greenwood+cochlear+frequency-position+function+for+several+species+29+years+later',
    verified: 'bibliographic',
  },
  stakhovskaya2007: {
    id: 'stakhovskaya2007',
    citation:
      'Stakhovskaya O, Sridhar D, Bonham BH, Leake PA. Frequency map for the human cochlear spiral ganglion: implications for cochlear implants. J Assoc Res Otolaryngol. 2007;8(2):220–233.',
    url: 'https://doi.org/10.1007/s10162-007-0076-9',
    verified: 'bibliographic',
  },
  avci2014: {
    id: 'avci2014',
    citation:
      'Avci E, Nauwelaers T, Lenarz T, Hamacher V, Kral A. Variations in microanatomy of the human cochlea. J Comp Neurol. 2014;522(14):3245–3261.',
    url: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4265794/',
    verified: 'bibliographic',
  },
  wysocki1999: {
    id: 'wysocki1999',
    citation:
      'Wysocki J. Dimensions of the human vestibular and tympanic scalae. Hear Res. 1999;135(1–2):39–46.',
    url: 'https://pubmed.ncbi.nlm.nih.gov/?term=Wysocki+Dimensions+of+the+human+vestibular+and+tympanic+scalae',
    verified: 'bibliographic',
  },
  kurata2016: {
    id: 'kurata2016',
    citation:
      'Kurata N, Schachern PA, Paparella MM, Cureoglu S. Histopathologic evaluation of vascular findings in the cochlea in patients with presbycusis. JAMA Otolaryngol Head Neck Surg. 2016;142(2):173–178.',
    url: 'https://doi.org/10.1001/jamaoto.2015.3163',
    verified: 'values-from-abstract',
  },
  pillutla2019: {
    id: 'pillutla2019',
    citation:
      'Poorna Pillutla SV, Kaur C, Roy TS, Jacob TG. Estimation of volume of stria vascularis and the length of its capillaries in the human cochlea. J Microsc Ultrastruct. 2019;7(3):117–123.',
    url: 'https://doi.org/10.4103/JMAU.JMAU_12_19',
    verified: 'values-from-full-text',
  },
  thulasiram2022: {
    id: 'thulasiram2022',
    citation:
      'Thulasiram MR, Ogier JM, Dabdoub A. Hearing function, degeneration, and disease: spotlight on the stria vascularis. Front Cell Dev Biol. 2022;10:841708.',
    url: 'https://doi.org/10.3389/fcell.2022.841708',
    verified: 'values-from-full-text',
  },
  liu2017: {
    id: 'liu2017',
    citation:
      'Liu W, Schrott-Fischer A, Glueckert R, Benav H, Rask-Andersen H. The human “cochlear battery” – Claudin-11 barrier and ion transport proteins in the lateral wall of the cochlea. Front Mol Neurosci. 2017;10:239.',
    url: 'https://doi.org/10.3389/fnmol.2017.00239',
    verified: 'values-from-full-text',
  },
  spicer1996: {
    id: 'spicer1996',
    citation:
      'Spicer SS, Schulte BA. The fine structure of spiral ligament cells relates to ion return to the stria and varies with place-frequency. Hear Res. 1996;100(1–2):80–100.',
    url: 'https://doi.org/10.1016/0378-5955(96)00106-2',
    verified: 'values-from-abstract',
  },
  doherty2004: {
    id: 'doherty2004',
    citation:
      'Doherty JK, Linthicum FH Jr. Spiral ligament and stria vascularis changes in cochlear otosclerosis: effect on hearing level. Otol Neurotol. 2004;25(4):457–464.',
    url: 'https://doi.org/10.1097/00129492-200407000-00010',
    verified: 'values-from-abstract',
  },
  schuknecht1993: {
    id: 'schuknecht1993',
    citation:
      'Schuknecht HF, Gacek MR. Cochlear pathology in presbycusis. Ann Otol Rhinol Laryngol. 1993;102(1 Pt 2):1–16.',
    url: 'https://doi.org/10.1177/00034894931020S101',
    verified: 'values-from-abstract',
  },
  wu2020: {
    id: 'wu2020',
    citation:
      'Wu PZ, O’Malley JT, de Gruttola V, Liberman MC. Age-related hearing loss is dominated by damage to inner ear sensory cells, not the cellular battery that powers them. J Neurosci. 2020;40(33):6357–6366.',
    url: 'https://doi.org/10.1523/JNEUROSCI.0937-20.2020',
    verified: 'values-from-abstract',
  },
  andrade2016: {
    id: 'andrade2016',
    citation:
      'Andrade LR, Salles FT, Grati M, Manor U, Kachar B. Tectorins crosslink type II collagen fibrils and connect the tectorial membrane to the spiral limbus. J Struct Biol. 2016;194(2):139–146.',
    url: 'https://doi.org/10.1016/j.jsb.2016.01.006',
    verified: 'values-from-abstract',
  },
  raufer2019: {
    id: 'raufer2019',
    citation:
      'Raufer S, Guinan JJ Jr, Nakajima HH. Cochlear partition anatomy and motion in humans differ from the classic view of mammals. Proc Natl Acad Sci U S A. 2019;116(28):13977–13982.',
    url: 'https://doi.org/10.1073/pnas.1900787116',
    verified: 'values-from-abstract',
  },
  declau1989: {
    id: 'declau1989',
    citation:
      'Declau F, Jacob W, Dorrine W, Appel B, Marquet J. Early ossification within the human fetal otic capsule: morphological and microanalytical findings. J Laryngol Otol. 1989;103(12):1113–1121.',
    url: 'https://doi.org/10.1017/s0022215100111156',
    verified: 'values-from-abstract',
  },
  babcock2018: {
    id: 'babcock2018',
    citation:
      'Babcock TA, Liu XZ. Otosclerosis: from genetics to molecular biology. Otolaryngol Clin North Am. 2018;51(2):305–318.',
    url: 'https://doi.org/10.1016/j.otc.2017.11.002',
    verified: 'values-from-abstract',
  },
} satisfies Record<string, Reference>

export type ReferenceId = keyof typeof REFERENCES
