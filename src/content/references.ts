/**
 * Bibliography. `verified` records how the citation was checked; see
 * docs/science/references.md before adding a reference. `bibliographic` means only the record
 * was confirmed: any values used were read elsewhere, as for erixon2009, whose turns come from
 * papers citing it (references.md, "Full text not read").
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
    url: 'https://doi.org/10.1159/000095611',
    verified: 'values-from-abstract',
  },
  erixon2009: {
    id: 'erixon2009',
    citation:
      'Erixon E, Högstorp H, Wadin K, Rask-Andersen H. Variational anatomy of the human cochlea: implications for cochlear implantation. Otol Neurotol. 2009;30(1):14–22.',
    url: 'https://doi.org/10.1097/MAO.0b013e31818a08e8',
    verified: 'bibliographic',
  },
  verbist2010: {
    id: 'verbist2010',
    citation:
      'Verbist BM, Skinner MW, Cohen LT, Leake PA, James C, Boëx C, Holden TA, Finley CC, Roland PS, Roland JT Jr, Haller M, Patrick JF, Jolly CN, Faltys MA, Briaire JJ, Frijns JH. Consensus panel on a cochlear coordinate system applicable in histologic, physiologic, and radiologic studies of the human cochlea. Otol Neurotol. 2010;31(5):722–730.',
    url: 'https://doi.org/10.1097/MAO.0b013e3181d279e0',
    verified: 'values-from-full-text',
  },
  greenwood1990: {
    id: 'greenwood1990',
    citation:
      'Greenwood DD. A cochlear frequency-position function for several species — 29 years later. J Acoust Soc Am. 1990;87(6):2592–2605.',
    url: 'https://doi.org/10.1121/1.399052',
    verified: 'bibliographic',
  },
  stakhovskaya2007: {
    id: 'stakhovskaya2007',
    citation:
      'Stakhovskaya O, Sridhar D, Bonham BH, Leake PA. Frequency map for the human cochlear spiral ganglion: implications for cochlear implants. J Assoc Res Otolaryngol. 2007;8(2):220–233.',
    url: 'https://doi.org/10.1007/s10162-007-0076-9',
    verified: 'values-from-full-text',
  },
  avci2014: {
    id: 'avci2014',
    citation:
      'Avci E, Nauwelaers T, Lenarz T, Hamacher V, Kral A. Variations in microanatomy of the human cochlea. J Comp Neurol. 2014;522(14):3245–3261.',
    url: 'https://doi.org/10.1002/cne.23594',
    verified: 'values-from-full-text',
  },
  wysocki1999: {
    id: 'wysocki1999',
    citation:
      'Wysocki J. Dimensions of the human vestibular and tympanic scalae. Hear Res. 1999;135(1–2):39–46.',
    url: 'https://doi.org/10.1016/s0378-5955(99)00088-x',
    verified: 'values-from-abstract',
  },
  agrawal2026: {
    id: 'agrawal2026',
    citation:
      'Agrawal SK, Li H, Spedaliere C, Rask-Andersen H, Ladak HM. The cochlear morphometry compendium: high-resolution synchrotron measurements and normative reference values. J Anat. 2026;249(6):1290–1308.',
    url: 'https://doi.org/10.1111/joa.70175',
    verified: 'values-from-full-text',
  },
  liu2015bm: {
    id: 'liu2015bm',
    citation:
      'Liu W, Atturo F, Aldaya R, Santi P, Cureoglu S, Obwegeser S, Glueckert R, Pfaller K, Schrott-Fischer A, Rask-Andersen H. Macromolecular organization and fine structure of the human basilar membrane – RELEVANCE for cochlear implantation. Cell Tissue Res. 2015;360(2):245–262.',
    url: 'https://doi.org/10.1007/s00441-014-2098-z',
    verified: 'values-from-full-text',
  },
  raufer2020: {
    id: 'raufer2020',
    citation:
      "Raufer S, Idoff C, Zosuls A, Marino G, Blanke N, Bigio IJ, O'Malley JT, Burgess BJ, Nadol JB, Guinan JJ Jr, Nakajima HH. Anatomy of the human osseous spiral lamina and cochlear partition bridge: relevance for cochlear partition motion. J Assoc Res Otolaryngol. 2020;21(2):171–182.",
    url: 'https://doi.org/10.1007/s10162-020-00748-1',
    verified: 'values-from-full-text',
  },
  bombraga2023: {
    id: 'bombraga2023',
    citation:
      'Bom Braga GO, Parrilli A, Zboray R, Bulatović M, Wagner F. Quantitative evaluation of the 3D anatomy of the human osseous spiral lamina using microCT. J Assoc Res Otolaryngol. 2023;24(4):441–452.',
    url: 'https://doi.org/10.1007/s10162-023-00904-3',
    verified: 'values-from-full-text',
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
    verified: 'values-from-full-text',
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
  li2021: {
    id: 'li2021',
    citation:
      'Li H, Helpard L, Ekeroot J, Rohani SA, Zhu N, Rask-Andersen H, Ladak HM, Agrawal S. Three-dimensional tonotopic mapping of the human cochlea based on synchrotron radiation phase-contrast imaging. Sci Rep. 2021;11(1):4437.',
    url: 'https://doi.org/10.1038/s41598-021-83225-w',
    verified: 'values-from-full-text',
  },
  danielian2020: {
    id: 'danielian2020',
    citation:
      'Danielian A, Ishiyama G, Lopez IA, Ishiyama A. Morphometric linear and angular measurements of the human cochlea in implant patients using 3-dimensional reconstruction. Hear Res. 2020;386:107874.',
    url: 'https://doi.org/10.1016/j.heares.2019.107874',
    verified: 'values-from-full-text',
  },
  li2025: {
    id: 'li2025',
    citation:
      'Li H, Glueckert R, Schrott-Fischer A, Staxäng K, Ladak HM, Rask-Andersen H, Agrawal S. The cochlear apex demystified: implications from synchrotron radiation phase-contrast imaging and microscopy for cochlear implantation. J Anat. 2025;247(6):1283–1296.',
    url: 'https://doi.org/10.1111/joa.70001',
    verified: 'values-from-full-text',
  },
  liu2015: {
    id: 'liu2015',
    citation:
      'Liu W, Edin F, Atturo F, Rieger G, Löwenheim H, Senn P, Blumer M, Schrott-Fischer A, Rask-Andersen H, Glueckert R. The pre- and post-somatic segments of the human type I spiral ganglion neurons — structural and functional considerations related to cochlear implantation. Neuroscience. 2015;284:470–482.',
    url: 'https://doi.org/10.1016/j.neuroscience.2014.09.059',
    verified: 'values-from-full-text',
  },
  makary2011: {
    id: 'makary2011',
    citation:
      'Makary CA, Shin J, Kujawa SG, Liberman MC, Merchant SN. Age-related primary cochlear neuronal degeneration in human temporal bones. J Assoc Res Otolaryngol. 2011;12(6):711–717.',
    url: 'https://doi.org/10.1007/s10162-011-0283-2',
    verified: 'values-from-full-text',
  },
  jaryszak2009: {
    id: 'jaryszak2009',
    citation:
      'Jaryszak EM, Patel NA, Camp M, Mancuso AA, Antonelli PJ. Cochlear nerve diameter in normal hearing ears using high-resolution magnetic resonance imaging. Laryngoscope. 2009;119(10):2042–2045.',
    url: 'https://doi.org/10.1002/lary.20516',
    verified: 'values-from-abstract',
  },
  kang2012: {
    id: 'kang2012',
    citation:
      'Kang WS, Hyun SM, Lim HK, Shim BS, Cho JH, Lee KS. Normative diameters and effects of aging on the cochlear and facial nerves in normal-hearing Korean ears using 3.0-tesla magnetic resonance imaging. Laryngoscope. 2012;122(5):1109–1114.',
    url: 'https://doi.org/10.1002/lary.23184',
    verified: 'values-from-abstract',
  },
  nakamichi2013: {
    id: 'nakamichi2013',
    citation:
      'Nakamichi R, Yamazaki M, Ikeda M, Isoda H, Kawai H, Sone M, Nakashima T, Naganawa S. Establishing normal diameter range of the cochlear and facial nerves with 3D-CISS at 3T. Magn Reson Med Sci. 2013;12(4):241–247.',
    url: 'https://doi.org/10.2463/mrms.2013-0004',
    verified: 'values-from-abstract',
  },
  spoendlin1989: {
    id: 'spoendlin1989',
    citation:
      'Spoendlin H, Schrott A. Analysis of the human auditory nerve. Hear Res. 1989;43(1):25–38.',
    url: 'https://doi.org/10.1016/0378-5955(89)90056-7',
    verified: 'values-from-abstract',
  },
  giese2024: {
    id: 'giese2024',
    citation:
      'Giese D, Li H, Liu W, Staxäng K, Hodik M, Ladak HM, Agrawal S, Schrott-Fischer A, Glueckert R, Rask-Andersen H. Microanatomy of the human tunnel of Corti structures and cochlear partition-tonotopic variations and transcellular signaling. J Anat. 2024;245(2):271–288.',
    url: 'https://doi.org/10.1111/joa.14045',
    verified: 'values-from-full-text',
  },
  jang2026: {
    id: 'jang2026',
    citation:
      'Jang SS, Malhotra C, McInturff S, Batts S, Stankovic KM. High resolution, contrast-enhanced X-ray microscopy of the ex vivo human cochlea: technical feasibility and biometric case analysis. Front Neurosci. 2026;20:1838204.',
    url: 'https://doi.org/10.3389/fnins.2026.1838204',
    verified: 'values-from-full-text',
  },
  glueckert2005: {
    id: 'glueckert2005',
    citation:
      'Glueckert R, Pfaller K, Kinnefors A, Rask-Andersen H, Schrott-Fischer A. Ultrastructure of the normal human organ of Corti. New anatomical findings in surgical specimens. Acta Otolaryngol. 2005;125(5):534–539.',
    url: 'https://doi.org/10.1080/00016480510028537',
    verified: 'values-from-abstract',
  },
  hayashi2015: {
    id: 'hayashi2015',
    citation:
      'Hayashi H, Schrott-Fischer A, Glueckert R, Liu W, Salvenmoser W, Santi P, Rask-Andersen H. Molecular organization and fine structure of the human tectorial membrane: is it replenished? Cell Tissue Res. 2015;362(3):513–527.',
    url: 'https://doi.org/10.1007/s00441-015-2225-5',
    verified: 'values-from-abstract',
  },
  ishai2019: {
    id: 'ishai2019',
    citation:
      'Ishai R, Kamakura T, Nadol JB Jr. Abnormal tectorial membranes in sensorineural hearing loss: a human temporal bone study. Otol Neurotol. 2019;40(7):e732–e738.',
    url: 'https://doi.org/10.1097/MAO.0000000000002286',
    verified: 'values-from-abstract',
  },
  khurayzi2021: {
    id: 'khurayzi2021',
    citation:
      'Khurayzi T, Almuhawas F, Alsanosi A, Abdelsamad Y, Doyle Ú, Dhanasingh A. A novel cochlear measurement that predicts inner-ear malformation. Sci Rep. 2021;11(1):7339.',
    url: 'https://doi.org/10.1038/s41598-021-86741-x',
    verified: 'values-from-full-text',
  },
  anschuetz2019: {
    id: 'anschuetz2019',
    citation:
      'Anschuetz L, Alicandri-Ciufelli M, Wimmer W, Bonali M, Caversaccio M, Presutti L. The endoscopic anatomy of the cochlear hook region and fustis: surgical implications. Acta Otorhinolaryngol Ital. 2019;39(5):353–357.',
    url: 'https://doi.org/10.14639/0392-100X-2388',
    verified: 'values-from-full-text',
  },
  helpard2021: {
    id: 'helpard2021',
    citation:
      'Helpard L, Li H, Rohani SA, Rask-Andersen H, Ladak HM, Agrawal S. Three-dimensional modeling and measurement of the human cochlear hook region: considerations for tonotopic mapping. Otol Neurotol. 2021;42(6):e658–e665.',
    url: 'https://doi.org/10.1097/MAO.0000000000003065',
    verified: 'values-from-abstract',
  },
  pietsch2017: {
    id: 'pietsch2017',
    citation:
      'Pietsch M, Aguirre Dávila L, Erfurt P, Avci E, Lenarz T, Kral A. Spiral form of the human cochlea results from spatial constraints. Sci Rep. 2017;7(1):7500.',
    url: 'https://doi.org/10.1038/s41598-017-07795-4',
    verified: 'values-from-full-text',
  },
  atturo2014rw: {
    id: 'atturo2014rw',
    citation:
      'Atturo F, Barbara M, Rask-Andersen H. Is the human round window really round? An anatomic study with surgical implications. Otol Neurotol. 2014;35(8):1354–1360.',
    url: 'https://doi.org/10.1097/MAO.0000000000000332',
    verified: 'values-from-abstract',
  },
  okuno1988: {
    id: 'okuno1988',
    citation:
      'Okuno H, Sando I. Anatomy of the round window. A histopathological study with a graphic reconstruction method. Acta Otolaryngol. 1988;106(1–2):55–63.',
    url: 'https://doi.org/10.3109/00016488809107371',
    verified: 'values-from-abstract',
  },
  cornwall2021: {
    id: 'cornwall2021',
    citation:
      'Cornwall HL, Marway PS, Bance M. A micro-computed tomography study of round window anatomy and implications for atraumatic cochlear implant insertion. Otol Neurotol. 2021;42(2):327–334.',
    url: 'https://doi.org/10.1097/MAO.0000000000002924',
    verified: 'values-from-abstract',
  },
  gibson2012: {
    id: 'gibson2012',
    citation:
      'Gibson D, Gluth MB, Whyte A, Atlas MD. Rotation of the osseous spiral lamina from the hook region along the basal turn of the cochlea: results of a magnetic resonance image anatomical study using high-resolution DRIVE sequences. Surg Radiol Anat. 2012;34(8):781–785.',
    url: 'https://doi.org/10.1007/s00276-011-0896-5',
    verified: 'values-from-abstract',
  },
  kanaris2026: {
    id: 'kanaris2026',
    citation:
      'Kanaris AA, Xiao AY, Biswas E, Lekovic GP, Go JL, Cai SS, Ishii M, House JW, Lopez IA, Ishiyama GP, Ishiyama A. Temporal bone 3D reconstruction and analysis of endolymph volume in Meniere disease. Otol Neurotol. 2026;47(2):e447–e454.',
    url: 'https://doi.org/10.1097/MAO.0000000000004689',
    verified: 'values-from-full-text',
  },
  morita2009: {
    id: 'morita2009',
    citation:
      'Morita N, Kariya S, Farajzadeh Deroee A, Cureoglu S, Nomiya S, Nomiya R, Harada T, Paparella MM. Membranous labyrinth volumes in normal ears and Ménière disease: a three-dimensional reconstruction study. Laryngoscope. 2009;119(11):2216–2220.',
    url: 'https://doi.org/10.1002/lary.20723',
    verified: 'values-from-full-text',
  },
  canfarotta2020: {
    id: 'canfarotta2020',
    citation:
      'Canfarotta MW, Dillon MT, Buss E, Pillsbury HC, Brown KD, O’Connell BP. Frequency-to-place mismatch: characterizing variability and the influence on speech perception outcomes in cochlear implant recipients. Ear Hear. 2020;41(5):1349–1361.',
    url: 'https://doi.org/10.1097/AUD.0000000000000864',
    verified: 'values-from-full-text',
  },
  sola2026: {
    id: 'sola2026',
    citation:
      'Sola AM, Jiam NT, Gilbert M, Helpard L, Limb CJ. High-resolution flat-panel computed tomography analysis of intrascalar position and electrode contact orientation: a feasibility study. Otol Neurotol. 2026;47(3):441–446.',
    url: 'https://doi.org/10.1097/MAO.0000000000004781',
    verified: 'values-from-abstract',
  },
  berg2021: {
    id: 'berg2021',
    citation:
      'Berg KA, Noble JH, Dawant BM, Dwyer RT, Labadie RF, Gifford RH. Speech recognition as a function of the number of channels for an array with large inter-electrode distances. J Acoust Soc Am. 2021;149(4):2752–2763.',
    url: 'https://doi.org/10.1121/10.0004244',
    verified: 'values-from-full-text',
  },
  davis2016: {
    id: 'davis2016',
    citation:
      'Davis TJ, Zhang D, Gifford RH, Dawant BM, Labadie RF, Noble JH. Relationship between electrode-to-modiolus distance and current levels for adults with cochlear implants. Otol Neurotol. 2016;37(1):31–37.',
    url: 'https://doi.org/10.1097/MAO.0000000000000896',
    verified: 'values-from-full-text',
  },
  micuda2024: {
    id: 'micuda2024',
    citation:
      'Micuda A, Li H, Rask-Andersen H, Ladak HM, Agrawal SK. Morphologic analysis of the scala tympani using synchrotron: implications for cochlear implantation. Laryngoscope. 2024;134(6):2889–2897.',
    url: 'https://doi.org/10.1002/lary.31263',
    verified: 'values-from-abstract',
  },
  landsberger2015: {
    id: 'landsberger2015',
    citation:
      'Landsberger DM, Svrakic M, Roland JT Jr, Svirsky M. The relationship between insertion angles, default frequency allocations, and spiral ganglion place pitch in cochlear implants. Ear Hear. 2015;36(5):e207–e213.',
    url: 'https://doi.org/10.1097/AUD.0000000000000163',
    verified: 'values-from-full-text',
  },
  walia2024: {
    id: 'walia2024',
    citation:
      'Walia A, Shew MA, Varghese J, Lefler SM, Bhat A, Ortmann AJ, Herzog JA, Buchman CA. Electrocochleography-based tonotopic map: II. Frequency-to-place mismatch impacts speech-perception outcomes in cochlear implant recipients. Ear Hear. 2024;45(6):1406–1417.',
    url: 'https://doi.org/10.1097/AUD.0000000000001528',
    verified: 'values-from-full-text',
  },
  dhanasingh2021: {
    id: 'dhanasingh2021',
    citation:
      'Dhanasingh A. The rationale for FLEX (cochlear implant) electrode with varying array lengths. World J Otorhinolaryngol Head Neck Surg. 2021;7(1):45–53.',
    url: 'https://doi.org/10.1016/j.wjorl.2019.12.003',
    verified: 'values-from-full-text',
  },
  sanderson2018: {
    id: 'sanderson2018',
    citation:
      'Sanderson AP, Rogers ETF, Verschuur CA, Newman TA. Exploiting routine clinical measures to inform strategies for better hearing performance in cochlear implant users. Front Neurosci. 2018;12:1048.',
    url: 'https://doi.org/10.3389/fnins.2018.01048',
    verified: 'values-from-full-text',
  },
  rau2015: {
    id: 'rau2015',
    citation:
      'Rau TS, Lenarz T, Majdani O. Individual optimization of the insertion of a preformed cochlear implant electrode array. Int J Otolaryngol. 2015;2015:724703.',
    url: 'https://doi.org/10.1155/2015/724703',
    verified: 'values-from-full-text',
  },
} satisfies Record<string, Reference>

export type ReferenceId = keyof typeof REFERENCES
