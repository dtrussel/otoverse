/**
 * Bibliography. `verified` records how the citation was checked; see
 * docs/science/references.md before adding a reference.
 */
export interface Reference {
  id: string
  citation: string
  url: string
  verified: 'bibliographic' | 'values-from-abstract'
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
} satisfies Record<string, Reference>

export type ReferenceId = keyof typeof REFERENCES
