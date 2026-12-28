import { formatFrequency, frequencyFromBase } from '../domain/greenwood'
import type { ManifestContact } from './manifest'
import type { ReferenceId } from './references'

/** Colour of the contacts on the model: platinum, on every array. */
export const CONTACT_COLOR = '#d9dce0'

/** Angular insertion depth and place frequency of a contact, as shown to users. */
export const contactValues = ({ angle_deg, basilarMembraneFraction }: ManifestContact) => ({
  angle: `${Math.round(angle_deg)}°`,
  frequency: formatFrequency(frequencyFromBase(basilarMembraneFraction)),
})

/** What holds for the contacts of every array; `ArrayContent.angles` says what differs. */
export const CONTACT_NOTES = [
  'Contact 1 is the deepest, nearest the apex. Manufacturers differ in how they number contacts.',
  'The angular insertion depth is counted along the turns from the round window (0°).',
  'The place frequency is what that place on the basilar membrane responds to in a hearing ear, by the Greenwood function. It is neither the frequency an implant’s processor assigns to the contact nor the pitch heard. The spiral ganglion follows a frequency map of its own.',
]
export const CONTACT_REFERENCES: ReferenceId[] = ['greenwood1990', 'stakhovskaya2007']
