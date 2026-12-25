# Which ear the model is

Question (#5): the generated spiral turns counter-clockwise from base to apex, seen from the apex.
Is that a right or a left ear? Checked on 2026-12-25, in full texts read through PMC.

**Answer: a right ear.** No text was found that states the direction of coiling per side in so
many words. The answer is our inference, by two routes that agree.

## 1. The axes of Agrawal et al. 2026 (agrawal2026, PMC13398783, section 2.1)

> The positive x-axis direction was toward the round window, the positive y-axis direction was
> toward the lateral cochlear wall at 90° angular depth in the basal turn, and the positive z-axis
> was toward the cochlear apex. […] For a consistent orientation and coordinate system across all
> samples, all left ears in the dataset were mirrored in the sagittal plane.

All samples are thus right ears, with x at 0°, y at 90° and z towards the apex. In a right-handed
frame that is a spiral turning counter-clockwise seen from the apex, and it is exactly the OCF
(`docs/architecture.md`, Coordinates). The paper does not say that its frame is right-handed; we
assume the usual convention.

## 2. Cross-check from the position of the facial nerve (khurayzi2021, PMC8016924)

The paper puts the facial nerve's closest approach to the basal turn "at around 270° of angular
depth", and names the "superior segment of the basal turn" as the part near its labyrinthine
segment. So 270° lies superiorly, and 90°, opposite, inferiorly: from the round window the basal turn
first descends. The rest is general anatomy, not taken from a source here: the apex points
laterally and forwards, and the round window lies at the back of the basal turn. Looking at a right
ear from its side, with the front to the viewer's right, the turn then runs from the back (left)
down, to the front (right) and up: counter-clockwise.

## Not used

Two abstracts (PMID 3364540, PMID 17408675) advise turning an electrode anti-clockwise in the right
cochlea and, the first, clockwise in the left. That is the roll of the electrode about its own axis,
not the direction in which the cochlea coils.

## Consequences

- The generated model is labelled a right ear, and stays the default, so existing links and
  pictures keep their meaning. The left ear is its exact mirror image (ADR-0006).
- Real ears of one person are not exact mirror images, and no measured left–right difference is
  modelled.
