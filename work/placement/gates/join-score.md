# Gate: machine join score (stage 4), rule first

Written 8 Dec 2026 before the score was run on any picture.

## Score
For each shared edge, the join pictures already made for Tuệ's look (1st edition, rounds join-325 ... join7-325:
three 5 x 5 km windows centred on the edge, 400 px each, 12.5 m per px; red edge ticks painted out first). In each
window, a 12 px strip on each side of the edge, 3 px clear of it; each strip's darkness profile along the edge, with
its slow trend removed; the shift (within +-60 px = +-750 m) at which the two profiles agree best (normalised
correlation). A window counts if its best correlation is at least 0.3 and both strips have ink (profile sd > 2 grey
levels); otherwise it is "can't tell". Pair score = median |shift| in metres over counted windows; a pair with no
counted window is "can't tell".
**Flag** = pair score over 150 m. The score sees a tear **along** the edge only; a gap or overlap across it is not
measured (stated as a limit).

## Test
- **Clean joins:** the pairs Tuệ answered y (81). False flags must be at most 10% of the scored ones.
- **Planted tears:** each y pair, the far half of every window moved along the edge by 300 m (24 px) and, separately,
  by 1,000 m (80 px), fixed direction from seed 20261208. Must flag at least 90% of the 1,000 m tears and at least 70%
  of the 300 m tears among scored pairs.
- Tuệ's one n pair and the ten s pairs are reported, not scored for the gate.
- "Can't tell" pairs are counted and reported; they count neither way. If more than 30% of the y pairs are "can't tell",
  the gate fails on coverage.
- **Pass** = all three bars met. **Fail** = any missed. No retuning on these pictures after the run; a changed score is
  a new gate on fresh pairs.
