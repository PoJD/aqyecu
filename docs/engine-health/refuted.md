# Engine health — refuted hypotheses and answered questions

The companion of `open.md` and `evidence.md` (one file until 27/12/2026: **an
entry here that names a symptom or a hypothesis of `open.md`'s means the text
that is in `evidence.md` now**). **Every idea about this engine that was
put forward and then settled against**, with what settled it, and the
questions that were simply answered. It exists because each entry here was a
plausible idea once, and plausible ideas come back: read this before
proposing a cause.

The same two rules as [`docs/firmware/refuted.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/refuted.md), which covers the firmware, the board and
the toolchain: **only settled things go in**, and **nothing is deleted**. If
new evidence un-refutes an entry, say so inside the entry and move the
hypothesis back to `open.md` and `evidence.md`.

The entries are short on purpose. The full reasoning behind them was the
long version of `open.md`, which is in git:
canfuel's [`7c69883:docs/engine-health.md`](https://github.com/PoJD/canfuel/blob/7c69883/docs/engine-health.md).

**Strength of each refutation**, because they are not all equal:

- **measured** — a measurement on this car contradicts it
- **replaced** — the part was replaced and the symptom stayed
- **argued** — a measurement makes it very unlikely, but does not exclude it
  outright. Say what would revive it

---

## A. Causes of the idle stumble and the misfires

### A1. "The old injectors were dribbling, and that is the idle fault" — replaced

**Believed:** for most of the investigation; the leading explanation after the
burned-through converter, the −4.7 % idle trim and the cold overrun burble.
**Refuted by:** four new Bosch injectors (23/9) and the stumble and the
misfire counter both stayed (post-repair drive, 24/9).
**What survives:** the old injectors probably did cause part of the bad
cold start (C3). *Until 4/10/2026 this read "the old injectors probably
did cause the cold-overrun burble and part of the bad cold start (C1,
C3)": the burble is back on the new ones, warm (C1, `open.md` S14).* They were never bench-tested; they are
kept, but **not labelled by cylinder** (this said "labelled" until
28/9/2026). By inspection at removal, cylinder 1's nozzle was the dirtiest and
cylinder 4's the cleanest (*owner*, numbering confirmed 28/9/2026); the loose
injectors can no longer be matched to those cylinders.

### A2. "Fouled plugs or tired leads" — replaced

Plugs and leads new on 17/9, misfires unchanged. The old plugs were worn out
after ~1,500 km, one visibly worse than the rest — **from which cylinder is
not known**, since they were not labelled. (This said "1 and 4 the worse pair"
until 28/9/2026; nothing recorded that pair. See A9.)

**The gap** (*the owner's question*, 2/11/2026: never measured, taken as
set in the box). How it would act (*general*): a gap closed up leaves a
small flame kernel that the thin, diluted idle charge lights badly — an
idle misfire; one opened up needs more voltage and fails under load
first. **Why it is not the idle** (*reasoned*): three sets from three
sources — Dakuma's of 17/9, NGK's box of 10/10, VW's of 21/10 — all the
same `BKUR6ET-10`, whose `-10` is NGK's code for a 1.0 mm gap set at the
factory (*general*), and the idle the same on every one of them (S1);
one wrong box is possible, three are not. And the `T` is NGK's code for
three ground electrodes, a plug made to be fitted as it comes, not bent
(*general*). Measuring one with a wire gauge would cost the plenum off
again for a doubt this small; not done. **3/11 evening, asked again by
the owner**, after `43` named cylinder 3 (`evidence.md` S1, *Every stroke
named*: 3 the weak one at every warm idle on record): the three-boxes argument covers a set, not **one plug on 3**
closed up in the fitting or knocked on the way in, which would act on
that cylinder alone; *reasoned*. Still not measured; it would be read
with plug 3 itself whenever the plenum comes off (`open.md` H13); no
plug change for now (*the owner*, 3/11).

### A3. "The ignition coil" — replaced

New in 6/2026, and the idle misfires outlived it. (The historical full-load
misfire it was changed for is gone — C4.)

**One form of it came back and was set aside, 17/12/2026, at the owner's
decision**: a leak on one end of the new coil's secondary, proposed for
what moves between cylinders 2 and 3 alone (`evidence.md` S1, *2 against 3,
minute by minute*). **The owner**: every part of the spark's path is
new, and the trouble was there before this coil — so the leak would
have to be on two coils. The test (leads 2 and 3 exchanged on the
towers, one captured drive; predicted 3 down by about 12 points and 2
level) was declined and never run: **settled by the history, not
measured.** Not read by it: the stroke-by-stroke picture exists only
since 24/9, on the new coil; what is known from before it is the idle
misfiring as the owner knew it.
**As it stood in `open.md` H4 when it was set aside:**

> **The coil's two ends** (S1, *2 against 3, minute by minute*; *the
> owner's* question why one of 2 and 3 goes down as the other comes
> up). This entry set the coil aside because "its coil output also
> fires 2, the strongest" — which takes a fault at the coil to weaken
> both plugs alike. **It need not** (*general*): a twin-spark coil's
> secondary has plug 2 on one end and plug 3 on the other, in series
> through the head, one firing with its centre electrode negative and
> the other positive; a leak to earth on one end — in the coil's tower
> or its casting — takes the spark from that end's plug and lets the
> other fire through the leak without the second gap. That gives one
> cylinder of the pair down, its mate not, on no other cylinder, coming
> and going with heat and damp, and answering fuel (a richer charge
> lights from a weaker spark). **For**: the exchange between 2 and 3
> alone on five stops of thirteen; 3 the weak one through three sets of
> leads and plugs, which leaves what they plug into; the coil
> is the one of 25/6/2026, never changed since. **Against**: the larger
> charge of the A/C helps 3 at once, where a spark short of voltage
> gets worse; no fault stored for a pair of cylinders; the idle is
> better with the electrical loads on; the towers and leads never
> watched in the dark (*Kept for later*). Weak, and not ranked on it:
> the ranking is unchanged. **The test costs a minute and no tool**:
> leads 2 and 3 exchanged on the coil's towers (they stand side by
> side, the coil fires both at once, so the engine runs the same) and
> one captured drive by the protocol — `plan.md` Part 2, *Leads 2 and
> 3 exchanged on the coil*.

### A4. "A per-cylinder mechanical fault: burnt valve, broken rings, head gasket between cylinders" — measured

**Refuted by:** compression 12 bar, even on all four (garage, 17/9). The
evenness is the result; the absolute figure is weak. **Does not cover** a valve
that seats at cranking speed but not on a hot idle — that is H1 in
`open.md`, and a warm leak-down test is its test. **Weaker than it reads**
(4/11): VW allows 10–13 bar new and **3 bar between cylinders**, the reading
was cold, cranking, in whole bar, and taken on 17/9, before the cleaner,
S18 and the deposit on 3 seen breaking up — so it excludes a gross loss and
nothing finer.

### A5. "One bad cylinder dominates the idle roughness" — measured

**Refuted by:** the per-cylinder periodogram of engine speed (`idledips.py
--cylinders`). The period-4 line is just as strong in the smooth recordings as
in the rough ones (13.4× against 13.1×), and the four phase slots differ by
3.5–5.9 rpm with no consistent outlier. The unbiased per-cylinder spread
(`sd_true`) is 1.95 rpm rough against 1.09 smooth, a weaker separation than
the idle grade gives, and confounded with temperature.
**Limit:** four cylinders equally bad leave nothing periodic, so "all four
together" is neither confirmed nor refuted.
**Partly un-refuted, 9/10/2026** (`evidence.md`, *Naming the cylinder*,
*What the dip shares said, and what stands*). The slot **means** still show no outlier, and that
stands. But the **dips** — the events this hypothesis was about — keep to
one slot: 256 of 720 pairs of dips in one phase-intact run fall on the same
slot, against a quarter by chance (p ≈ 2×10⁻¹⁰). A cylinder that stumbles
on a few per cent of its strokes hardly moves its mean, which is why the
periodogram could not see it. Not "dominates" — roughly 45 % of the dips on
one cylinder, by a model fit — but not four alike either. Back in
`open.md` as the question `plan.md` step 3.5 answers. **17/10/2026**:
the pair figures above were read on runs seconds long and run high; on
minutes-long runs the dips put about two thirds on **two** neighbours in
the firing order, and on `31`, where the cuts name the slots, those are
cylinders 4 and 3 (then `open.md`, *One cylinder or two*; withdrawn
12/11, below). Still not four
alike, and still no outlier in the means. **5/11: an outlier in the
means after all, once the cuts name the slots** (`evidence.md` S1, *A steady
pattern over the cylinders*): warm, on `31` and `43`, 3 and 4 give 3–4 %
of a stroke less and 2 about 6 % more, and the pattern is about a third
of `IdleHealth`; the unnamed slot means could not show it because their
phase is lost between runs. **12/11: one cylinder after all, and it is
3** (`evidence.md` S1, *Every stroke named*; `tools/cylscan.py`): with a
stroke count that does not slip and the crank wheel's own alternation
taken out, **3 gives 10–20 % of a stroke less than the mean at every
warm idle since 24/9, has 35–77 % of the weak strokes and 80 % of
014's rises since the VW leads**; 4 is level warm. The dip shares
above ("two thirds on two neighbours", "4 and 3", "3 and 4 give 3–4 %
less") came from a count that slipped with the alternation left in,
which read 4 low and 3 high; the tools behind them were removed 12/11.
"Dominates" still overstates it — the common part is most of
`IdleHealth` — but the outlier this entry denied is there.

### A6. "The evaporative purge" — measured

Block 070: TEV OK, lambda deviation 0.0 %. Also purge runs warm, while the
stumble was worst mid-temperature and present cold. *(9/10/2026: the
stumble is in fact roughest cold and present warm — `open.md` S1. The
refutation stands on block 070.)* *(24/10/2026: **partly reopened.** 070 commands the
valve open and reads the response, so it shows a valve that **opens**; it
cannot show one that **seals** without power, and 0.0 % says only that the
canister gave nothing at that moment. A leaking valve is back in `open.md`
as **H16**, for the rich idle trim and S19, not for the stumble. For the
stumble the refutation stands, on other grounds now: a dip is one firing,
and vapour reaches all four as an even flow — H16.)*

### A7. "A large intake (unmetered) air leak" — argued

**Refuted by:** the idle trim reads −3.1 %, slightly rich, on the new MAF. A
leak big enough to misfire a cylinder, and the misfires themselves (oxygen
through an unburnt cylinder), would both push it positive: one runner
leaking dilutes to a quarter at the one sensor, but a cylinder has to run a
long way lean before it misfires. **A small leak at one runner is not excluded** and is
H3 in `open.md`. *(25/10/2026: **stronger since.** P0172 stored on 24/10
says the ECU ran out of room taking fuel *away*, and VW's evaluation of
032 for this engine reads unmetered air from **high** idle values, never
low (`vcds.md`, block 032). A small leak still hides if a larger rich
source outweighs it: the trim is their sum.)*

### A8. "The secondary-air combination valve or N112 open at idle — air or exhaust between intake and exhaust (an uncontrolled EGR)" — measured

**Refuted by:** two owner tests on 25/9. Test 1: pump hose pulled off the valve
at a warm running idle, nothing pulsed out — the valve seals. Test 2: the thin
hose between N112 and the valve pulled off, cold — neither end passed air, and
the ECU set a secondary-air fault, which is the system behaving as designed.
From the owner's photographs the small hose on the valve runs to a second
module with its own connector, read here as N112 (SSP 233 p. 20 diagram);
its part number was not legible. The P0411 of 11 August was a hose that
came off during the heater work, refitted since.
**Test 3, owner-reported 27/9/2026:** the line from N112 to the valve pulled
off at a running idle — the state of every August recording — and
`IdleHealth` did not change. Date and oil temperature not noted. It closes
the one route by which the refitted line could have made September's idle
worse than August's (`open.md` S1).

### A9. "Plugs 1 and 4 worse means injectors 1 and 4 were leaking" — argued

**Weakened past use.** The AQY has two twin-spark coils (SSP 233 p. 5), so 1
and 4 share one coil output and its leads; the old coil was probably original
and those plugs spent 3½ of their 4 years on it. Cylinder 4's old injector had
the cleanest nozzle. **The pair names a coil output, not two injectors.**

**Premise withdrawn, 28/9/2026:** the old plugs were never labelled by
cylinder, so "plugs 1 and 4 worse" was never an observation — only that one
plug was worst, and not which. The entry stays refuted; there is now no pair
for either reading to explain.

### A10. "Knock control is causing the idle stumble" — measured

No retard on any cylinder at idle in either knock log (0 of 443 idle samples
on 24/9), and group 026 sits at its floor at idle. The ECU changes nothing at
idle on account of the knock sensors, and misfire detection uses crank speed.

### A11. "The MAF swap made the idle worse" — measured

It came from the 014 counter, which read more at the hot idle after the swap.
**Refuted by:** engine speed. Dips at a standstill idle fell 51–65 % at every
oil temperature band; the counter was counting five to fifty times more per
dip. The ruler changed, not the engine. Dips a minute at a standstill idle,
morning (old MAF) → afternoon (new MAF): 22.1 → 10.9 at 57–84 °C of oil,
14.5 → 5.1 at 84–92 °C, 21.4 → 8.7 at 92–111 °C.

*Added 3/10/2026 — why the ruler changed, reasoned rather than measured:*
in Bosch's misfire detection the roughness threshold depends on load
(`vcds.md`, block 014, *What the number is*), and this ECU computes load
from the MAF. The new MAF reads less air than the over-reading old one
(C2), so a lower load, a different threshold, and the same dip crossing
it more often.

### A12. "Misfire detection's 20 % load threshold masked the morning's misfires" — measured

Real in kind, small in size: re-running the morning as if on the new MAF
loses at most a tenth of detection time. It does not explain the change of
counts per dip.

### A13. "The exhaust leak behind the converter affects the mixture or causes misfires" — argued

The rattling joint is downstream of both lambda probes, so nothing drawn in
there reaches either probe; this ECU meters fuel from the MAF's air mass, so
back pressure does not move the fuelling; and a leak outside the cylinder does
not stop it firing. Tightening the clamp did not move `IdleHealth`.

### A14. "A contaminated fuel supply is still feeding the injectors" — measured

Lines from the tank flushed with the filter off, and through the new filter:
clear petrol at every stage (23/9). The filter that came off was sound. The
older chain (dirty tank → holed filter → spoiled injectors) is **unresolvable
now**: the tank's replacement date is unknown and the old injectors went
untested. Parked, not refuted. *Added 10/10/2026* (*owner*): until the
summer of 2026 the tank held fuel about three years old, from before the
lay-up — a plausible source for what spoiled the old injectors, and not
one that is still there: the lines ran clear on 23/9.

### A15. "The crankcase ventilation or the cover gasket causes the idle" (`open.md` H9) — measured

**Believed:** 26/9/2026, when oil was found at the back of the head: a
breather or a cover joint open to the outside lets the crankcase draw air
past the MAF at idle.
**Half right, and settled for the idle.** The cover gasket *was* S10's
leak — first a hardened original, then a wrong part with an open arch —
and it is repaired (`open.md` S10, closed). But the breather was replaced
on 2/10 and the cover sealed with the right gasket on 4/10, and the
misfires were still counted that day, on a joint that stayed dry hot and
cold. **What is left of it** — the original breather hose and its plastic
connector — is an ordinary unmetered-air point, H3's, and the intake
smoke test covers it (`plan.md` step 2a). **What would revive it:** smoke
at the breather's own seat or the new gasket's joint.

**The original breather hose seen off the car, 12/10/2026** (*owner,
photographed*: `photos/breather-hose-2026-10-12-*.jpg`): `06A 103 493 N`,
its larger end on the breather, its cuff on the intake hose behind the
MAF (*owner*). **The cuff's moulding seam has opened into a split at its
end**, the cuff's edge is torn in places, the outside of the bend by the
tee is crazed, and the inside carries oil and deposit — **a black,
sticky layer about 0.5 cm deep round the inside, oil with dust or other
dirt, not oil alone** (*owner*, 12/10/2026). Where the dust came from
was not established; the airbox crack let unfiltered air in ahead of
the MAF, and this hose's cuff sits in that stream (*reasoned*, not
shown). A split under a
clamp can open with heat and movement. **It does not revive this
entry**: the cuff sits on the intake ahead of the throttle, at
intake-pipe pressure, where a split draws little at idle (*reasoned*, as
C9), and whatever it draws reaches all four cylinders alike. **Blown
through with the far end stopped, it holds** (*owner*), so the split
seam does not go through. **Replaced with a new one all the same**
(*owner's decision*, 12/10/2026): cleaning would not take out years of
deposit inside, and the hose is worn. *This entry first said it was
kept and cleaned, a new one being too slow to come.*

---

## B. The cylinder 4 knock window

*17/12/2026: "cylinder 4" in this section is 020's and 026's field 4,
which by the ECU's code is **cylinder 2's**, on G61 with cylinder 1
(D21, *Which cylinder a field is*; the code taken as it
stands, the owner). The entries are left as written, by field. B1's
neutral test settles 026's level with no load (S5); the retard under
load is read as knock since 17/12 (D21, *The whole map by
cell*).*

### B1. "Cylinder 4 really knocks" — measured

**Refuted by:** the neutral test (25/9). Standing in neutral with a tenth of
full-throttle air, cylinder 4's 026 voltage still reads 40–70 % above cylinder
1 above ~2700 rpm. Knock needs cylinder pressure (*general*). Also argued
against by 100-octane fuel, five points above the RON 95 SSP 233 specifies.
**Not excluded:** a little real knock at full throttle on top of the noise;
the retard is within VW's 0–15 °CA either way.

### B2. "Cylinders 1 and 4 reading twice 2 and 3 means something wrong in both" — measured

The pair is the crank-symmetric one: pistons 1 and 4 move together, so a noise
once per crank revolution lands in both windows. The ratio is the same fired
and unfired, at every speed. How this engine's sensors hear its crank, not a
fault. Only 4's excess over 1 was open, until 27/12 (D22, S5). **17/12/2026, read in
the code** (`ecu/README.md`, *Knock control*): 026's fields 1 and 4 are the
two knock slots on sensor 1 and fields 2 and 3 the two on sensor 2 — the
split is the two sensors, each with its own level and gain, whichever
cylinders the fields are (by the code 1 and 2 against 3 and 4, not 1 and 4
against 2 and 3). Still no fault; the reason given above is superseded.

### B3. "An exhaust leak ticking at cylinder 4's runner is what knock control hears" — measured

A leak needs exhaust pressure, and the excess is there with the throttle shut.
A crank-locked puff stays in one window at every speed, while the excess moves
to cylinder 1 above ~3350 rpm. And tightening the rattling clamp left it
unchanged.

### B4. "The rattling clamp under the driver's seat is the cylinder 4 noise" — measured

Same engine speed, so worth testing. Clamp tightened, neutral 026 holds
repeated (`vcds/vcds-neutral-026-003-clamp.csv` against
`vcds-neutral-026-003.csv`): cylinder 4 still 25–60 % above cylinder 1 at the
same speeds.

### B5. "The camshaft sensor G40" — argued

SSP 233: on a G40 fault the advance is retarded for all cylinders as a
precaution. One cylinder retarding is not that.

### B6. "A dead or open knock sensor" — argued

It would set a fault code and retard all cylinders to be safe. No code, and
three cylinders read zero retard.

### B7. "Injector 4's click, coupled into the block while only it was seated, is what knock control hears" — measured

**Believed:** 27/9–9/10/2026 (C42, H5): every knock log was taken
while only cylinder 4's injector was fully home, and a rigidly coupled
injector's click would reach the sensor strongest. **Refuted by** step 2c,
9/10/2026, the first knock log with all four seated
(`vcds-step2c-020-026-003.csv`, `30_step2b_z1.txt`): 020 retarded
**cylinder 4 alone** while driving — 9.5 % of samples, up to 13.5 °CA,
against 2.1 % and 5.2 °CA on 25/9, on a harder drive (to 6,010 rpm) —
with cylinder 1 at five samples above 4000 rpm and 2 and 3 at zero; and
in the neutral holds 026 still read cylinder 4 **19–28 % above cylinder 1**
from 1400 to 3350 rpm (the 25/9 holds 25–57 % by the same cut), handing
over to cylinder 1 above ~3350 rpm as before. Neither moved nor spread.
**Not excluded:** that seating 1–3 took some of S5's excess away, which the
smaller ratio would allow; it did not take it off cylinder 4.

---

## C. Other things that were suspected and are settled

### C1. "The ECU does not cut fuel on a cold overrun, so the cold burble was commanded fuel" — measured

**Refuted by:** `coastscan.py` on `19_postfix_drive_z1`: the first coasts of the
morning, on oil at 21–33 °C, cut the injectors 1.20–1.34 s after the lift
exactly as warm: in `17_drive_property_z1` the four warm cuts shut
1.19–1.30 s after the lift and gave fuel back at 1700–1754 rpm. So the burble was fuel arriving with none commanded — the old
injectors — and it has not been heard since. Gap: coolant below ~60 °C, the
first two minutes of driving, has no coast recorded.

**Un-refuted in part, 4/10/2026** (`open.md` S14): the measurement above
stands — the ECU does cut fuel cold — but **the conclusion drawn from it
does not.** The owner hears the same sound, warm, on the new injectors,
on a downshift without a blip, one to two seconds after the clutch comes
up. The cut comes 0.78–1.39 s after the *pedal*, so that can fall before
it, where the bang is a fuelled charge that did not fire rather than
fuel nobody commanded. "The old injectors, and not heard since" was
wrong on both counts.

### C2. "The rich trim is from new injectors of a different flow class, from fuel in the oil, from a leaking seat, or from rail pressure" — measured / argued

**Answered: it was the MAF.** Swapping it took the trim from −16.4 / −13.3 %
to −3.1 / +4.7 % and air per commanded fuel back to August's value.
Separately: old and new injectors are the same part (`06A 906 031 C`, Bosch
`0 280 155 791`); fuel in the oil would need most of a litre of dilution and
the dipstick smelt of nothing; a seat leak is additive and the error was
multiplicative. **Rail pressure was never measured** — it is simply no longer
needed to explain the trim. It survives for the cold start as H7.

**What is known about the old MAF, and what is not** (*the owner's
question, 11/10/2026*). The over-read rests on **one morning**: the
drive of 24/9 on the new injectors, compared with the new MAF the same
afternoon. **The same MAF had 032 at −5.5 / 0.0 % on 20/8 and −4.7 / +1.6 %
on 10/9** — fine (*this said "in August" for the second, until the
owner's photo dated it*).
So either it began to over-read between August and 24/9, or it already
did and the old injectors were delivering correspondingly less fuel per
millisecond, which hid it (*reasoned*: air per commanded fuel is the MAF's
error times the injectors' flow, and both changed that week). The data
cannot tell those apart, so **"the old MAF always over-read" is not
established**. And **an over-reading MAF is not a rich engine** while the
lambda loop is in control: a trim of −16 % is the ECU taking that fuel
back out, keeping the mixture at λ = 1 (*general*). It could have run
rich only where the loop is not in charge — warm-up before the probe is
hot, and after a battery disconnect until the trims were learned again.

**What the bus says about the old MAF — 11/10/2026** (*the owner asked
for more*; `tools/fuelratio.py`). The ECU's fuel counter (0x480) divided
by the injection byte (0x288 b6) integrated over the strokes, at a warm
standing idle. ~~A reading of how much the ECU takes away from the fuel
its MAF asks for~~ — *refuted the same day by the injector cuts of `31`:
both fields carry the lambda correction, so the ratio is not it.* What
is left is that the two fields part only on that morning, on the old MAF,
and why is not known:

| warm standing idle | MAF | injectors | ratio |
|---|---|---|---|
| August, `09`, `11`, `12` | 2018 | old | 0.30–0.32 |
| 24/9 morning, `19`, the first 35 min | 2018 | new | 0.27–0.29 |
| 24/9, the end of `19` and all of `20`, after the full-throttle pulls | 2018 | new | **0.20–0.23** |
| every capture since, `24`–`31`, hard drives included | new | new | 0.30–0.34 |

VCDS 003 agrees, at the same throttle plate (2.2°): **the old MAF read
3.5 g/s at a hot idle early in `19` and 4.75 g/s at its end**, against
about 3.2–3.3 on the new one. The fuel per intake stroke on the counter
did not move — 11.7 µl in `19`, 11.3 in `20`, 11.4 in `24`. **Same fuel,
same throttle, a third more air on the gauge.**

*Reasoned* (from the VCDS air and the counter, not from the ratio):
**on 24/9 the old MAF over-read, by about a third on the hot idle after
hard driving** — it drifted with heat — while the lambda loop kept the
fuel where it belonged; the counter carries the loop's correction (the
cuts of `31` show it), so the same fuel per stroke is the same mixture. The new one does not drift
(`28` and `30` are hot idles after hard drives). **August reads normal**,
and cannot say more: either the sensor was still fine, or the old
injectors' under-delivery cancelled it; and no August capture has a hot
idle after hard driving, which is where the fault showed. The second
reading has one thing for it: **it explains why the trims appeared the
day after the injectors** without a coincidence — new injectors that
deliver what they are told uncover a MAF the worn ones had been hiding.

**Why it was the MAF and not the injectors** (*the owner's question,
11/10*): the injectors were already in for the morning drive, and **the
same injectors** gave −16 % in the morning and −3 % in the afternoon,
with the MAF the one part changed between. And the injectors did not
calm the idle either — the morning, the first drive on them, is the
roughest warm idle on record (S1).

**What it does not explain is why the dips halved with the new MAF.**
*Read 28/11 in C46 (H23): the old
meter's idle hunted about 60 % more at the governor's 0.8 Hz with the
same relative swing of the fuel, and the ECU's idle torque byte stood
twice as high — the meter reached the idle through the governor's model;
the first candidate below (the lambda loop's swing) is answered against
by it.*
The fall held: standing warm idle, dips a minute by oil band
(`dipcontext.Capture.dips()`), 13–19 on the old MAF (`19`, `20`) and
6–14 in every capture since (`24`–`31`). **Everything else the bus and
VCDS show of a dip is the same on both sensors** (11/10/2026): the
fuel per stroke; the dip's depth and shape, and the trim before it
(`dipcontext --profile`, `19` against `26`–`31`); the injection byte's
spread within 2 s and its wander within 10 s; VCDS's scatter of the
air; the advance at a warm idle (0.8–1.5° on both). And the dip rate
inside `19` did not follow the size of the correction. So the old MAF
changed **how often** the margin was crossed and nothing visible about
**how**. Two candidates, *reasoned*, neither shown:
- **the lambda loop's swing scaled up.** The correction multiplies the
  fuel the MAF asked for (*general*), so with the base a tenth to a
  third too large, a swing of the same few per cent is that much larger
  in real fuel — a deeper lean swing, which is where the dips sit
  (S1, *What comes before a dip*). It needs the probe on the scope
  (H11 test 2) to see.
- **the load the ECU computes from the MAF** feeds the idle governor's
  torque model and the misfire thresholds — and 014 did count
  differently after the swap (A11).
Neither excludes a third: the swap took the intake hose off and on. **A test, if wanted:** the 2018 unit is kept; refitted
for one session (hot idle, a hard drive, hot idle, VCDS 002 and 033) it
says whether that sensor drifts with heat or the morning had another
cause. *(28/11: the unit is thrown away, the owner; the test cannot be
made — C46 (H23).)*

**28/11, read again: how a meter can reach the idle at all** (*the
owner's question*: a meter's steady error the loop corrects, so what of
the idle could it make — a flicker, as G62 gave with oil in its plug?).
*Reasoned*: **a steady offset** is learnt away (032) and leaves the
idle as it was; **a drift** — an error that moves within a drive — is
chased by the loop, which always lags it, so the mixture swings about
λ = 1; **a flicker** — a contact that breaks and makes within strokes —
gives each stroke a different fuel, which the loop is far too slow to
follow. Only the last two can touch the idle's smoothness, and only on
all four alike (one meter); none can pick cylinder 3.
**The bus, 0x288 b6** (the injection time, 0.08 ms a bit, about 2.3 %
of the idle's pulse, every 10 ms; every warm standing idle with the A/C
off, oil at 85 °C or more, pedal at rest, of `19`, `20`, `24`, `26`,
`28`, `30`–`32`, `40`, `42`, `44`, `47`, `49`–`55`; each sample against
its own two-second median; *an ad-hoc script, not kept*):
- **The old meter's injection time a good third longer** (b6 51–53
  against 33–39 on every capture since), the base it computed from its
  own high reading.
- **No flicker on either meter**: the sample-to-sample scatter 0.8–0.9
  bit on the old, 0.5–0.9 on the new — **1.4–2.4 % of the pulse on
  both**, the same share; samples two bits or more off their median 7–21
  % on both. **Nothing changed with 8y** (`54` 0.78, `55` 0.76) either.
  What scatter there is goes mostly with engine speed — a dip's slower
  stroke takes more air per stroke, and b6 follows it within 0.1–0.3 s
  (r −0.15 to −0.36), the physics of air per stroke, not the meter.
- **A drift on the old meter, none on the new**: the old read 3.5 g/s
  early in `19` and 4.75 at its end (above); the new one's minute
  medians at a 28-minute warm stop (24–25/11) stay 2.92–3.33, with the
  loads, and the live regulation at every warm stop since stays within
  half a point (`lambda-adaptation.md`, *How it learns*).
- **What the old meter's going changed** (`evidence.md` S1, *Before and
  after each repair*): the grade 113 → 91, the dips halved, **cylinder 4
  up from −9 to −4 % and the others' weak strokes halved — and the
  common part not at all (3.3 → 3.2 rpm rms), nor 3**. And b6's coupling
  to engine speed was stronger on the old meter (−0.35 against −0.15 to
  −0.25 since).
**Read** (*reasoned*): **the old meter drifted with heat**, so the loop
was chasing a moving base all the way through a hot idle: larger lean
excursions, crossing the margin on the weaker cylinders (4 beside 3)
more often — the dips — without making every stroke uneven. That is
C2's first candidate, the loop's swing, given its cause. **The new
meter shows neither drift nor flicker** at the bus's resolution (a
flicker under about 2 % a stroke, or one the ECU filters within a
stroke, would not show), before 8y and after it, so it is not the
common part's source on this evidence; what is left of it is M2's
steady offset (`lambda-adaptation.md` O9), which reaches 032, not the
idle.
**And not one cylinder's fuel** (28/11, *the owner's question* — could
something about the meter or its plug, such as a spark's interference
on the signal wire in one cylinder's window, give one cylinder a
different fuel?): b6 sampled at every stroke of every named warm idle
run (`cylscan.py`'s naming; `19`, `24`, `44`, `49`, `53`–`55`, 1,569 to
16,601 strokes a cylinder) and at 0, 10, 20 and 30 ms after it, averaged
by cylinder: **every cylinder within 0.08 bit of the four's mean, most
within 0.03 — under 0.2 % of the pulse**, on the old meter and the new,
before 8y and after. The ECU computes the same injection for each
cylinder to that resolution, so a meter-side cause cannot give 3 its
deficit — **if b6 is each injection's own time**, which is not known
(it could be a mean the ECU sends; *an ad-hoc script, not kept*).
**What else of the plug is not known**: its contact 1 read 4.6 V with
the ignition on (15/11), not in VW's figures as this repository has
them; and contact 3, the meter's earth to the ECU (pin 12), carries the
meter's heater current as well as its signal's reference, so a contact
resistance there would offset the signal by the heater current times
that resistance, more with more air (*reasoned*, not this meter's
data) — a steady form, M2's; 8ae renews it. **1/12** (8ah,
C46 (H23)): the plug pulled with the engine running stored P0112 (G42) beside
P0102 (G70), so the intake air temperature sender is in the meter and
on this plug — contact 1's 4.6 V is most likely G42's line held up by
the ECU (*reasoned* from the code). And **b6 follows the meter's
signal within one 10-ms frame** (it rose from 33 to 53 in one frame as
the plug went back), so b6 is no slow mean: a flicker on the meter's
side would have reached it within a frame, which narrows the "if" on
b6 above to whether each injection gets its own value.

### C3. "The bad cold start is the pump's check valve, or still there" — answered: it was the old injectors

| | stand | injectors | crank to first firing | after first firing |
|---|---|---|---|---|
| `18_coldstart_z1`, 11/9 | ~10 h | old | 1.24 s | 451 → **311** rpm, nearly died |
| `19_postfix_drive_z1`, 24/9 | ~19 h, 10 °C | new | 0.83 s | 450 → **331** rpm, caught |
| 25/9 morning, display | ~12 h | new | 0.77 s | clean |
| **26/9 morning, display** | **~10 h, cold fog, `StartClt` 14 °C** | new | **0.93 s** | **`StartDip` 74 rpm**, clean |
| **3/10, `25_sessionA_cold_z1`** — after the injector refit and the new throttle | **27 h**, coolant 17 °C (`StartClt`) | new | **0.77 s** | **`StartDip` 15 rpm**, clean |

*`18`, `19` and 3/10 are measured through `idledips.health_summary()`; the
display rows are owner-reported.* **3/10 is the closest like-for-like with
`18` there is**: nearly the same coolant (raw 88 against 86) and a stand
almost three times as long, and it fell 15 rpm where `18` fell 141. The near-stall has not come back on the new
injectors in any cold start, and the 26/9 start matches `18`'s ~10 h stand
at a similar temperature. **So the rail bleed-down was the old injectors'
seats, and the pump's check valve is not needed as an explanation** — it was
never measured, so "not needed" is the strength of this, not "refuted". A
residual fall of 74 rpm on a cold engine has no healthy reference to be
judged against; `StartDip` over many mornings is the instrument
([`docs/firmware/frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md), 0x604).

### C4. "The historical full-load misfire and warning lamp" — answered

The lamp used to come on after minutes above ~4500 rpm on the motorway. On
25/9, ~100 km with five minutes held at 4500 and bursts to 5000 on all the new
parts: no lamp, no hesitation. *Owner-reported.* Cleared on the new parts.
**15/10/2026, harder still**: about 10 minutes held at ~5000 rpm in 6th at
full throttle on the motorway, pulls to the 6500 rpm limiter in 2nd, no
lamp (*owner*). **The lamp was on the remap**, after 6/2018 (*owner*,
18/10/2026), so the remap had not switched off misfire detection under
load (C33, route 6).

### C5. "The oxygen sensors failed again" / "the new converter is failing" — measured

034, 036, 037 and 046 all OK on 24/9; readiness all complete. The rear
probe is an independent witness against a front probe lying rich. The jingle
on the overrun was the clamp (B4); the knock test on the cold converter can is
still worth a tap next time the car is up, but nothing points at it.

**The front probe at a standing idle, 4/10/2026** (033's voltage in
`vcds-sessionB-014-055-033.csv`, 685 samples below 900 rpm, one every
0.9 s): it **swings the full narrowband range**, 0.075–0.725 V between
the 5th and 95th percentile, **53 % of samples lean and 47 % rich** — a
probe switching evenly about its set point, not a lazy one stuck in the
middle or on one side. 41 crossings of 0.45 V a minute is at the
sampling's own limit, so it switches at least that fast. **The 83 rises
of 014 fall on both sides**: the voltage just before them was lean
(< 0.45 V) for 42 and rich for 41, and the live correction ran −7 to
+7 % — so the misfires do not wait for a lean swing. *Sharpened 11/10/2026*
(`evidence.md` S1, *What comes before a dip, and what a dip is*): timed against the
dips on the bus instead of 014's rises, the correction just before a dip
is about 0.8 % lower than in quiet idle — a slight lean-going side,
on two sessions. *Read again 29/11* (`evidence.md` S1, *Around a weak
stroke, by cylinder*): over 553 of cylinder 3's weak strokes in 22
captures, 0.37 points (±0.09) lower in the 0.3 s round the stroke and
nothing in the seconds before. Still nothing against the probes themselves. *What this does not
show:* a shift of the switching point itself, which an even swing hides;
that is what the rear probe (0.665–0.725 V at a hot idle, H2) and 032
near zero on a new MAF and new injectors guard against. Both probes date
from 10/2017, about 27,600 km (`vehicle-history.md`) — nine years of a
misfiring idle behind them, few kilometres.

**The rear probe is a witness only against the front one alone.** Both
shifted the same way would pass every test above; that case is open as
`open.md` H11 (10/10/2026), bounded there by the trims rather than by the
probes.

### C6. "A thermostat stuck open, or a coolant sensor reading low, drives a warm-up enrichment" — measured

The coolant on 0x288 — the ECU's own figure — warms up to 99–100.5 °C like a
healthy engine. The oil channel feeds only the cluster and is not an ECU input.

### C7. "The throttle or pedal is being limited" — measured

The throttle reaches its mechanical stop, 85.1–85.5°, under load and with the
engine stopped.

### C8. "The MAF is badly under-reading" — measured

Volumetric efficiency at full throttle comes out at a normal 84–93 %. (It
turned out to be over-reading at idle, which is C2.)

### C9. "The cracked hose to the injector air shrouds" — argued

The shroud air is taken downstream of the MAF and is metered (SSP 233); the
hose runs near intake-pipe pressure; the cracks are in the surface rubber only.

**Seen again at the job, 1/10/2026** (*owner, photographed*): the shroud
rail out of the car, its four rubber sleeves printed `06A 133 264`, **deeply
crazed and cracked** on cylinders 2, 3 and 4 alike, cylinder 1's in the
best state (*owner*), worst where they bend over the nipples — further
gone than "surface only", though whether any crack goes through was not
established. The argument above still stands: the supply is taken from the
intake hose ahead of the throttle, so the rail sits near that
pressure and a crack in it admits little that is not already metered
(*reasoned*). **The owner replaces the sleeves rather than refit them**
(*owner's decision*) — cheap, and it ends the question. The genuine
sleeve was not in stock anywhere in Prague on the day; **the old sleeves
measure 15 mm outside, 8 mm inside, 47 mm long** (*owner-measured,
1/10/2026*), so a length of 8 mm bore vacuum hose cut to four 47 mm
pieces is the stand-in if the original does not come; the nipples on the
injectors and on the rail are 8 mm at their narrowest, with a barb that
holds the sleeve (*owner-measured*). **Fitted 1/10/2026**: 8 mm bore
vacuum hose cut to four 47 mm pieces, onto the injectors first and then
the rail into them, oiled; soft against the old ones' hardness, and they
hold firmly over the barbs (*owner*) — *a decision, not
VW's part*. *What would revive
this entry:* a sleeve split through on the injector side, where the nipple
opens to the port.

**Seen again 12/10/2026, the supply hose** (*owner, photographed*:
`photos/shroud-supply-hose-2026-10-12-*.jpg`): the thin hose from its
own port on the intake hose just behind the MAF to the rigid shroud
pipe (*owner*, 12/10/2026; *this read "from the breather's connector
behind the MAF"* — it does not join that connector), the one
the sleeves hang off, original (moulded date 1999). Clean inside, **its
surface crazed with fine crossing cracks**, one of them darker and more
open. Blown into with the far end stopped, **a little air may have gone
out somewhere** — the owner cannot say it was not imagined, and if it
was real it was very little. Whether any crack goes through was not
settled; the owner reads the damage as surface, the rubber porous with
age. **The argument above stands**: the hose sits at intake-pipe
pressure ahead of the throttle, on air the MAF has already metered.
Replaced (*owner's decision*) — no VW number readable on it, the white
print is smeared, so a hose of the same bore: **8 mm inside**
(*owner-measured*), the same 8 mm hose the sleeves were cut from.

### C10. "Group 014 is a lifetime total" — measured

It is a current count, specified 0 to 5: **the misfires counted in the
current window of 200 crank revolutions, 12 each at idle**, reset at the
window's end, about 15 s at idle (5/11, `vcds.md`; this said "holds about
three seconds" until then). The label `(celkovy)` is wrong.

### C11. "The engine is down on power" / "the torque display under-reads" — answered

The torque scale was measured off the full-throttle plateau and the firmware
now ships it ([`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md) question 8). The low peak on the display was
the old scale, not the engine.

### C12. "A warm idle that feels calmer is evidence" — method

A warm idle counted zero dips before any repair, so an impression formed there
has nothing to be calmer than. Compare only at matched oil temperature, with a
number.

### C13. "A cracked head, or a head gasket leaking, behind the oil leak, the smoke and the idle" — argued

**Believed:** never strongly; asked about on 26/9 as the one cause that could
sit behind S10, S11 and the idle together (it was H10 in `open.md`).
**Refuted by**, each on its own weak, together decisive:
- **the coolant level has held for weeks** (*and still, 4/11/2026, the
  owner*: no fall seen; a weep into cylinder 3 too small to show is
   C44 (H20) since 4/11, at his request; a combustion-gas test of the
  coolant was never made), and **no milky emulsion** has
  ever been seen. (*Removed 30/9/2026, the owner's correction:* this also
  read "the underside of the oil filler cap is clean (*owner-observed,
  27/9/2026*)" — the cap was most likely not looked at that day, so it was
  never an observation.);
  *Added 23/10/2026, the owner:* **at the oil change of 6/2026**, after
  about three years and nearly a year standing outdoors, **the cap's
  underside was slightly brown with condensed water**, which he reads as
  condensation and not coolant. So "never seen" stands for coolant
  emulsion only; condensation under the cap of an engine that stood
  outdoors is the ordinary case (*general*), and the job of 1/10 found
  none;
- compression 12 bar and even on all four (A4); the coolant warms to
  99–100.5 °C and holds it; the cold start is clean (C3), where coolant in a
  cylinder shows worst (*general*);
- the dipstick sat at atmospheric with the engine running (`open.md` H9
  test 3, cold) — combustion gas into the crankcase would push there;
- and nothing is left for it to explain: S10 is the valve cover gasket,
  found and photographed on 26/9, and S11's smoke is most likely that oil
  on the manifold.

**Strengthened at the job, 1/10/2026** (*owner, photographed*): with
the valve cover off, **no emulsion anywhere** — not under the cover, not
on the cam or the caps; the dipstick and the filler cap's underside
clean of it the same day. The cover's underside carries only a thin
golden-brown film, the ordinary varnish of hot oil (*general*).

**Not done:** a combustion-gas (CO₂) test of the coolant and a warm
leak-down. **What would revive it:** coolant going down, emulsion under the
cap or the valve cover, bubbles in the expansion tank, or a garage smoke test
that places S11's leak at the head-to-block joint.

### C14. "The breather sits on no seal, and neither does the filler cap" — measured

**Believed:** preliminarily, 30/9/2026, from a quick look before anything
came off (`open.md` S10, H9), as a concrete door for unmetered air and for
the oil on the breather's lower body.
**Refuted by** the job itself, 1/10/2026 (*owner, photographed*): a flat
ring (VW item 5) under the breather, notched on its inner edge, and the
cap's seal built into the cap's body. *Corrected 2/10/2026 by the owner's
photograph: the cap's seal is a separate plain ring seated in the cap,
not part of its body — it was there either way.* **What would revive it:** nothing —
the parts were in hand. The door H9 now points at is the breather's body.
*2/10/2026: not the patch on it, which is original — C15.*

### C15. "The patch on the old breather's body is a past repair" — measured

**Believed:** 1/10/2026, from the old breather out of the car (`open.md`
H9 test 4): a black patch where the body meets the hose spigot, askew and
lifting at the edge, read by the owner as not original and so as the
cover over an earlier breach — the concrete door for unmetered air.
**Refuted by** the new part, 2/10/2026 (*owner*): **the new `32452`
carries the same patch, looking exactly the same**, so it is how the part
is made. **What would revive it:** nothing about the patch as such; a
patch on the old part that came away from the body, or a crack found
under it, would be a fault of that patch rather than a repair.

### C16. "The throttle's routine at every ignition-on is a fault of the old part" — measured

**Believed:** 28/9/2026, as symptom S13 (`open.md`): VW's manual gives
the adaptation at most 10 s and repeats it only after an interrupted one,
so a 20–30 s routine at every ignition-on looked like an adaptation that
never completes, or a worn unit.
**Refuted by** the new throttle, Pierburg `7.03703.13.0`, 2/10/2026
(*owner-timed*): after its own 098 ended *ADP OK*, it ran **the same 20 s
routine** at the next ignition-on, as the old part did before and after
its completed 098 on 29/9. It is how these parts behave. **What would
revive it:** a throttle of this family that stays silent at ignition-on,
or a routine that lengthens.

### C17. "Elring `325.070` is the valve cover gasket for this engine" — measured

**Believed:** 27/9/2026, when the parts were ordered: the shop's catalogue
matched it to the car, a Golf IV 2.0 / 85 kW, and it went on 2/10.
**Refuted by** the part itself, 3/10/2026 (*owner, photographed*): at the
half-moon it has an open arch where this head needs a solid half-moon, so
it leaked a stream of oil at cylinder 4's end on the first warm run, and
it lacks the metal sleeves the old gasket has. Catalogues list it for
AZJ, BER, AZG and AEG, not AQY (D5). **The general
lesson:** a match by vehicle is not a match by engine code. **What would
revive it:** nothing about this head; it is a different part.

### C18. "The open cover joint cost 18–30 % of torque under load" — measured

**Believed:** 4/10/2026, from session A (`open.md` S10, *Under load it did
bear*): at b5 80 and above, 0x280 b7 on 3/10 read 18–30 % below `19` and
`24` at the same engine speed and b5, and the 1 cm hole into the crankcase
was taken to be air the MAF did not see.
**Refuted by** the run after step 1b, 4/10/2026 (`27`/`28`, the same bins,
driving, oil above 77 °C, at least 30 frames each), **with the joint
sealed and dry**: b7 reads where 3/10 read, not where `24` did — 94 against
92 at 1500 rpm and b5 80–89, 96 against 96 at 2000 and 90–99, 82 against
94 at 2500 and 90–99. **What the comparison missed:** the throttle body
was replaced between `24` and `26`, and **b5 is its own sensor** — at
idle it reads **35 on the new part and 38 on the old** in every log either
side of the swap. So equal b5 is not equal opening across the swap, and
the deficit belongs to the new part's scale, not to the hole. At full
throttle, where b5 saturates and the scale cannot matter, b7 is 175–183
against `24`'s 177–185. **The general lesson:** a byte read off a part
compares only while the part stays the same. **What would revive it:** a
part-throttle deficit between logs taken on the same throttle body.


### C19. "Why 014 is quiet on some idles and counts on others" (`open.md` H10) — answered at the owner's decision, 9/10/2026

**The question:** raised 4/10/2026 from sessions A and B. 014 read zero
at idle after some starts and counted after others, at the same oil
temperature.
**The answer, accepted:** **it follows 055's learned idle air value**
(field 3). While the value sits above about −0.93 g/s — freshly after a
battery disconnect and 098 — 014 reads zero; from about −0.95 on it
counts, warm or cold. In every session but one: 4/10 A at 0 to −0.92 and
zero counts, then counting from −0.95 after the hard drive; 4/10 B at
−1.17 and counting on a part-warm idle; 9/10 (step 2b, the first session
on kept adaptations) at −1.07 to −1.33 and **counting on the cold idle
straight after the start** and at every stop. No session on fresh
adaptations has ever counted on a cold idle; none on settled ones has
been quiet.
**How strong:** a correlation in time, not tested. **Closed by the
owner** (9/10/2026, "more or less confirmed" by the count straight after
the start), without the battery-off test that would have shown it
directly (refused 6/10/2026: it says how the ECU comes to count, not
where the air comes from). What stood against it is kept: 3/10 counted
at −0.28 with the 1 cm hole open in the cover (S10, a cause of its
own); every quantity that grows with running time grows with the
learned value; the mechanism — the live regulator answering from a
narrower base, or the plate resting where this throttle's air is least
even — is reasoned and not shown.
**What it does not answer:** the fault. **Why the ECU learns air away**
stays open, with the candidates that could cause it — H3 (air the MAF
did not see) and H8 (a new throttle passing more at rest than the ECU's
model) — and most of the −1.1 g/s is not a leak at all: that much
unmetered air would make the idle about a third lean, against a trim
near −3 % (*reasoned*, 6/10/2026; VW: a run-in engine sits negative
anyway).
**The rule it leaves:** **a quiet 014 after a battery disconnect is not
evidence of a repair** until 055's learned value has walked past about
−0.93 again. Compare 014 only on settled adaptations. *Superseded 2/11
(below): the threshold is refuted; a reset does not reliably quiet it.*
**What would revive it:** a session with the learned value above about
−0.93 and 014 counting all the same (other than with a cause of its own,
as on 3/10), or one with it well past −0.93 and 014 at zero on an
unrepaired engine.
**A second explanation fits the same data — added 9/10/2026, after the
close** (`vcds.md`, *What VW says about the same detection*). The ECU
also learns the crank wheel's tooth errors, on the overrun, for misfire
detection itself. If a disconnect clears that too (not known for this
ECU), 014 would stay quiet after a disconnect until enough fuel-cut
overrun has been driven — and every session above fits that as well:
4/10 A had 13 cuts, mostly at 2,000–3,000 rpm, and counted only after
the hard drive added cuts from 3,500–5,300 rpm; **3/10 counted at its
first warm stop after 17 cuts**, which explains H10's one exception
without the hole. The captures cannot tell the two adaptations apart.
**5/11, the mechanism in print**: Bosch and Audi's patents on this
detection (US 5,696,316: the threshold "must be increased relatively
sharply" until the tooth tolerances are adapted, per speed range; US
5,955,663: a "comparatively large" threshold until the first stage,
learnt on the overrun, is done), and on `42` — the map written, every
adaptation reset — the bus predicts 55–80 counting windows where 014
showed none (`evidence.md` S3, *What it counts*). Whether a battery
disconnect resets the tooth adaptation on this ECU is still not known.
**The rule above holds either way** — a quiet 014 after a disconnect
is no evidence — but *which* adaptation turns the counting on is open,
and "it follows 055's learned value" is the less certain half of this
entry.
**26/10/2026 — evidence for the 055 half** (`idle-log.md`, 26/10;
`test/fixtures/vcds/vcds-step6a-055-relearn-014-055-001.csv`). After a
disconnect of about a minute, **032 was at 0.0 / 0.0 but 055's learnt
value still −2.78 g/s**, and **014 counted within the first 30 s of the
warm idle** and at every value down to −0.97. So **zeroed lambda
adaptations do not quiet 014** — "fresh adaptations" in the rule above
means 055's, not 032's. It does not test the tooth-error reading: a
disconnect that left 055 alone may have left that adaptation alone too.
The threshold itself — quiet above about −0.93 — is still untested from
the other side; the log ended at −0.97.
**27/10/2026 — the 055 half loses its mechanism** (re-read of
`vcds-sessionA2-003-014-055.csv` against the settled logs). In 4/10 A's
warm idles, with field 3 walking from −0.3 to −0.92 and **no count at
all**, VCDS 003 read **3.1–3.3 g/s of air, the plate at 2.6–2.8° and
2–4° of advance** — what the settled sessions read while counting
(`step2b-a3`, `step2c-home`, `step5`), with field 2 + field 3 at −0.9
to −1.2 in both (C43, H8). Same air, same plate, same ignition:
the engine was not being run differently while 014 was quiet. Nor was
it smoother: `IdleHealth` 72–74 on `28` (`open.md` S1's table) against
63–89 on the settled sessions around it. **So the quiet after a reset
reads as the detector's own state, which is the tooth-error half**, and
it ended in 4/10 A's hot stop after the hard drive's overrun cuts.
Still a correlation; **what separates them**: after a real reset, warm
up and settle 055 at idle with no overrun cut above about 2500 rpm
(clutch down on every lift), then 014 at a warm idle — quiet with 055
settled says the tooth errors; then a few cuts from 4000+, and counting
again confirms it.
**2/11/2026 — the 055 half refuted, and the quiet day an exception**
(*the owner's question*: a week ago, on zeroed adaptations, 014 counted
as before). Re-read of 27/10's drive home after hours off
(`vcds-step6l-2-014-055-003.csv`, `vcds-step6l-settle-014-055-003.csv`),
which the 27/10 entry above had not used: **field 3 at 0.00 to −0.28 the
whole 44-minute drive, and 014 counting all the same** — on the road from
the sixth minute, and **21 times in 11 minutes of idle**, about 120 an
idle hour; then **7 more on the settling stops at −0.56 to −0.99**. The
settled sessions count about 90 to 1,400 an idle hour, most 100–400
(every 014 log in `test/fixtures/vcds/`). So the condition under *What
would revive it* is met: **055 above −0.93 does not quiet 014.** Of the
three sessions on fresh idle air, **3/10 counted** (the hole, S10),
**27/10 counted**, and **only 4/10 A was quiet** — the owner's reading,
accepted: an exception, whether the tooth-error adaptation or something
not known; 27/10 cannot test the tooth errors (no capture, so its
overrun cuts before the sixth minute are not known). **The rule, now**:
a reset neither quiets 014 nor makes a counting one worse — 014 on fresh
adaptations compares with settled drives (*reasoned*, from these
sessions). *Its first half superseded 5/12 (below): a reset can quiet
it.*
**4/10 A looked at again** (*the owner's question*, 2/11; captures `27`,
`28`, VCDS `sessionA2`, `sessionA2-hot`). **The detection was on**:
VCDS read *aktivováno* on 1,069 of 1,084 idle samples of the quiet part,
as on every counting session. **The engine was not cleaner**: at the
quiet A3 stop (oil 96–98 °C) dips of 35 rpm and more — about a whole
stroke lost (`evidence.md` S1, *What one dip is worth*) — came 0.4 a minute,
25 and more 2.4; after the hard drive, counting, 1.7 and 4.7; but **on
12/10 (`32`) and 21/10 (`40`) 014 counted with fewer deep dips than
4/10 A had while quiet** — 0.06 and 0.00 a minute of 35 and more, 0.9 and
1.2 of 25 and more (`idledips.py --thresholds 15,25,35` over each hot
idle). So the quiet was the detector, not the engine. **Nor do the
overrun cuts separate it**: 3/10 counted at its first warm stop after 17
cuts, all shut at 2,000–2,900 rpm (`coastscan.py` on `25`), much like 4/10
A's 13 at 2,000–3,000 that left it quiet; only the hard drive's cuts from
3,500–5,300 rpm came before 4/10 A counted. What switched it on is not
known; it stays the one exception.
**5/12/2026 — a second quiet session after a disconnect** ("plan C",
`open.md` S3; `vcds-stepplanC-*-014-001-003*.csv`): the battery out
4/12 (032 and 055 reset, 098 run), then **014 at zero through 28
minutes of warm idle, full pulls in 2nd to the limiter with engine
braking, and two restarts**, *aktivováno* throughout, while the
display's estimate read 8–13 misfires a minute live and 5.9–9.7 over
its drives — as on the drives before 4/12, so again the detector, not
the engine. 055 −1.18 at the end, past −0.93, which the refuted
threshold would have counted. **Against the overrun's tooth-error
adaptation as the switch**: the cuts from the limiter that preceded 4/10
A's counting did not switch this one on within 15 minutes (the cuts not
seen: no capture; at 96–99 °C coolant and from the limiter, *reasoned*).
"It often does not count after a battery disconnect" (*the owner*).
**So the rule of 2/11 holds only in its second half**: a reset does
not make a counting 014 worse, **but it can quiet it** — 4/10 A, 17/11
(`54`, zero until a restart after the pulls) and 5/12 — so **a quiet
014 on fresh adaptations is again no evidence of a repair**, as `open.md`
S3's closing rule asks for settled adaptations anyway. 4/10 A is no
longer the one exception; what turns the count on stays not known.
**10/12/2026 — a third, and counting off idle** (`step2`, `66`, with a
capture; `vcds-step2-drive-014-003-004-2.csv`; `open.md` S3): the ECU
unplugged for Step 2 (032 and 055 from zero), then **014 at zero
through 34 minutes of warm idle in three runs**, *aktivováno*
throughout but for the seconds after a restart, while 3 sat at −8 to
−23 % and the bus's estimate read 5.1 a minute — again the detector.
**A restart after twenty pulls did not switch it on** (17/11's did).
**But off idle it counted** — six times at 2,080–3,320 rpm, among them
84 in five seconds of steady cruising at 2,080 rpm — after **seventy
overrun cuts, every one at 1,500 rpm and over** (`coastscan.py`). That
is the per-speed-range form of the patents (US 5,696,316: the
threshold "must be increased relatively sharply" until the tooth
tolerances are adapted, per speed range): detection back where the
cuts were, not at the idle's 800 rpm, where no cut ever happens
(*reasoned*; it fits, and fits 5/12's limiter cuts not switching the
idle on). Which range the idle reads with, and whether unplugging the
ECU clears the tooth adaptation, stay not known. After 4/12's reset
014 counted again by `63` (8/12, nothing logged between).

### C20. "The fuel pressure regulator does not answer its vacuum reference, or leaks through its diaphragm" (`open.md` H7) — measured

**Believed:** 25/10/2026, from 032's shape (low at idle, normal at part
load) and VW's "fuel pressure too high", with the regulator's vacuum hose
found cracked at its intake end.
**Refuted by** `plan.md` 6e, 25/10/2026 night, on a cold start with the
lambda regulation active (`idle-log.md`;
`test/fixtures/vcds/vcds-step6e-cold-2-001-032-033.csv`): the hose off
at the intake end, the tube closed, twice for about 40 s — **the
regulation stepped to −8.6 and −10.2 % within seconds and back to +3 to
+8.6 % when it went on**, the roughly 8 % step a regulator owes its
reference; **no fuel at the hose's free end** either time (*owner*),
nor on the warm idle earlier that day.
**What it does not refute:** the regulator's base pressure, the pump's
non-return valve and the injectors — the rest of H7, which only a rail
gauge reads.
**What would revive it:** fuel or its smell at that hose, or a repeat with
no step in the regulation.

### C21. "Fuel in the oil, boiled off through the crankcase ventilation, is the rich idle trim" (`open.md` H17) — measured

**Believed:** 25/10/2026, from VW's evaluation of block 032 for this
engine (`vcds.md`): a low idle learnt value with part load normal names
oil dilution first, and it goes away after a motorway drive or an oil
change — this car's 032, on oil about three years old.
**Refuted by** the oil change of 26/10 (two EPR flushes, fresh oil,
`idle-log.md`): **032's idle cell relearnt from zero to −8.6 % the next
evening, and read −8.6 / +5.5 % at about 200 km on the new oil**
(29/10), where it stood before the change (−8.6 / +7.8 % on 26/10);
the oil level has not risen on the dipstick either (`plan.md` 6i).
Moved here at the owner's decision, 29/10.
**What it does not refute:** a little fuel in the oil that moves no trim,
or a source that refills the oil within a day — the dipstick would show
the second. **28/11** (`lambda-adaptation.md` M1): *the dipstick would
show the second* holds only for large amounts; the daily form — the
light ends each cold start puts into fresh oil, boiled off by each hot
drive, a few tens of grams — comes back within a day and does not show
on the stick, so this entry does not reach it; it is ranked there.
**What would revive it:** the level rising on the new oil (`plan.md`
6i), or the idle cell moving towards zero after a later change.

### C22. "The remap's MAF scaling against the new MAF splits the trim and roughens the idle" (`open.md` H19) — measured

**Believed:** 28/10/2026, at the owner's request: 032's idle cell
negative and part-load cell positive since the genuine MAF of 24/9 read
as a MAF curve the remap was scaled for in 2018, with the 2018 sensor in
the car; ranked second for the idle from 28/10.
**Refuted by** the tuner's two whole flashes, original and remap,
compared byte for byte on 3/11: **the remap changed five tables, all at
high speed and the highest load, and no other byte** (C33, the remap's tables) —
no MAF curve; and by the drive on the original map (`42`): **032's idle
cell back at −6.3 % after one drive**, the full-load air the same on
both maps. Moved here at the owner's decision, 3/11.
**What it does not refute:** the MAF itself reading off its own true
curve, on any map — which is not this hypothesis but a sensor fault, and
the halved dips of 24/9 (C2) stand as measured.
**What would revive it:** nothing on the map side; the files settle it.

### C23. "The remap of 6/2018 roughens the idle or narrows its margin" (`open.md` H14, its idle half) — measured

**Believed:** 16/10/2026, at the owner's request, with his recollection
of a warning from the tuner; ranked first for the idle from 24/10, when
the dips spread over all four.
**Refuted by** the same files (C22): **the idle region of every changed
table untouched**, and the idle speed, the idle advance, the misfire
detection, the limiter and the overrun cut not touched at all — the
tuner's "the map should not affect the idle" (*owner*, 3/11) is what the
bytes say. The drive on the original map agrees on every channel the
map could move (C33, the table). **014 at zero on that drive
is therefore not the map's** (S3): the fresh adaptations or the day.
Moved here at the owner's decision, 3/11; **H14 stays in `open.md` for
full load** (S4, S19's part-load cell), which the remap did change — closed there 2/12, C33.
**What it does not refute:** an effect at idle through the adaptations
learnt on the remap — which the reset of 3/11 cleared anyway.
**What would revive it:** a read of the ECU showing it does not hold
the original after all.

---

### C24. "The NGK leads' plug ends grip loosely, on 3 and 4 above all, and make the idle" (`open.md` H15) — measured

**Refuted 4/11/2026, at the owner's decision.** **The VW leads went on
21/10** (`vehicle-history.md`), so no NGK plug end has been on the car
since; on them the dips spread at first (`40`, `41`, all four alike) and
then **went back onto one cylinder** (`42` 45 % on one slot; `43` named,
**cylinder 3, 43 %**). What the hypothesis names is gone and the symptom
stayed. Its own test said a returning *pair* would refute it; what came
back is one cylinder, on parts it does not describe. **Left over** and
kept elsewhere: plug 3 itself (its gap, `refuted.md` A2, reopened for
plug 3 alone, 3/11) and the high-voltage side in the dark (`plan.md`
item 7, H4). The VW plugs are the same NGK `BKUR6ET-10`; only the leads
and their ends changed.
**Re-read 12/11 with `tools/cylscan.py`** (`evidence.md` S1, *Every stroke
named*): the dip shares above ("spread at first", "45 % on one slot")
came from a count that slipped and are withdrawn, **but the refutation
holds, on firmer ground**: cylinder 3 gave the same deficit on the NGK
leads and on the VW ones (`31` −15 %, `40` −14 %), so the leads were
never 3's cause. What the NGK ends may have cost is **4's**: its weak
strokes fell from 38 per 1000 on `19` (24/9) to 5–16 on `24`–`31` and
2–7 from 12/10, when lead 4 was re-seated — gone with the leads, so
nothing of it is left to test.
**The VW leads' plug ends after 26 days** (*owner*, 16/11, the leads off
for `plan.md` 8z; one photographed): **all four equally clean inside,
none black** — where the NGK ends of 3 and 4 came off with black ends.
What blackened those two ends has not come back on the VW leads.

**As it stood in `open.md` when it was refuted** (heading: *H15. The aftermarket leads (and plugs) — NGK plug ends that grip loosely, on 3 and 4 above all*):

*Added 17/10 at the owner's request; retitled 20/10* (it read *a set that fits
all four slightly wrong*). **The claim**: not one bad lead but **the NGK
design's fit on these plugs** — every set on the car since at least 12/2022
has been NGK (the invoice; `vehicle-history.md`), and the owner believes all
of them since 2018 were. A genuine VW set has never been on the car in his
time.

| S1 | S2 | S3 | S4 | S5 | S11 | S14 | S19 | S20 |
|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ~ | ~ | — | ~ | ✘ | — |

**What it rests on:**

- **The plug ends of 3 and 4 came off far more easily** (*owner*, 19–20/10):
  by grip **2 > 1 > 3 ≈ 4**, 2 the tightest this time and on 10/10, 3 and 4
  almost without force. Oil was on all four threads, so oil does not explain
  it. The NGK ends click like rubber, with only a faint metallic click
  (*owner*). Lead 4 felt the least firm on 10/10, 12/10 and 15/10; re-seated
  on 12/10 it held better, "though not as a lead should", and was loose again
  by 19/10 (*owner*).
- **The old plug 4's terminal burnt black and pitted** (1/10), and the old
  lead 4's insert scored, its terminal set back (10/10) — what arcing at a
  loose end leaves.
- **The deposits on 3 and 4 need a cause of their own** (H13): the coil cannot
  pick them (outputs 1+4, 2+3), nor the crankcase gas (common intake); the
  plug ends are the only evidence of one.
- **Forum and search** (leads, not sources): one AQY owner cured by going back
  to "thick VW originals" (forum.vwgolf.pl t=522030); `06A 905 409 L`, the set
  ordered, a later revision of the factory `F`, thicker, with extra silicone
  by the intake (a vwvortex AEG write-up, not confirmed in a catalogue); a
  Beetle 2.0's Bosch plug end that arced and burnt out (newbeetle.org).

**Why it can still be wrong** (*general* and this car's):

- **The idle-versus-load argument holds only against a voltage fault.** At
  idle the manifold sits at about 0.35–0.4 bar absolute (the gauge's 18–19
  inHg), so the gap needs few kV but the thin, cool, diluted charge is hard to
  light: what it needs is spark **energy and duration**. Under load the gap
  needs tens of kV and the dense charge lights from almost any spark. So **a
  voltage fault** (cracked insulation, a damp boot) shows under load and in
  the damp; **an energy fault** (a loose contact, high resistance) at idle
  and cold. A loose end is the second kind.
- **The pattern outlived three NGK sets** — which H15 survives only as the
  design's fit, not a bad lead. Why the design would fail on 3 and 4 and not
  on 1 and 2 is not known.
- **The plug soot does not follow the pair**: 1 and 4 sooted, 2 lighter, 3 the
  cleanest (*owner's reading*, 20/10).
- **A once-per-cycle sound on the NGK set, none on the VW one** (*reasoned*,
  24/10, from two phone recordings): the gauge clip of 14/10 carries a
  strong component once every 720° (7.7 % of the level, steady across its
  two halves) besides an eight-per-cycle one; the recording of 24/10, on the
  VW leads, has neither — only one click per firing, all four alike. An
  arcing plug end clicks once per cycle (S18's reading). **Not a
  comparison**: other place, 924 against 810 rpm, a clip of 10 s.

**The idle against every time the leads were handled** (the like-with-like
table in S1): the calmest settled idles, **12/10 and 15/10, came in the days
after the new set and lead 4's re-seat**, and it worsened from there — the
shape of a fresh grip working loose, and also of the cleaner and the
episodes, on the same days. A hint, not a test.

**The relief after each plug change, and how long it lasts.** *The owner's
reading*: new plugs help while good, and the poor combustion spoils them (the
12/2022 set came out eroded at ~1,500 km). *The second* (*reasoned*): every
plug change re-seats the leads, and a fresh end grips, then works loose.
**They are told apart by how long a relief lasts.**

**Test:** **the VW set `06A 905 409 L` with VW plugs `101 000 033 AA`**,
21/10, **the only change on the car** (`plan.md` 6b): at the refit, for each
cylinder the force each end takes and whether it clicks metal or rubber; the
first drive captured from the laptop, with the two states at its warm idle;
then more drives. Read against 19/10 (loads off ~100, on ~50) and 12–15/10
(~60):

- **calmer, the dips off 3 and 4 (towards a quarter each), 014 counting less,
  lasting weeks** → it was here; the ends are checked by hand after a few
  drives;
- **calmer for a few days, then back**, as after 10/10 → the relief was the
  seating, not the design: H3 next;
- **the same** → H15 refuted, and H4's spark side with it.

**Fitted 21/10/2026** (*owner*). **The VW plug is the same NGK
`BKUR6ET-10` as the set of 10/10** — its box says so — so the plugs are
only new, not different, and **the leads are the one real change**. The VW
leads are much stiffer than the NGK
set, and **each VW plug end carries a small rubber ring inside**, where it
seats on the plug; the NGK ends have none. A difference in exactly the
part H15 is about, seen before any drive; what it does to the grip is the
refit's measurement, not this.
**The refit** (*owner*, 21/10): every VW end on with about the same
force, an audible click, and **no play at all**, where the NGK ends had a
slight play on 3 and 4, perhaps 1 — the cylinders whose dips and deposits
stand out. The leads routed clear of the plenum, 3's above all.

**The least it predicts** (*owner*): the idle back at least where it was
before the episodes, loads off about 70–90 at 95–100 °C.

**Read 21/10 (`40`, one drive): not the main cause** (*owner*, 21/10).
Loads off 67 ± 2 hot, **level with 12–15/10 and not better**; 014 next to
15/10; loads on and cold the calmest recorded. The least it predicted is
met, the *calmer* is not. **One thing is not yet read the same way**: the
dips spread out, top two 58 % at p 0.77 — the first capture since 11/8
where the pair does not show; but 157 dips, one drive, and `24` read
p 0.4 once before. **`41` (24/10) spread too** (55 %, p 0.77). **The upper plenum gasket was renewed the same day**, so
the leads were not the only change. **Kept, demoted**, for a share: if the
captures after item 6 keep the dips spread, the leads took the pair away
and left the level — a part, not the whole (*More than one at once*); if the
pair comes back, H15 goes to `refuted.md`. **`42` (3/11, the original
map) did not spread**: 45 % on one slot, top two 68 %, p 0.023 — one
capture, on a changed map, and one slot fitting a little better than a
pair (*The dips keep to one slot*); not the pair this asks for. **`43`
named the slot** (3/11 evening): **cylinder 3, 43 %**, 4 at 18 % — one
cylinder on the VW leads, not the pair; against H15's NGK ends (none
fitted), not against what sits at 3's plug end anyway.

### C25. "The ECU's own purge phases time cylinder 3's swell" (`open.md` H16, its reading of the swell; the fourth of S1's four) — measured

**Settled 15/11/2026 on `52`** (`evidence.md` S1, *The second drive on the
new N80*; Claude's reading, as `plan.md` 8o left it to that drive's
070; accepted by the owner the same day). The purge was the one thing
the ECU is known to run as a slow ramp with a quick shut-off, the
swell's shape, and until 15/11 its phases were on no measuring block
read on this car. **Group 070 logged as a measuring block shows them
in field 1**, the valve's opening. At a warm stop of 18½ minutes the
ECU purged twice, and **cylinder 3 swelled on arrival with the valve
shut (to −20 %), held −10 to −14 % through the whole first ramp, fell
from −24 to −4 % with the valve held at 20 %, began its third swell
at a constant 20 % and deepened to −24 % after the valve shut**; r
+0.06 between the opening and 3's deficit over 55 windows of 20 s.
One onset, the second swell's, falls in the same quarter of a minute
as a ramp's first step. With 14/11's two readings (`51`: a new valve
and the same swells; 070's run, 7.8 % rich, and 3 unmoved) nothing of
the purge is left for the swell. **`plan.md` 8o, two drives with N80
unplugged, dropped with it.** ⚠ One stop; field 1 is the commanded
opening, not the flow. **Set against 15 more stops the same day**
(`plan.md` 8s, at the desk; `open.md` S1, *The purge's phases on the
older captures*): `52` showed the purge in 0x280 b7 (a shut b7 up by
2–4 within 10 s), and on the 15 of 40 warm stops in `24`–`51` where
b7 shows a shut apart from the radiator fan, 3's deficit read −12.5 %
with the purge open and −15.3 % with it shut, no fall came within 30 s
of a shut and one onset came 15 s after one, with the swell already
growing. ⚠ Read from b7, not 070; 25 stops show no phase. **Left over** and kept in `open.md`: H16 for
S19 and S21 (S21 closed 15/11, D14); in list A it went from fifth to last the same day (*the
owner's decision*).

### C26. "One earth shared by the probes' signals and the ECU's senders shifts them with every load, and ties the probes to H4 and the idle" (`open.md` H21, its shared-earth form) — measured

**Settled 15/11/2026 on `53`** (`open.md` H21, *8h, the loads at a warm
stop*; `plan.md` 8h; Claude's reading, accepted by the owner the same
evening). At a warm stop the A/C, the rear window heater, main beam and
the blower on 4 were switched one at a time, three rounds, VCDS on
004 033 036, 004 060 002 and 004 026 041. **Only the supply stepped
with every load** (−0.25 to −0.63 V). The ECU's coolant sender moved
only with the cluster's own sender beside it, a separate circuit, their
difference within a bit and no step at a switching edge; the throttle's
second sensor moved only against the first as the idle control opened
it; the air mass and the knock sensors only with the A/C's load; the
front probe not at all (under a quarter of its sample scatter, either
sign). 041's front heater figure moved one count with the supply, as a
figure reckoned from it would. ⚠ VCDS's one sample a second: noise
faster than that is unseen; the rear probe's +0.02 to +0.07 V, upwards
in all five steps, was not resolved either way. **Left over** and kept
in `open.md`: H21 for the front probe's damaged signal-earth wire
(S19's idle cell, S12's ~), from fifth to eighth in list A the same
evening (*settled against 26/11 when the sockets were renewed, C31*); H4's ~ for S4 and S5 on its other paths.

### C27. "The air mass meter's plug, or the earth point by the ECU, makes S19's idle cell" (D24 (S19), its electrical form) — measured

**Believed:** 15/11/2026 night, at the owner's question: an offset on
the meter's signal against the ECU — a contact resistance in the
plug, or an earth the ECU's reference moves with — reads more air than
the engine takes, a fixed amount, largest against the idle's small
flow: 032's shape, and shared by both meters. Weighted by the owner's
recollection that the bad cold starts went for two weeks after the
plug was cleaned in 7/2026.
**Found** (`idle-log.md`, 15–16/11 night; `plan.md` 8y, done): the
car's half of the plug with its red lock broken and pieces in the
meter's half (out but one), every contact holding; VW's plug-off
readings met (4 at 5.002 V); the meter's three wires to the ECU 0.2–0.5
Ω with the leads' own 0.2–0.5, whole; **an earth point by the ECU
corroded**, cleaned to bare metal (not re-crimped).
**Refuted by** 032 from zero: the battery was disconnected for the
earth, and after the plug and the earth were cleaned **one gentle drive
of about 30 minutes put the idle cell back at −5.5 % (+5.5 at part
load; 055 −1.11 → −1.22 g/s)** (the album, 16/11 03:18–03:19), as
after every reset before — so neither made the cell. Moved here at the
owner's report, 16/11.
**What it does not refute:** a part of the cell under a point; the
earth's crimps, green outside and not renewed (*24/11*: the verdigris
brushed off the crimps with a fine wire brush, tiny bits left under the
strands; the crimps still the original ones, `idle-log.md`); a contact that
flickers, which moves the mixture faster than 032 learns.
**What would revive it:** the idle cell nearer zero after the crimps
are renewed, or a voltage under current at that earth of more than a
few tens of millivolts.
**25/11** (the relearn drive, 8aa; `idle-log.md`, 24–25/11 night): after the crimps were brushed and the
ECU unplugged an hour, one brisk drive and 30 minutes of warm idle put
the idle cell at **−2.3 %, −1.6 after the blips and at home** (+3.9 at
part load) — nearer zero than any reading before, on the same tank and cleaner
as 22/11's −4.7. Not revived on one drive (*agreed
with the owner*, 25/11): the crimps were brushed, not renewed, and the
cell has moved by a few steps between drives before. The owner renews
the rings (`plan.md` 8ab); 032 over the drives after it settles it.
**26/11** (the cold reading before 8ac, `idle-log.md`): after 25/11's
drives on the brushed crimps, **−6.3 / +7.8 %**, the cell back where it
had stood before — so 24–25/11's −1.6 was the reset's, not the
earth's (*reasoned*); C27 as it was, 8ab's renewed rings still its test.
**26/11 evening, read again** (*the owner's objection*: a reset does not
always give so small a cell, and it usually comes back within one
drive, here not): **the reset alone is not shown.** The first reading
after each earlier reset: 3/11 −6.3 (one drive), 10/11 −6.3 within 37
min and −3.9 at the end, 11–12/11 −3.9 / +2.3 then −7.0 / +8.6 after a
brisk drive, 14–15/11 −8.6, 16/11 −5.5 — **−3.9 to −8.6, never under
−3.9**; 8aa's −2.3 after 30 minutes of warm idle and −1.6 at home lie
below all of them, after the longest warm idle of any first drive, so
not for want of idle to learn on. Two readings remain (*reasoned*),
neither measured: **(1) the first drive after a reset learns only part
of both cells** — 11/11 did it too (−3.9 / +2.3, then −7.0 / +8.6), and
8aa's part-load cell was low as well (+3.9 against +5.5 to +8.6), so
the whole correction was small that night, not the idle cell alone;
**(2) the earth helped for about a day** — the crimps brushed with bits
left under the strands and the ECU's connectors sprayed the same night,
either of which may have held for a few hours of heat and vibration.
**Where it went back is not known**: 032 was not read on 25/11's three
drives. Hence 8ab reads 032 after every drive for a few days, not
after two (`plan.md` 8ab).
**28/11** (`lambda-adaptation.md` O9): the meter's own reading at a
warm idle (003) is 3.06 g/s on all three logs since 8y, against 3.19–3.47
on every log from 3/11 to 15/11 but one — about 4–6 % lower — while the
idle cell's median moved only from −6.3 to −5.5, inside its swing. Not a revival by the rule
above (three logs, long hot stops, which read low on their own); kept
in `lambda-adaptation.md` M2, and 8ae reads it.
**27/11 evening** (8ab's 2c, `idle-log.md`; `open.md` S25, H22): the
rings were not renewed — under current, 004 stood only 0.1–0.2 V under
the ECU's fuses with every consumer on, the gap growing about 0.1 V
with the loads, under 8ab's 0.2 V rule; the earth point by the ECU was
left untouched and nothing reset (`plan.md` 8af kept it, behind the
body's own reading; since 2/12 the earth point is `plan.md` Step 2, and
8af is in `open.md`, *Kept for later*). C27 as it was; what would revive it stands.
**4–7/12** (`idle-log.md`; `lambda-adaptation.md`): **the earth point C
in the engine bay**, another earth with both crimps corroded through,
renewed 4/12 with the battery out, read on this entry's threshold over
three drives from the reset: **−3.1, −2.3, then −4.7** at the garage
(7/12) — the third back in the band; not a revival, by this earth or
by the meter's plug renewed 2/12 (8ae). C27 as it was; the rings by the
ECU (`plan.md` Step 2) still its test.
**9–10/12** (`idle-log.md`; `lambda-adaptation.md`): **the rings by the
ECU renewed** (`plan.md` Step 2; the small connector's wire corroded
black, the large one's cut back to clean copper), the ECU unplugged, so
032 from zero: **−3.1 at the end of its captured drive** (`66`), **−6.3
after the four drives of the next morning, −5.5 after the drive home**
(10/12) — back in the band, not a revival. **C27's last named test is
done**: neither earth point nor the meter's plug moves the idle cell.

### C28. "A small unmetered air leak at runner 3 — the lower manifold's gasket — makes cylinder 3's floor" (`open.md` H3) — replaced

**Believed:** from 9/2026, in one form or another (runner 4's torn
edge, then runner 3's when 12/11 named the cylinder); the one cause
that predicted *load helps* directly. Brought forward by the owner on
16/11 after the second P0303 without a cut.
**Replaced, 17/11** (`idle-log.md`; `evidence.md` S1, *The first stop on
the new gasket*): the lower manifold's gasket renewed (Elring
`165.210`), the manifold washed, the old lower rings back, sound. On
the first warm stop after it (`54`, captured the same morning) **3's
floor −8.6 % of a stroke and its swell to −21.9 %**, against −6.3 to
−8.2 and −22.5 to −26.2 on `49`–`53`; 3 −12 and −10 % at the two stops;
014's rises 72 % on 3, 18 of 25 (*this said 88 % until 14/12*, when an
independent review's recount and `cylscan.py`'s agreed; the refutation
rests on the floor, not on the share). Its test, written beforehand (`plan.md` 8z,
Part 2): **the floor gone or halved is H3, the floor as before refutes
it whole**. **The leak on all four, its common-part form**, read on the
same stop: 2.96 rpm rms against 2.63–3.16 — no step, refuted with it.
**S11's hiss** still there on the new gasket (*owner*), so not this
joint either. Moved here at the owner's agreement, 17/11.
**What it does not refute:** 3's own lower ring and its bore (the old
rings went back, though they moved with the injectors and 3 stayed 3);
oil that the old joint drew in for years and laid as deposit, which
stays when the leak stops (`open.md` H13, H1). The joint's oil at the
valves is H18's evidence still.
**What would revive it:** 3's floor falling on a later stop with
nothing else changed, as a joint that beds in might; or air found
entering at runner 3 with the new gasket in.

**The entry as it stood in `open.md` until 17/11**, moved whole (its
heading was *H3. A small unmetered air leak at one intake runner*):

**Re-read 12/11, the third research** (S1, *Every stroke named*): **the
runner is 3's, not 4's.** "4's steady deficit", which runner 4's torn
gasket edge was held to explain, was the crank wheel's alternation;
warm, 4 is level. What is left is what this entry already names: **the
lower manifold's gasket at runner 3, never renewed.** For: 3 short in
every state and nearest the edge at the smallest charge; cold, 4 weak
beside it — two neighbouring runners and a joint that closes on one
as it warms (*reasoned*). Against: 032's idle cell is negative where
a leak asks for fuel, the smoke test showed nothing (9/10), and a
leak has no reason to swell over minutes and mend in a step.
**12/11 evening** (S1, *The swell's shape*): **against, for the
swell**: a cylinder 18 % short through its air would be a fifth lean
and move the loop's regulation by about 5 %, and it read the same in
the swell and on the floor; the injection time did not move either.
What is left for a leak is 3's floor.

Air past the MAF leans one cylinder at idle, where air flow is smallest.
*General.* **The only candidate that predicts *load helps* directly.**
*Widened 4/11/2026 to a line entering the plenum near runner 3, and
withdrawn the same day* (*owner*, off the car): **every line joins the
intake in its common part, none nearer one runner than another**, so
whatever enters by a line reaches all four alike; what is left of H3 is
the lower manifold's gasket at runner 3, never renewed.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S19 | S20 | S22 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ✔ | ~ | ~ | ✔ | ~ | ✘ | ~ | ~ | ✔ | ✘ | — | — |

- **9/11** (S1, *The clean of 9/11*): **3's floor kept after the clean**
  (−8 to −9 % at stop 7): for, on 3; **the gas cured the weak strokes
  outright**, as a richer, quicker-burning charge would in a lean runner
  (*reasoned*): for in kind. *This bullet read "4's steady deficit kept"
  until 12/11.*
- **One cylinder throughout, and it is 3** (S1, *Every stroke named*):
  never "all four alike" on `40`–`41` (3 −14 %, 64 % of the weak strokes
  on `40`), so **the demotion of 24/10 had no ground**: **for**, at
  runner 3.
- **4/11, the two patterns on their own** (S1; *reasoned*, agreed with
  the owner): **load, the best of all** — the leak's flow is about fixed
  at idle vacuum, so its share falls as the charge grows; **the calm after
  revving, not at all** — a leak does not know what the engine did a
  minute before. **Against**, on that half.
- **For:** the regime; S14 at the thinnest charge; a leak at one runner acts
  on one cylinder, and 3 and 4 are neighbours on the lower manifold.
- **For, 12/11: the steady pattern is 3's alone** (S1, *Every stroke
  named*): 3 gives 10–20 % less warm, 4 level — one runner; cold 4 weak
  beside it. *This read "names 3 and 4 alike", a leak between their
  runners, until 12/11.*
- **5/11 evening, the lower manifold's gasket seen from below** (*owner*;
  `photos/lower-manifold-gasket-2026-11-05-*.jpg`): **at runner 4 torn,
  and looked at closely the tear may reach into the sealing face; at
  runner 3 not torn but bent, straightened by the owner the same night;
  whole at 1 and 2** (*owner*; the
  first look read both as torn outside the face, cosmetic, perhaps from
  his own hands reaching for the plugs). The gasket old, perhaps
  original. *Reasoned*: from
  below a tear at the outer edge cannot be told from one that runs in
  across the face, and only a smoke test or the manifold off says which;
  for H3 in place, not in proof. **The smoke test of 9/10 showed no smoke
  there** (*owner*, 5/11: nothing smoked below; *Against* below) — against
  a tear that passes air, with the limit that a smoke test pushes a few
  kPa outward on a cold engine, while a warm idle pulls about two thirds
  of an atmosphere inward (*reasoned*).
- **For, 12/11 night: *load helps*, measured** (*Naming the cylinder*,
  *Off idle*; `tools/drivescan.py`): 3 less 2 is −21 to −26 % of a
  stroke standing, crawling and to 1,600 rpm with the pedal light, −9 %
  pulling at idle speed, −2 to −5 % at part load, −1 to −3 % at full,
  at every speed to 5,200 rpm — a deficit that follows the manifold's
  vacuum, as a leak at the runner does. H18 and H20 predict the same.
- **The owner's reading, 12/11 night: two causes at once** (*owner*;
  the rest *reasoned*). A leak at runner 3 **and** something that
  makes all four rich at idle (N80 passing vapour, H16; or whatever
  S19's is): the ECU trims the idle 6–8 % lean for the four together,
  and 3, already lean by its leak, is leaner by that again — at the
  edge where it misfires. **It answers the strongest point against
  H3**: 032's negative idle cell no longer speaks against a leak at
  3, because the trim is the other cause's; one cylinder's leak asks
  for about a quarter of its own size the other way and would be
  buried in −6 to −8. **And it fits the load**: both the leak and a
  fixed flow of vapour are large against the idle's air and nothing
  against full load's. **His second half, the swell as N80 letting
  vapour through in waves, is not what VCDS showed**: the regulation
  (001, three rows a second, `50`) read −0.4, −0.5, −0.3 and +0.2 %
  at −23 %, through the fall, at −5 % and growing again, swinging the
  same throughout, and the injection time moved 1.5 % (S1, *The queue
  drive, and what the ECU sees through a swell*) — a wave of vapour
  under all four would have pushed the regulation lean by its own
  size, since the learnt value (032) is too slow to take it. *The one
  way round that*: vapour reaching mostly runner 3, which the single
  front probe sees a quarter of. **What tells**: 8a's new N80, its 070 runs at a
  warm stop (**14/11: 3 swelled as before on the new valve, and the one
  run, 7.8 % of the mixture in vapour, did not move its deficit**; S1,
  *The first drive on the new N80*; **15/11: 032's idle cell −9.4 % after a gentle drive on the new valve, so the rich idle trim did not go with the valve, and 3 swelled with the purge shut and open alike**, *The second drive on the new N80*) — had the rich idle trim gone with the valve, 3 would have lost
  the second cause and should have calmed even with its leak; 001 and 032
  beside 014 at every one of those stops, as planned (8f).
- **Against, 5/11** (*reasoned*): a cylinder running lean would pull
  032's idle cell positive; it reads −6 to −8 % (H4, the same argument;
  medium, the trim carries other inputs). *It said "two cylinders" until
  12/11*; one cylinder's leak pulls it a quarter as far, so this is
  weaker than it was — **and weaker again with a second cause for the
  trim** (*The owner's reading, 12/11 night*, above).
- **Against:** a large leak is refuted (`refuted.md` A7): idle air 3.1–3.5 g/s
  against VW's leak mark of 2.0, 055 inside ±1.5, 032's idle cell negative.
  **The intake smoked tight cold** (9/10) after the dipstick guide and the
  MAF clamp were put right; **the vacuum gauge** on the tee by the runners
  steady at 18–19 inHg cold and warm, higher at 2500, no flick (14–15/10) — a
  gauge on the common plenum cannot see a leak at one runner. The lower
  gasket looked alike at all four (*owner*, 20/10). The crankcase gas enters
  the common intake, so it cannot pick out 3 (*owner*).
- **Parts renewed in its name:** the upper plenum gasket (each time it came
  off), the breather and its hoses (12/10), the throttle and its gasket (2/10),
  the injectors re-seated (1/10).

**Test: none without dismantling.** Brake cleaner at each runner's head
joint and injector seat was the plan, and it **cannot be done in place**
(*owner*, 24/10): no room past the coil at 4, the runners of 2 and 3 out of
reach. What is left is the plenum and the lower manifold off, **the lower
gasket renewed** and the injector O-rings looked at — a repair that tests
by its result. **Decided 16/11** (*owner*; VW's own gasket and lower
rings, the part numbers from the dealer): he does it himself before the
belt of 7/12. **Done 17/11** (`idle-log.md`; what the open joint
showed is under *Oil soaked into the joint* below). `plan.md` 8z has
how the captured stop after it is read: **3's floor
gone or halved is H3; the floor as before refutes it**; the swell is
not H3's either way.

**The injectors' lower O-rings** (*the owner's question*, 15/11). What
is fitted (*owner*, 15/11): at the rail, four new rings; **in the
manifold, the rings the new injectors came with** — new, under plastic
caps, how long in stock not known — **on 1, 3 and 4, and on 2 a ring
off one of the old injectors**, put there on 1/10 when the second look
found 2's pinched. His question: is 2 the strongest only because it
alone has a ring that is known to seal? *Reasoned*: **not as a set** —
1 and 4 sit on the same supplied rings as 3 and give as much as 2 (`50`:
+5, +4, +7, 3 −16); **3's own ring could still leak**, and nothing in
place tests it (above). **No new lower rings were to be had, so the
old ones went back with the new gasket on 17/11**, looked at first:
**all four sound, none replaced, each oiled; injector 4's collar
sound** (*the owner*; the split Claude read off the frame of 00:43:45
was not one). The bores: an oil film,
most in 4's, then 3's (*Oil soaked into the joint*, below).

**A leak on all four runners, the common part** (*the owner's
question*, 16/11: the gasket is original at every runner, so it could
harm all four). *Reasoned*: **against, more than against 3's form** —
a leak shared by the four leans them alike, the front probe sees it
whole (not a quarter), and 032's idle cell would add fuel where it
takes 6–9 % away; the vacuum gauge on the plenum sees the sum of all
leaks and read 18–19 inHg steady (14–15/10); idle air 3.1–3.5 g/s
against VW's leak mark of 2.0 (`refuted.md` A7). And the common part is
an unevenness from stroke to stroke with no pattern over the
cylinders, where an even leak makes a mixture the loop corrects. Not
excluded: a leak small and uneven between 1, 2 and 4. **8z's stop
reads it** (`plan.md` 8z): the common part against `52` and `53`; a
clear step down would put this form in list A. Not ranked until then
(*the owner*, 16/11).

**The swell with a leak** (*the owner's question*, 16/11: is there no
logical way a leak at 3 gives the swell?). *Reasoned*, on what is
measured (S1, *The swell's shape*; *The queue drive, and what the ECU
sees through a swell*):
- **The leak cannot be what changes in a swell.** Any way the leak
  itself grows — the joint opening as the manifold heat-soaks at a
  standstill, the leak's jet disturbing injector 3's spray, fuel
  stored in a film in runner 3 and released — changes 3's mixture,
  and the regulation (001, three rows a second, `50`) did not move
  through a swell of −23 % (−0.4 to +0.2 %), nor did the injection
  time; a fifth lean on one cylinder would move it about 5 %.
- **It can be what makes 3 the one that swells.** In the swell every
  stroke of 3's is weaker, not a few missing — a slower burn at the
  same mixture. A cylinder kept a little lean burns more slowly and
  is far more sensitive than the others to whatever slows a burn
  (*general*): burnt gas left in it, a film or deposit on its valve,
  its chamber's temperature. So a fixed leak and a slow change that
  reaches all four, or 3's own seat, would show as a swell on 3 alone.
  *A conjecture*: nothing measured tells it from H1/H13 on their own.
- **Against it**: straight after a fall 3 is nearly level (−1 to −5 %)
  before settling to −7 to −9 % in two minutes, so for that time 3
  runs as well as the others with the leak in place — the leak's own
  share is small, and the floor may be the swell's first stage; and
  3 is deeper after high revs (r −0.32), which a leak does not know.
- **8z tells**: floor and swell both smaller or gone is the leak as
  the swell's condition; the floor gone alone is two causes; both as
  before refutes H3 (`plan.md` 8z, Part 2).
- **Oil soaked into the joint** (*the owner's suspicion*, 16/11: oil
  from the valve cover onto the lower gasket, S10; he cleaned round it
  at the cover's change, the gasket itself out of reach; could a
  soaked gasket, working with heat, give the swell?). **The hardened
  original cover gasket leaked onto the lower gasket for years — at
  least the ten of his ownership, never changed — and only at 3 and
  4** (*owner*, 16/11, his clarification the same day; the wrong
  gasket of 2–3/10 leaked there too,
  `photos/cover-leak-2026-10-03-cyl4-end.jpg`). *For a while that day
  this read "before 2/10 not known", a misreading of his words.*
  *Reasoned*: **as air, no** — a joint that breathes with heat changes
  3's air, which the regulation would have shown (above). **As oil,
  it is the swell's second reading** (S1, *The swell's shape*, 2: a
  liquid that gathers at 3's inlet valve and is drawn in at once, the
  commonest sawtooth there is): oil drawn through the joint at the
  idle's vacuum and pooling in runner 3 slows 3's burn without
  moving the mixture the probe sees — a few milligrams are nothing
  to lambda and much to a flame (*general*). **Against**: the cover
  has been dry since 4/10 (`refuted.md` D5), its nuts found tight
  and its joint dry, no fresh oil, on 16/11 with the upper intake off
  (*owner*), and the swells are as
  they were six weeks on (a soaked joint may hold oil long after);
  no blue smoke ever, the plugs dry; a load should not lift a pool at
  once, and it does. **For, and the stronger point** (*reasoned*):
  **The injectors out, 17/11** (`plan.md` 8z; the album, 00:31–00:43,
  each set in the order 1-2-3-4, all before any WD-40 went on the
  manifold's bolts at about 01:00): *owner* — nothing suspect anywhere,
  the injectors a little oily, which may be the oil he wiped on their
  rings when they went in. *Claude's reading of the frames, not yet
  checked by him at the part*: **an amber film on the wall of the
  manifold's injector bores, most in 4's (00:42:11), less in 3's
  (00:42:05), pale in 1's, 2's dry**; the lower rings of 3 and 4 wet
  and dark, 1's and 2's less so; and on injector 4 (00:43:45) what
  looked like a split in the grey collar that holds the lower ring
  (**not one**: the collar and all four rings sound at refitting,
  *owner*).
  **It is oil** (*owner*, at the part, 17/11), **perhaps what ran
  down from the wrongly fitted cover gasket of 2–3/10** (*his
  reading*); the bores wiped dry by him. Whether it lay above the
  lower rings only or below them too is not known.
  **The lower manifold off, 17/11** (the album, 01:28–01:59, each set
  1-2-3-4): *owner* — **no finding of consequence**; the old gasket
  certainly the original and much worn, black composite, **torn only
  at its lower strap**, so 4's ring held about half on once the
  manifold was off; **layers of oil with sludge in places on the
  manifold, at 2 and 3**; the one thing 3 may have worst, by eye, is
  **the gasket's imprint in the flange by the upper bolt**; all washed
  in benzine; inlet valve 3 stood open and its seat, as far as it
  shows, looks sound (01:47:08). *Claude's reading of the frames*:
  before the wash, **a yellow-brown line of oil along the outer edge
  of the flange at every runner, and at 4 a streak across the land
  from the edge to the port** (01:32:13), **brown oil running down
  the head below port 4** (01:29:58); the sludge in the runners is on
  all four (01:32:20–30), not on 3 alone. After the faces were
  washed, **a dark brown liquid stands round the backs of inlet valves
  2, 3 and 4** (01:44:27–01:45:06) — **not from the wash, it was there**
  (*owner*, asked the same night). Nothing in the frames marks 3
  out from 4. *Owner, as it went back together*: **the layers on the
  flange at 2 and 3 caught a nail** before they were cleaned off;
  **every bolt came undone stiffly, none loose; a steel rule sits
  everywhere on the flange**; the old gasket dirty with oil all over
  and flaking in places, so small leaks are imaginable and cannot be
  judged from the part — tenths of a millimetre are not to be seen.
  **Corrected by him minutes later**: the rule is a square's blade,
  and laid along the manifold's flange to the head **it may not sit
  quite flat — it rocks in the middle, 2 and 3 a hair proud of 1 and
  4, "not even a tenth" of a millimetre**; too small for him to
  judge, no feeler gauge put in it. *Reasoned*: proud in the middle,
  2 and 3 clamp first, so it does not account for the layers at 2 and
  3. *For a few minutes this entry had the gap at 2 and 3, Claude's
  misreading of his words.* **The liquid at the valves is evidence for
  this entry and for H18, not a new symptom** (*the owner's decision*,
  17/11): oil in the inlet ports of 2, 3 and 4, by the joint or down
  the stems; the crankcase breather would wet all four alike.
  **the oil fell on 3 and 4, and 3 and 4 are where the engine is
  worst inside** — the borescope's deposit 3 > 4 > 2 > 1 (H13), the
  inlet seats' crust thick and broken on 3, beaded on 4, an even
  band on 1 and 2 (H1), cold 4 weak beside 3. Ten years of oil drawn
  through the joint at 3 and 4 at every idle would lay that deposit
  where it lies — **a cause for H13 and H1's crust**, which until now
  had none but gentle driving, the same on all four. If so, the swell
  can outlive the leak: the deposit the oil laid stays when the oil
  stops.
- **The soaked gasket as a seal** (*the owner's question*, 16/11:
  could the oil in it have sealed the joint, so that it leaks more
  since it dried?). *General*: oil filling a soft gasket's pores does
  seal small paths, and a soft gasket that dries shrinks. *Reasoned*:
  **one finding fits it** — 3's weak strokes inside a swell fell after
  10/10 (13–14 per 1000 on `31`, `32`) and came back to September's
  21–30 between `40` (21/10) and `42` (3/11), *a finding not
  explained* (S1, *Before and after each repair*), some weeks after
  the leak stopped on 4/10, which is when a joint would have dried.
  Weak: the same weeks also brought the 44K tanks, the hose, the
  flushes, the oil and the original map, and nothing on the bus
  dates the change closer. The new gasket is metal with a coating
  and seals without oil. **8z saw it** (17/11, above): oil along the
  flange at every runner, across the land at 4, not at 3 alone. Against that too: 3 was 10–20 % short in
August on the old injectors and their rings (S1, *Every stroke
named*), so two different rings would have had to leak in the same
bore — which points at the bore or the runner rather than the ring.

### C29. "Injector 3 itself makes cylinder 3 short at idle" (`open.md` H7, its one-injector form) — measured

**Believed:** as a form of H7 since 9/2026; ranked last of list B on
12/11, because 3 was the weak cylinder on the old injectors in August
too (*the owner's argument*).
**Refuted by** the swap of 17/11 (*the owner's offer*, 16/11; `plan.md`
8z): the injector that was 3's into 2 and 2's into 3, each on its own
old lower ring. On the first warm stops after it (`54`) **3 −12.4 and
−10.3 % of a stroke, 2 +6.4 and +5.4 %** — 2 still the strongest with
3's injector in it, 3 short with 2's; the pattern of every warm idle
since 24/9 (`53`: +7 / −11 / −2 / +5 for 1 / 3 / 4 / 2). An injector
short at idle, or its ring, would have taken the deficit to 2
(`plan.md` 8z's reading).
**What it does not refute:** the rail's pressure (`open.md` H7, list A
A4, `open.md`, *Kept for later*, 8u), which reaches all four; the injector's wiring and
the ECU's driver for 3, which stayed with the cylinder (`open.md` H4,
6n).
**What would revive it:** the deficit moving to 2 on later stops, as
a fault that took a drive to show might.

### C30. "The purge valve N80 does not seal, or the ECU's purge, puts fuel vapour into the intake and makes the idle or S19's split" (`open.md` H16) — replaced

**Believed:** from 24/10 as the one cheap cause that predicted both
P0172 and the rich idle cell; P0440 stored since 1/2018.
**Replaced:** the canister found bypassed and plumbed back (11/11),
N80 renewed (14/11; `refuted.md` D14). **Measured on the idle**: neither
moved the common part nor 3's swell (`49`–`54`); the purge opened on
purpose did not deepen 3 (14/11); the ECU's own phases do not time the
swell (C25); the valve's pulses do not set the dips (6/11). **On S19**:
032's idle cell −9.4 % on the new valve after a gentle drive (15/11)
and **learnt to −7.0 % with 070's valve shut** on `54` (17/11) — the
split is not the purge's. `TEV OK` by the ECU itself on 15/11.
Moved here at the owner's word, 17/11 ("everything changed, several
drives and tests, and no correlation with the purge found").
**What it does not refute:** a new valve that fails in its turn; a
rich start after a long stand, which no running test sees (none seen
on the new valve).
**What would revive it:** P0440 or P0172 back, or 032's idle cell
moving with the purge's state in a log of 070 beside it.

**The entry as it stood in `open.md` until 17/11** (condensed the same
day; the long form in canfuel's [`5e1ddf2:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/5e1ddf2/docs/engine-health/open.md)):

*Condensed 17/11*; the owner's readings of 12/11, the slug variant, the
pulses against the dips and every drive's figures are in canfuel's [`5e1ddf2:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/5e1ddf2/docs/engine-health/open.md), this
heading.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S19 | S20 | S22 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | — | — | — | — | — | ~ | ~ | ✔ | ~ | — |

**The claim**: vapour from the canister, through a valve that does not
seal or through the ECU's own purge, is a fixed amount of fuel the ECU
did not meter — largest against the idle's small air, so a negative
idle cell with part load untouched (S19), and enough to tip the one
cylinder already short. Every line joins the intake in its common part,
so it cannot pick 3 by itself. **For**: S19 — VW's fault table names
N80 under both P0172 and P0440; P0440 stored from 1/2018 (the canister
found bypassed 11/11, `refuted.md` D14).

**What the idle has had of it, measured:**
- **25/10** (6e): engine off, a blow through N80 passed "really little";
  on the cold start no suction at its tank-side port and no liquid
  fuel; with the port closed the regulation still sat at −0.7 % on top
  of −7.8: **not the rich idle trim, cold**.
- **6/11**: the valve's pulses do not set when the dips come (engine
  speed's spectrum, the dips' timing).
- **The canister plumbed back, 11/11, and the new N80, 14/11**: neither
  moved the common part (2.7–3.1 rpm rms throughout) nor 3's swell
  (S1, *The first captured stop on the canister*, *The first drive on
  the new N80*); 3's floor read two points shallower for two days and
  was back on `52`.
- **The purge opened on purpose** (070, 14/11, 7.8 % vapour) did not
  deepen 3; **the ECU's own phases do not time the swell** (070 as a
  measuring block on `52`, b7 on 15 older stops; `refuted.md` C25).
  `TEV OK` by the ECU on 15/11.
- **032's idle cell is not the valve's**: −9.4 % after a gentle drive on
  the new valve (15/11); **learnt with 070's valve shut** on `54`
  (17/11, 8x; S19).

**What is left**: S19 only — a valve that passes vapour while the car
stands, which no running test sees, and the rich start after standing.
**Last in list A since 15/11** (*the owner's decision*); for the idle,
nothing planned; 032 at every VCDS session (8f).


### C31. "The probes' wiring and connectors on the harness side — the front probe's damaged signal-earth wire, the corroded sockets — make S19's idle cell, or reach the common part and S12 through the mixture" (`open.md` H21) — replaced

**Believed:** from 10/11 evening (*the owner's idea*): the probes were
renewed that day with their own leads and plugs, but the sockets, the
wires to the ECU and their earths were the car's; the front probe's
signal-earth wire was found worn and cracked in the harness box, the
rear's heater lead cracked beside its signal. A resistance there would
lift the front probe's reading at idle, where the heater runs most, and
give S19's rich idle cell; a contact that comes and goes would throw the
mixture of all four about — the common part off idle and S12's hopping
at a light pedal, largest where the lambda control runs (25/11). Eighth
in list A from 15/11, after its shared-earth form was settled against
(C26).
**Replaced:** both probes' sockets on the harness side renewed 25–26/11
night by the owner (new housings, every wire on VW repair wires, the
old rear probe left on so that the wiring was the only change); every
pin found corroded, the heater's worst, no earlier repair
(`vehicle-history.md`, `idle-log.md`).
**Measured after it** (8ac and 8ad, 26/11): both probes working, no
code at any read, the basic settings 034, 037 and 046 OK; **032
−6.3 / +7.8 % cold before, −3.9 / +4.7 after one drive, −4.7 cold and
−5.5 / +7.0 after the captured drive** — back towards the old wiring's
cells, not towards zero; **the stroke-to-stroke scatter by load the
four's alike and as on `54`** (`55`, `drivescan.py --cylinders`: at
1,600–2,100 rpm 47–51 % of a stroke at b7 10–27 to 7–8 at 55–70); the
common part 2.83 rpm rms; 3's floor and swell, 014 on 3, as before; the
hopping at a light pedal felt again on `55`. **Settled against by the
owner on that one captured drive** (26/11 evening), where two drives of
032 back at −6 % had been agreed: the cell was moving back and nothing
else had moved.
**What it does not refute:** the wires from the sockets to the ECU's
pins and their insulation (left to 6n, `open.md`, *Kept for later*, with the ECU's plug
off); a glitch shorter than VCDS's sample; both probes reading alike
off true (H11, settled 1/12 after 8e's new rear probe, C32).
**The probes' two ends, a month on** (26/12, *the owner's* question while release 13's
probe threshold was chosen: he still suspects the corroded wiring, and could it move the
whole reading one way; `136`, the ECU's own frames, a scratch script). *Measured*: in
31 fuel cuts of 3 s and more the front probe stands at **0 mV** at the median (5 to 95 %:
0 to 35) and the rear at 10; in 18 full-throttle pulls the front at **880 mV** (820 to
895) and the rear at 820 (780 to 835); at the warm idle both swing between some 100 and
700 mV. **So no offset upwards and no squeezed range is seen**: a series resistance or a
shifted earth would lift the lean end or lower the rich one. *Reasoned*, what this does
not see: a leak to earth that acts only on a cooler probe, at the idle — and that would
read lean and drive 032's idle cell up, where it is negative. **The measurement that
decides is an ohmmeter on the unplugged sockets** (the probe's signal and its earth to
the ECU's pins, and each to the body), not a drive. No mark changed, nothing reopened.
**The front probe's shape and speed, at every conversion** (26/12 night, *the owner* after
release 13's orders: not the threshold — 115 mV of it moved the mixture 0.08 % — but a
contact that drops out, or a slow turn; 0x6B4's ring, the probe 100 times a second,
`140`–`142` and five captures before them, scratch scripts). *Measured*, the loop closed:
- **The turn**: at the warm standing idle of `140` (24.7 minutes) the probe goes from 0.25
  to 0.60 V in **40 ms** at the median, 90 % within 140 ms, and back in **60 ms** (170);
  driving at 1,300–3,500 rpm 30 and 40 ms. The same on `136` and `132` (40 / 60) and on
  `115` (50 / 60), releases 7 to 13. A sound probe of this kind turns in under 100 ms
  (*general*); no slow turn.
- **A contact that drops out**: with the probe off, the input rests on the ECU's own
  0.435 V (`139`, the ignition on and the engine stopped: 0.435 V in every one of 8,779
  samples). **No stretch of 50 ms and more within 10 mV of it with the loop closed** on
  `140`, `141`, `142`, `120`, `115` or `108`; `136` has three passages of 50 to 60 ms on
  the way across. Every longer one is a cold start's first seconds, the probe not yet
  hot and the controller at nought.
- **A spike**: no sample more than 0.10 V off both its neighbours in some 77 minutes of
  standing idle on `140`–`142`; the largest step in 10 ms 0.305 V, on a turn. The range
  −0.010 to 0.920 V.
- *What this does not see*: a break far shorter than 10 ms, though none was caught as a
  spike; the rear probe, which has no ring; the heater's wires. **Nothing of a bad contact or a tired probe is seen on the front probe's
  signal.** No mark changed, nothing reopened.

**What would revive it:** 032's idle cell moving to near zero and
staying there with nothing else changed, or a probe code; the scatter
off idle changing at a light load after work on the probes' wiring.

**The entry as it stood in `open.md` until 26/11** — the fit table
(S1 ~, S12 ~, S19 ~, the rest —), every for and against, *Found at the
harness*, *Why a probe's fault shows most at a light load*, *8h, the
loads at a warm stop*, *Opened*, *The drive after the sockets* and *The
captured drive on the sockets* — is in canfuel's [`1c9d9b8:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/1c9d9b8/docs/engine-health/open.md),
the heading *H21*.

### C32. "Both lambda probes read alike off true — the front one rich in the idle's cool exhaust, so the idle's true mixture lean" (`open.md` H11) — replaced

**Believed:** from 10/10 (*the owner's request*, a weak hypothesis
written down so that it is not argued again; *the owner's suspicion*,
9/11, of its idle-only form): a front probe reading richer than the
mixture only at idle — the coolest, slowest exhaust — makes the ECU
lean the idle (032's negative idle cell) with part load untouched, and
the idle's true mixture lean; the rear probe would show it behind the
converter. Ranked A4 in list A from 17/11.
**Replaced:** both probes new on 10/11 (Bosch `0 258 006 978` front,
`0 258 010 032` rear); the rear one failed (D13) and the old rear went
back 12/11; both probes' sockets renewed 25–26/11 (C31); **a new rear
probe, the same part, fitted 30/11 night** (*the owner*;
`vehicle-history.md`).
**Measured after it:** on 10/11 the five marks set beforehand failed
(032's idle cell back at −6.3, `IdleHealth` 48–90, 3 the weak one
again; the second spoilt by D13); **on 8e's captured drive, 1/12**
(`56`, `changecheck.py check 56`, recorded under 8e): the new rear
probe healthy, 032's idle cell −4.7 % warm against −5.5 cold before —
inside its drive-to-drive noise, not towards zero — and **the idle as
before** (the grade 54 as on `55`, the common part 2.98 rpm rms, 014
88 % on 3; 3 as predicted on three figures, against on one, its floor
−9.4 % against −7.4, not shown on one). **Settled against by the
owner, 1/12** — his word of 26/11 that H11 is settled after 8e's new
rear probe, and Claude's proposal the same day.
**What it does not refute:** **the hydrogen form** — cylinder 3's
uneven burn making a new front probe read rich too, a point or two at
idle — kept as a cause of the idle cell in `lambda-adaptation.md` M4;
a probe slower from rich to lean than back (not compensated, SSP 175);
the rear probe's swing at a warm idle, which is D26 (S29) (the
converter's store or air between the probes, H2's second zone).
**What would revive it:** 032's idle cell near zero after a new front
probe alone, or a four-gas reading at idle lean where the front probe
reads stoichiometric.

**The entry as it stood in `open.md` until 1/12** — the fit table
(S1 ~, S2 ~, S3 ~, S12 ~, S14 ~, S19 ~, S29 ~, the rest —), *What is
left: the idle-only form*, *How a probe can read rich at idle only*,
*Both probes replaced, 10/11*, *The rear probe's trim, and the idle*
and *8e read, 1/12* — is in canfuel's [`cd6675e:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/cd6675e/docs/engine-health/open.md),
the heading *H11*; the full text before 17/11's condensing in
canfuel's [`5e1ddf2:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/5e1ddf2/docs/engine-health/open.md).

### C33. "The remap of 6/2018 makes cylinder 4's knock retard or S19's part-load cell" (`open.md` H14, its full-load half) — replaced

**Believed:** from 16/10 (*the owner's request*); its idle half went to
C23 on 3/11, and the full-load half stayed open for S4 and S19's
part-load cell, the corner of highest load being the only one the remap
changed.
**Replaced:** the original map written back at the tuner on 3/11
(`vehicle-history.md`).
**Measured after it:** **S4 on the original map on every drive since**
— cylinder 4 retarding at 3,000–4,700 rpm to 12.7° on 12/11 (`49`),
12.0 on 26/11 (`55`), 9.0 on 2/12 (`62`), against 11.2° on the remap
(`40`), mostly where the two maps' advance is the same (D21);
**S19's part-load cell +6.3 % settled on the original map**, where the
remap's leaner corner should have left it at about +1 to +3; the
full-load air, advance and b7 the same on both maps (the table below).
**Settled against by the owner, 2/12/2026.**
**What it does not refute:** that the remap deepened 4's retard while
it was on (11.2° against 6.0° on 3/11, then 12.7° on the original map
on 12/11 — the depth reads as the day's, not the map's).
**What would revive it:** a read of the ECU showing it does not hold
the original after all (as C23).

**The entry as it stood in `open.md` until 2/12**, moved here whole:

*Added 16/10 at the owner's request as the idle's ignition or its margin;*
**the idle half refuted 3/11** by the tuner's files and the drive on the
original map (`refuted.md` C23, *agreed with the owner*). What is left is
what the remap did change: the corner of highest load.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S25 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ✘ | — | ✘ | ✘ | ~ | ✘ | — | ✘ | ✘ | — | ~ | — | — | — |

**What the remap changed** (the two whole flashes from the tuner, 3/11;
compared byte for byte, the files not kept here; the tables with every
cell in the owner's private artifact *Beetle AQY remap diff*). Both
images carry the same identification, `06A906018EJ … 0261206327
1037352075 … M5.92`. **462 bytes differ**: 257 are erased flash (0xFF)
written 0x00 after the calibration, most likely the tuning tool's
checksum area, and **205 sit in five 16-point tables**, every one of them
only in its **last three or four columns and from the fifth row down**:

| table (address, size) | by its shape (*reasoned*, no map definition) | the remap |
|---|---|---|
| T1 (`0x09C03`, 16×16) | a fuel factor, values about 128 = 1.0 | **−6 to −7 counts, about −5 %** |
| T2 (`0x09E09`, 16×16) | a fuel factor on other inputs | **−4 counts, about −3 %** |
| T3 (`0x0B750`, 16×16) | ignition advance, rising with speed, falling with load | **+1 to +4 counts** |
| T4 (`0x0B8C6`, 16×12) | a smaller ignition table | **+1 to +3 counts** |
| T5 (`0x0B9AA`, 16×16) | a second ignition table, a little higher than T3 | **+1 to +5 counts** |

Taking the rows as engine speed and the columns as load, which is how the
advance tables fall: **less fuel and more advance at high speed and the
highest load, nothing anywhere else.** At Bosch's usual 0.75° a count,
+0.75 to +3.75° (*general*; this ECU's scale not read). **Not touched**:
the idle region of all five, and every other byte — so not the idle
speed, the idle advance, the misfire detection (route 6), the limiter,
the overrun cut or the MAF's curve (`refuted.md` C22). A classic mild
remap of a naturally aspirated engine. The axes are stored as
increments; no map definition for this software is public (searched
3/11; the image names its source `DAMOS39M / 39M02G3-S`).

**The axes, fitted** (3/11, *reasoned* from measurement): T3 laid over
the advance VCDS 003 read on the original map (`vcds-step5a-*`, 1,642
samples without knock retard, 16 full-throttle points at 2500–6250 rpm).
**Rows: 40 rpm a count** (the full-throttle line fits to 0.85–1.1° RMS;
part load alone gives 42). **Advance: 0.75° a count, offset about −25°**
(a free fit gives 0.8–0.9; 0.75 with −24 to −26.5 fits nearly as well,
and part load alone gives −25). **Load: full throttle sits at about 120
counts of the column axis** (115–130); at the usual 0.75 % a count
that is about 90 % relative fill, which is assumed, not fitted. Read
that way:

| table | the change begins at | full throttle at ≈120 | reached |
|---|---|---|---|
| T1 fuel −5 % | 1400 rpm, column 90 | between columns 110 and 130 | **yes, wholly** — and heavy part load (≈108) too |
| T2 fuel −3 % | other axis types, units not known | — | not known |
| T3 advance | 1880 rpm; column 130 (+1), 140 (+2), 160 up (+4) | just below 130 | **practically not**, half a count at most |
| T5 advance | the same columns | just below 130 | **practically not** |
| T4 advance | 1880 rpm; column 110 (+1), 120 (+2) | on 120 | **yes, +2 counts ≈ +1.5°**, if the ECU uses it |

So **the advance at full throttle reads the same on both maps because
the added advance lies above the load the engine reaches**; and **T1's
leaner fuel reaches full throttle and heavy part load**, where the
lambda loop runs and the multiplicative cell of 032 would learn it back
— the remap's +5.5 to +8.6 % (S19). T4's lower values fit a knock-safe
table that advance falls back to; raising it would let more advance stay
under knock, which fits cylinder 4's deeper retard on the remap
(*reasoned*, not settled).

**What the remap was worth** (*the owner's question*, 3/11; *reasoned*).
At full throttle the lambda loop is off, so T1's −5 % did reach the
mixture there — but **the learnt multiplicative trim (032's part-load
cell) is applied in open loop too** (*general*, Bosch Motronic), and on
the remap it had learnt +5.5 to +8.6 %, so at full throttle it gave back
most or all of what T1 took, as far as that cell was T1's and not the
MAF's. The added advance lies above the load the engine reaches (T3,
T5); only T4's +1.5° is reached, if that table is used. **Measured**:
the same full-load air, advance and b7 plateau on both maps. So **the
gain was small to nothing on any channel read here**; what is not read
is the full-load lambda itself (no wideband probe) and T2's inputs, and
there was no dynamometer.

**Where it still reaches** (*reasoned*):
- **S4**: more advance and less fuel at full load is what makes knock;
  on the remap cylinder 4 retarded to 11.2°, on the original to 6.0° on
  3/11 — **and to 12.7° on 12/11**, mostly at 3,500–4,600 rpm where the
  two maps' advance is the same (S4, *Since 12/11*). *This said "the
  remap deepened 4's retard" until 12/11*: the depth is not the map's;
  it did not make 4 the one that retards either.
- **S19's part-load cell**: +5.5 to +8.6 % on the remap, +3.1 after one
  drive on the original, +3.9 after two, **+6.3 on 6/11, settled**
  (S19). If T1/T2's leaner corner reached loads the lambda loop runs at,
  the cell would have fallen to about +1 to +3 on the original map; it
  did not, so **the map does not explain it**.
- **Against both**: VCDS 003 reads the same full-load advance on both
  maps (below), so either the engine does not reach those columns, or
  knock control takes the advance back.

**The pulls of the second drive, 3/11 evening** (`43`,
`vcds-step5b-pull-014-003-020.csv`; the pull in 4th asked for the
converter, [`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md) question 8): two in 4th from
2,250–2,380 rpm to 5,760 at 91–97 °C of oil, then full-throttle runs in
2nd–5th at 101–105 °C. **The pulls in 4th were short of air**: 33.6 g/s
at 2,400, 66 at 4,500, 74 at 5,000 and **flat at 75–76 g/s from 5,000
up**, against `42`'s 76 / 82–83 / 85–87 and this drive's own later
runs, 79–81 at 4,500 and 86–89 at 5,200 (`vcds-step5b-warm-014-055-003.csv`);
the advance 1–5° higher, as a lower load asks. **b7 155 at 2,400 and
167–171 from 4,000 to 5,200**, against 169 and 183–187 on `42`'s first
pulls and 185 and 192–198 on `19`; the later runs read 192–196 at
4,500–5,000, as `42`'s and `19`'s did. So 2,400 rpm was held long enough
but not on full air: **the torque scale is neither confirmed nor moved**.
`42` showed the same in kind, smaller (its first runs 181–192 against
196–206 later, on 5–11 % more air, `idle-log.md`). **What admits less
air on the first pulls of a drive is not read**: no group logged has
the intake air temperature, and a MAF reading low would lower b7 the
same way, since the ECU computes b7 from its load (*reasoned*). **Not
pursued, not a symptom** (*the owner*, 3/11): perhaps the engine needs
to be warm for longer before it takes its full air; he felt the pulls
of this drive weaker too.

**The ECU** (`vcds.md`): Bosch M5.9.2, hardware `0261206327`, software
`1037352075` V04, 256 KB flash. No map definition is public.

**The drive on the original map, 3/11** — the measurements behind
`refuted.md` C23 (`42` and `vcds-step5a-*`, fresh adaptations), on
what the cleaner and the adaptations cannot move:

| | remap | original map, 3/11 |
|---|---|---|
| warm idle advance (`idleadvance.py`) | median 3.0–3.8°, p10 0–0.8, p90 6.0–6.8 | **3.0°**, 0.8, 6.8 |
| full-load advance, 3500 / 4500 / 5000 / 5500 rpm (003) | 19.5 / 21.8 / 22.5 / 23.6° (`40`) | **19.5 / 21.0–21.8 / 21.8–22.5 / 24.0–25.1°** |
| full-load air, the same speeds | 58 / 77 / 81 / 88 g/s | **55–56 / 76 / 82–83 / 85–87 g/s** |
| b7 at full throttle in 3rd, 4000 / 4500 / 5200 rpm | 187 / 192 / 187 (`40`) | **185 / 189 / 187** |
| the overrun cut (`coastscan.py`) | 0.8–1.6 s after the lift, back at 1,300–2,400 rpm | **0.76–1.39 s, back at 1,463–1,848** on the coasts that ran down to idle |
| 014 at idle / under load | counting / 15 in about 4,300 | **0 / 0 in 1,388** |
| 020, cylinder 4 at full load | 40 %, to 11.2° (`40`) | **41 %, to 6.0°** (S4) |
| `IdleHealth`, warm | 80–105 on the display (28/10–2/11), 61–67 on `40` | **54 ± 3** settled into a stop, 63–77 near home |

**Read** (*reasoned*): **the advance, the air, b7 and the cut are the
remap's to within a VCDS step**, at idle and at full load. **014's zero
and `IdleHealth` inside the stop are not the map's**: the files show the
idle region and the detection untouched, so they are the fresh
adaptations or the engine on the day; 5b read them again: **014 counted
on `43`** at `42`'s load, so its zero was the fresh adaptations (S3). The idle cell
of 032 came back at once (S19), so the split is not the map's either.

### C34. "The timing belt a tooth out — the valve timing sets the burnt gas kept at idle, on all four" (`open.md` H24) — replaced

**Believed:** from 13/11 (8i: the cam's mark set, the crank pulley's
notch 30–60° of crank short of a groove on the block by eye, 2–5 cm
along the rim by the owner's fingers): the cam a tooth or more out
makes the common part — the small unevenness on all four, the same at
every warm idle since 24/9 — through the burnt gas kept at idle, and
the lambda swing's weak strokes at the lowest load (a diluted burn).
Kept first in list A by the owner 13/11–17/11 and again from 1/12;
numbered H24 1/12.
**Replaced:** the timing belt, its tensioner and idler, the water pump
and the ribbed belt renewed, and a new alternator, at a garage 8/12
(`vehicle-history.md`). **The garage: "the timing was OK, only the
belts stretched"** (*the owner*); how they set TDC and the marks'
photographs not reported. The crank pulley has no rubber (*the owner*,
8/12: bolted and pinned), so a slipped damper ring was out before it.
**Measured after it:** **Step 1's captured drive, 8/12** (`63`, by the
protocol: 18 pulls, a 25-minute warm stop; `changecheck.py check 63`,
recorded as "Step 1 belt", the prediction written in `plan.md` before
the garage): **the common part 2.96 rpm rms against 2.82** on `60`–`62`
and the grade 50 against 64, both inside their drive-to-drive noise —
**H0's `common=` and `grade=` met, H24's `common−` and `grade−` not
shown**; the air a stroke at full throttle 442 mg against 468, against
H24's `wot_mg+` but within that figure's own spread (411 and 525 on
`60` and `61` the same morning); 3's floor and swells as before.
Before it, against more than about a tooth: the full-throttle air
(485–535 mg a stroke), the torque curve's shape from 135 pulls (no top
traded for bottom), the empty fault memory. **Settled against by the
owner, 8/12**, on Claude's question after the reading.
**What it does not refute:** that a stretched belt retarded the cam by
a fraction of a tooth before 8/12 (*reasoned*), which the capture would
not show; that the groove 8i read against is a real TDC mark — the
garage's count was not reported, so 8i's 30–60° stays unexplained (the
groove not at TDC, or the eye).
**What would revive it:** the common part or the grade moving clearly
on a drive after a future belt or cam-phase change, or 6r's scope
putting the cam's edge off the crank's by a tooth.

**The entry as it stood in `open.md` until 8/12** — the fit table, the
marks of 8i, VW's references, the torque curve, the hearsay, the
garage and the captured drive after it — is in
canfuel's [`dd9fb38:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/dd9fb38/docs/engine-health/open.md), the heading *H24*; its
row A1 in *The idle's candidates, ranked* the same.

### C35. "The air mass meter's low state is warm air drawn in — the reading right, the air thinner" (C46 (H23), its intake form) — measured

**Believed:** 9/12 (the sixth research, C46, *The intake's
temperature*): air 40–50 K warmer is 13–17 % thinner, so an intake
drawing warm air on some drives would lower the real air at full
throttle by the low state's amount — the meter right, and only the
acceleration figure wrong. Already unlikely the same day: **no
warm-air intake on this car** (*the owner*, off the car: the air box
draws from the front, by the driver's headlight); VW's warm air trap
`06A 253 041 AD` belongs to the 1.6 engines.
**Measured:** **`step2`, 10/12** (`66`, VCDS 014 003 004 through
twenty pulls; *measured*): **G42 — the air's temperature in the meter
itself — read 7.5–10.5 °C through every full-throttle pull of the
first half** (03:05–03:18, to 5,500–6,300 rpm), the outside air of a
December night; 16.5–25.5 °C only at the pulls straight after the
standing idles, the bay not yet flushed. **The meter read low on that
cold air and then high on the same air**: its first nine pulls low (b7
149–160 at 4,500 rpm, 397–425 mg a stroke) at 7.5–9 °C, every pull from
the tenth high (b7 181–186, 442–488 mg) at 9–10.5 °C (*corrected 10/12*:
first read as a low drive throughout, on the drive's median b7 157,
until *the owner* saw 80+ g/s at the last pulls). **Settled against at
the reading** (it was a reading of H23's, not a ranked hypothesis; H23
itself stands).
**What it does not refute:** that the air the meter sees differs in
some other way (its film, a pull's pulsation — C46, *What the
literature says*).
**What would revive it:** G42 at the pulls of a low drive markedly
above the outside air, or above a high drive's in the same weather.

### C36. "The air mass meter's low state is a fault on its signal's voltage — a corroded or wet wire, a leak between wires in the loom by the ECU, or a damp board in the ECU" (C46 (H23), its electrical forms of the two states) — argued

**Believed:** 9–10/12 (C46, *What the literature says* and
*A wet loom, and the old meter's high reading — one cause?*): a loss on
the signal's wire, earth or reference, and then — the loom by the ECU
having stood in water for a long time (*the owner*, 10/12) — a leak
between two wires through wet insulation, towards G42's wire the one
form that read low by more per cent at more flow; and (*the owner's
question*, 10/12 evening) a damp ECU whose board leaks the same way.
Bosch's curves had already left the plain losses short of the pattern
(9/12).
**Argued against:** **C46, *Only with the throttle open***
(10/12 evening; *measured*, 003 by throttle angle and engine speed,
`60` low against `61` and `62` high on one day, `65` low, and the
samples between same-state pulls within `43`, `53`, `54`, `63`,
`66`): **up to about 35° of throttle both states read the same air**
(0.98–1.08; within the drives a median of 1.04), the deficit only
where the throttle stops throttling (0.83–0.91 at full throttle at
every 500 rpm to 6,500), and **at one reading, about 35 g/s, it is
there at full throttle and not at 35–50° and 2,000–3,000 rpm**. A
fault on the voltage reads alike at one voltage whatever the
throttle (*reasoned*). And it would pass the flow's own scatter
through, where the low state's b7 scatters 0.12 % frame to frame
against the high's 0.41 %. **Settled against with the owner's
agreement, 10/12 evening** (it was a set of H23's forms, not a ranked
hypothesis; H23 itself stands).
**What it does not refute:** H23's contact on the meter's earth
(contact 3) as the idle's governor form, which reads *high*, not low;
the old meter's high reading of September (its plug, 8ae); the wet
loom and a damp ECU as H22's (*Water in the ECU's bay*); and the two
states' other forms — the meter's reading of a wide-open flow, the
ECU's handling of full throttle, unmetered air opening at full torque
(C46, *The ECU's own software?*).
**What would revive it:** a fault that comes only with the engine at
full torque — a contact or a leak the engine's roll on its mounts
works at a pull, smoothed by the ECU's input filter — would escape the
argument; against it, the 35–50° cells at 2,000–3,000 rpm, near full
load, read alike (few samples, 12 against 34) and the share holds at
one figure from 2,500 to 6,500 rpm while the torque falls. **The
signal's voltage at full throttle beside 003 holding while 003 falls**
would not revive it (that is the ECU); **the voltage stepping down
with 003 at full throttle and not at part throttle** would.

---

### C37. "Cylinder 3 burns slowly — its burn some degrees behind the others', so the late idle spark costs it most and earlier spark would mend it" (`open.md` H13, its slow-burn form for 3) — measured

**Believed:** 12–13/12 (`evidence.md` S1, *Charge or burn* and *What Stage
Z 4 changed, measured*; `plan.md` at 27bb6c3, *The spark series*, as of [`8a72062`](https://github.com/PoJD/canfuel/commit/8a72062)): deposit in 3's
chamber slowing its early burn, the form of H13 that reads as a burn
about 4.5° behind the others' — the size that gives 3's floor of −6.9 %
at the original's lever. It would move 3's floor with the spark's
lever, **about 0.4 points a degree of advance**: −9 to −10 % at 8 steps
later, −4.4 to −5.1 % at 8 earlier. The series was built to tell it
from no slow burn.
**Measured against:** **the spark series, 12–14/12** (`67`, `69`–`73`
and the original's long stops of December; `evidence.md` S1, *The spark
series read*): five spark settings at the warm stop from −4.4° to
+9.8°, the advance read off 003 at each. **3's floor −7.0 % at −4.4°,
−7.1 at −2.8°, −7.6 and −5.7 at 0.4°, −7.8 at 2.8°, −6.9 (seven
captures) at 3.3°, −8.5 at +9.8°**: over thirteen captures **−0.13 ±
0.09 points a degree** — six standard errors from the slow burn's +0.4,
and on its wrong side (3 a little worse with earlier spark). 3 over
the whole stop, its weak strokes and its swells' share flat as well.
With `58`'s level stop in, −0.08 ± 0.18, still 2.7 errors away. The
same spark moved the charge 1.7 % a degree, the governor's slow swing
and the others' scatter as reckoned, so the lever was there to read.
**Re-read cylinder by cylinder, 14/12 night** (`evidence.md` S1, *The
spark series, cylinder by cylinder*): on the images after top dead
centre 2 stood 15–18 % over the mean and 4 7–12 % under it, opposite
ways, so the mean the slope leaned on held; **3's floor is as flat
minute by minute** (a degree earlier −0.10 ± 0.28 over 23 captures),
**against 1 alone, and with each image's own spread of a stroke over
its two values**; 3's own scatter did not rise with the late spark
where 1's and 4's did. It stands.
**What it does not refute:** deposit on 3 in its other forms — at a
seat holding the valve off (H1's dilution, which the series reads as
flat and so neither confirms nor refutes), in the port, or as a cause
of the common part on all four (A2, which the same night read weakly
for: the common part followed the spark — by cylinder not in the
deposit's order, 14/12 night). **Settled with the owner**,
14/12.

### C38. "The air mass meter itself reads low in its low state — a film slowed by a deposit or water, a pull's pulsation read low, or unmetered air opening at full torque" (C46 (H23), the two states' last forms) — measured

**Believed:** 9–16/12 (C46, *What the maxima follow*, *The
ECU's own software?*): with the signal's voltage settled against
(C36) and warm air (C35), what was left for a reading 13–17 % low only
with the throttle open was the air the sensor sees at a wide-open flow,
a gap between the meter and the throttle that opens as the engine rolls
on its mounts, or the ECU's handling of full throttle.
**Refuted by:** **C46, *The low state is the load's cap***
(16/12; the code *read* in `ecu/README.md`, *The altitude factor, the
throttle model and the cap*; *measured* with `tools/altfactor.py`).
The ECU cuts the meter's load off at a cap — a map on engine speed and
throttle × its altitude factor × the intake air's factor — and VCDS's
load field is the load over that same cap: **the field stands at its
top, 99.5 %, in 142 of 145 full-throttle samples on `60`, 48 of 48 on
`65`, 52 of 56 on `66`, 129 of 129 on `81`**, and in none of 207 on
24/9 (`19`, the morning's drive, still on the old meter, changed that
afternoon: noted 16/12, the audit's A008.4). The factor rebuilt from the logs starts each drive after a reset
at the code's reset value (0.90) and falls to 0.60–0.65 within minutes
of part-throttle driving, the pulls on the cap from then; `loop1`'s
006.4 read 0.648 directly. With the cap clear the meter reads the
throttle model's air to 3 % at full throttle (24/9, 4/10, 9/10). It is
the last of the three the section named: the ECU's handling of full
throttle.
**What it does not refute:** H23 as it was then worded (a contact or
the signal otherwise off, through the governor's model to the idle;
**reworded 16/12**, *the owner*, to the ECU's throttle model against
the throttle body of 2/10) and the old meter's high reading of
September; **that the factor is low for a
cause**: the engine takes about 0.6–0.7 of the throttle model's air at
20–35° of throttle since the throttle body was renewed on 2/10
(C43 (H8), H23) — the model against the body, not the meter.
**What would revive it:** a low pull with the load field under its top
— 003's air down by a tenth or more against a high pull at the same
speed while 014.2 reads below 99 %.

---

### C39. "A richer idle mean through the bias map `0xA627` would help the idle — the rear loop holding it lean" (`plan.md`, the lambda loop's three levers, the second) — argued

**Believed:** 15–18/12 (`plan.md` at 27bb6c3, *The lambda loop in the code*, *The
three, and their order*; the audit's A006.2): with the swing made
smaller, a mixture a little richer at the warm idle (about λ 0.98–0.99)
would give every cylinder, 2 and 3 above all, more margin; the bias
map's idle cells are the only ones on the lean side (123, five updates
lean; the rest 128–137).
**Settled against by:** the code (18/12, `ecu/README.md`, *The rear
loop and the bias*) and the rear loop read at the warm stop of `88`
(18/12 night). **Dropped by the owner**, 18/12 night: the gain next to
nothing.
- **The lever is weak by design** (*reasoned*, `ecu/lambdasim.py`): a
  step of the map holds the command at its peak one controller update
  longer, **about 0.008 % of mixture a step on the 6 / 20 image**;
  +0.25 % needs about +40 steps, +0.5 % the byte's end, and every step
  lengthens the cycle — 1.35 to 2.1 times as long, the command sitting
  rich: the mean bought with the slow, lopsided swing that 6 / 20 was
  built to remove, and more carbon monoxide at the idle (*general*).
- **The rear loop does not ask for it** (*measured*, `88`, 033 036 037
  as measuring blocks after 37 minutes of the warm stop): the rear
  probe 036.1 at **median 0.535 V, over 0.63 V in 39 % of the samples**
  — the richest-lying of the six warm-idle logs of 036 (medians
  0.14–0.59 V); the integrator 037.3 at **0.0** throughout, nowhere
  near its ±127; the proportional part, through the curve at `0xA9B3`,
  at a mean 149 against its set 113, **already asking richer**, as at
  every warm idle logged. The condition the plan wrote down for a
  richer bias — 036.1 lying low most of the time with 037.3 at a limit
  — is not met.
- **The idle's fault is not the mean's** (*measured*, `88`): the stop's
  mean calm (the grade 40), its fault one cylinder's — 3 −3.6 %
  against 4 +2.3 % in the first 25 minutes. A common shift feeds all
  four alike and leaves the split; the per-cylinder fuel factor is the
  lever for that.
**What would revive it:** 036.1 at warm stops lying low most of the
time with 037.3 at a limit — the rear loop wanting richer than it can
reach; or a wideband reading (declined 6/12) showing the warm idle
lean of λ 1.
**Read again with the ECU's frame** (24/12; 29 warm stops, 1,877 weak strokes
set against the mixture of their moment; *measured*, the hold *modelled* on the
loop's own rule): a quarter of a per cent richer would take some 7 to 9 % of the
weak strokes away — under what a stop can show, whose weak strokes differ by
some 20 % from one twenty minutes to the next — and the map brings +0.1 / 0.2 /
0.3 / 0.5 % for 10 / 20 / 40 / 60 updates of the hold, the loop's turn 1.5 → 2.0
s at the last. It stays settled.
The whole reading — the map, a step's worth, the rear
loop's PI, how an edit would be read — is in git:
[`plan.md` at f58a011](https://github.com/PoJD/aqyecu/blob/f58a011/docs/engine-health/plan.md),
*A richer mean through the bias map*.

### C40. "It is the larger charge that calms the idle when a load is switched on — so an image that makes the idle's charge larger would too" (`evidence.md` S1, *Load smooths it*, as it read to 24/12) — measured

**Believed:** 19/10 to 24/12: the idle at about half its grade with every
consumer on, and calmest with the A/C, which was taken to double the charge (by
0x280 b7, which is the torque the ECU wishes and not the charge). The late-spark
series of 12–14/12 and `ecu8` were read for it.
**Refuted by:** the radiator fan, which switches a load of 0.15 V on and off by
itself inside one stop (`evidence.md` S1, *The electrical load*; 170 turns of 24
captures, 24/12). **The scatter falls by 18 % within a second for 3 % more fuel,
and is back within two seconds of the fan's going off with the charge still 1.5
to 2.3 % up**; without a load, inside a stop, a per cent of charge is worth 0.1 ±
0.65 % of scatter. The A/C's own calm does not go with the charge it adds. And
the series had 12 to 16 % more air with 3 as before (S1, *The spark series,
cylinder by cylinder*).
**What goes with it**: the volts, the lower speed and the inertia of what is
switched on, each settled against in the same place.
**What it does not refute:** that a load calms the idle — that is measured, on
all four alike. What in the load does it is *not known* (`plan.md`, *The ribbed
belt's tensioner, filmed*; `../proposals.md` A8).
**What would revive it:** more charge at a held spark and load with the scatter
down by more than the drives' noise.

### C41. "The knock control relearns after the battery is disconnected, and that is why S4 changed between logs" (`open.md` H6) — not refuted, without an object

**Moved here at the owner's word, 27/12/2026**: its one symptom, S4, was
closed the same day (D21), and it explains nothing else that is open. **It
was neither shown nor refuted**; against a reset alone stands `42`, below.
**What would revive it**: S4 reopened, with a retard that differs before and
after a battery disconnect or a write.

**H6 as it stood**: explains how S4 changed between logs, not S5. **Test:** 020 + 026 after a few
hundred km without a disconnect. **18/12, from the bus** (D21, *The pulls
020 never rode*): the large retard as the plate opens — a stored value
put back — faded from 17/11 on and has stood once in 292 pulls since
8/12, through which the battery was off or the ECU written every day or
two; but a reset alone does not make it go: `42`, the first drive after
the write of 3/11, held two within the hour. **What would show it**: the
converter's `DrvRetard` over the weeks an image stays — its version
3.0 is in the car since 19/12.

### C42. H5 — Something in cylinder 2's knock window — 020's and 026's field 4 — that is not combustion (S5) — closed 27/12/2026, not refuted, without an object

**Moved here at the owner's word, 27/12/2026.** Its one symptom, S5, was closed the same day (D22). **What makes the noise in
cylinder 2's window was not found**; that it is there with the fuel cut speaks for
this entry. G61's torque and connector were never looked at. **What would revive
it**: S5 reopened.

**H5 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

By the ECU's code field 4 is cylinder 2's, heard by G61, the sensor it
shares with cylinder 1 (`refuted.md` D21, *Which cylinder a field is*; the code taken
as it stands, the owner, 17/12; "cylinder 4's" before). The ECU books
anything in that window to cylinder 2: **G61**, its torque or connector;
a loose part buzzing in a speed band. **For S5 only** — 026 high with no
load. **Against it for the knock, S4** (closed 27/12,
`refuted.md` D21; 17/12): the retard comes at tip-ins and on
pulls, on the cylinder that burns best, and the knocks under 4,800 rpm
fell from 5.4 to under one a 10 minutes with the throttle model's fit,
which touched nothing mechanical (`refuted.md` D21, *The whole map by cell*) — real
knock. **18/12, from the bus** (`refuted.md` D21, *The pulls 020 never rode*): the
large retard as the plate opens had faded weeks before the fit — 16 of
88 pulls to 17/11, 2 of 62 on 26/11–2/12, one of 219 on 8–16/12 — so
that fall is not shown to be the fit's, and this argument loses that
leg; the tip-ins and the best-burning cylinder stand. **21/12, by the
intake air** (`refuted.md` D21, *The knock by the intake air*): on one image the
knocks at 4,800–5,900 rpm rise about threefold with each 8–10 °C of
intake air, on cylinder 2 and on 3 alike (13 and 8) — what combustion
does and a loose part or a sensor's connector does not (*general*).
**22/12, on the frame** (S5): 2's window reads a fifth to two thirds over
1's from 2,500 to 4,500 rpm with the fuel cut as at full throttle — for
S5, the engine's noise and not combustion; and in `103`'s part-throttle
spell on 2 the window stood at its highest (88 against 38) — the one
stretch where the knocks booked to 2 could be the window's
(`../proposals.md` C26).
Lead 4's plug
end (`refuted.md` C24) and injector 4's click (B7)
were cylinder 4's and say nothing of this window.

| S1 | S1s | S2 | S3 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | ✔ | — | — | ✔ | — | — | — |

**Tests** — *Kept for later*, 8w since 15/11 (*the owner*): **G61's**
torque and connector (G66 hears 3 and 4); S17's resonance placed by a
slow sweep in neutral to about 3,500 rpm, the flex first (the garage at
Step 1, 8/12, found nothing else; *the owner*, 27/11); the neutral 026
holds and a 020 drive against `vcds/vcds-step2c-020-026-003.csv`.

### C43. H8 — Idle air control and the throttle body — closed 27/12/2026, argued

**Moved here at the owner's word, 27/12/2026.** The throttle body is new since 2/10 and the unrest outlived it; at a settled warm
idle the air regulator has next to nothing to do, no proportional part and the
differential one switched off in the data (24/12, below); it acts on all four
alike. **What is left of it is the arrival after a write**, until the idle's air is
learnt, and that has its own routine (`plan.md`, *After every write*). **What the
idle's spark does is not this entry's**: the last tooth is in the car (`open.md`
S1). **What would revive it**: the regulator (055.2) away from nought through a warm
idle once the air is learnt, or a plate that wanders.

**H8 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

| S1 | S1s | S2 | S3 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | — | ~ | — | — | — | — | — | — | — |

Kept because it is in the idle air path, not because anything points
here.

**The throttle body's plug** (8/12, *owner*; album 22:25–22:45,
`idle-log.md`): its rear wire seal crumbled, dirt between the wires, the
terminals clean; cleaned, sealed with tape. **Read on `65`**
(`changecheck.py check 65 --record "throttle plug"`): **the plate 2.49°
(003) against 2.48, met; the slow swing 3.44 rpm rms against 4.07, a
shift of −0.8 in its own noise — H8's `hunt_rpm-` not shown**; H0's
`common=` and `grade=` met (2.76 rpm rms, 46). No effect, as the owner
expected.

**The new throttle body against the ECU's throttle model** (16/12; C46,
*The low state is the load's cap*; *measured*, `tools/altfactor.py`):
since the body was renewed on 2/10 the engine takes about 0.6–0.7 of the
air the model expects at 20–35° of throttle, against 0.97–0.99 on 24/9
and 0.93–0.94 on 25/9 on the original body. The altitude factor learnt
from it stands at 0.60–0.78 where about 0.96 belongs, and with it the
cap on the load (H23). **For the idle: not shown** — the plate stands at
1.7–2.6° there, under the model's first point. **16/12, the factor's
readers traced** (C46, *What the factor reaches*; *read in the code*):
**one path does reach the idle** — the idle air demand is scaled by 128
/ factor, so the governor's air works at 1.45 times its calibrated gain
with the factor at 0.70 or below, and the pre-control over-serves every
step by 1.29; **whether that gain is in the swings is not shown** (the
regulator holds through 3's swells; the slow swing does not follow the
factor). The model's load replaces the meter's only on the air mass
meter's own diagnosis (read again 28/12: `ecu/README.md`, *An upshift
at every moment*; to then "on a fault or at a wide throttle"), so S12's
older form (the hopping, closed 17/12 evening)
had no path from it at a light pedal; **the
torque slow to come back after a full-throttle reopening** (S32, closed
24/12, `refuted.md` D20) was that
model's, H23's (36 of 130 reopenings slow before its fit, 2 of 33
since, none on release 10), not this throttle body's: the plate is at its stop from the
first frame.

**Against, the swell** (15/11, S1, *8h's plain idle and its loads*): the
idle regulator (055 field 2) holds through 3's swells and falls on 18
warm stops, r 0.02 within a stop.

**For: S12's wandering speed** (that form closed 17/12 evening,
`refuted.md` D18; the
jerking at a light pedal, S12 again from 22/12 to 23/12, was **~** (*the
owner's decision*: the trigger this body's idle switch, the step of the
spark the ECU's own; D19): the closed throttle's flag chatters
on the old body too, 0.4–0.8 runs a minute of driving on `17`, `19`
and `24` for 0.7–3.3 on `30`–`66`, the old body's idle switch worn and
silent on the bench where the new one's clicks, *owner* — `refuted.md` D19), by its timing (*owner*, 26/10): hard to hold since the job of
1–2/10, which fitted this throttle.

**Against, the target** (10/11, 0x288 b5; S1, *The idle speed target*):
780 rpm at every warm idle, the engine 15–18 rpm above it; raising it to
830 left `IdleHealth` at 66.

**Against:** a dip is one firing that fails and recovers in a quarter of
a second (S1, *How many strokes make a dip*); the dips ride a 0.8 Hz
swing of the idle loop as the moment a marginal cylinder fails, not as a
hunting loop of its own; the plate angle steady in every VCDS log; no
dead spot on the potentiometer; the throttle **new since 2/10** (Pierburg
`7.03703.13.0`) and the idle fault outlived it; it acts on all four.

**The owner's hypothesis, 26/10: the idle regulation itself** — 055's
negative learnt value idles the engine on less air, a smaller charge
nearer the edge (*Load smooths it*; S1, *A second reading*). **For**:
26/10's display readings as it relearnt; the A/C stop of 27/10 (6k)
calmed at once with the learnt value set aside. **Against**: 014 counted
about as often at −1.0 as at −2.8; the A/C's sixth minute climbed back to
56–75; **the sum of 055's two fields does not move** (27/10, every log):
field 2 plus field 3 at **−0.9 to −1.35 g/s at every warm idle on
record**, the learnt value ending at about −1.1 to −1.3 after two to three
minutes of warm idle; the A/C the same (−1.07, −0.98, −1.10). So
**zeroing 055 does not give the warm idle more air** beyond its first
minutes (*measured*, 003 on 4/10), and 6k's calm is the A/C's load. The
one state that moved the sum: every load but the A/C, −0.69. The −1.1 is
what this engine needs at a warm idle (`refuted.md` C19).

**The regulator read whole** (24/12; `../../ecu/README.md`, *The idle's spark
stabiliser and its air regulator*, *The learnt idle air*; S1, *The jumps to 60
and 70*): **its part is the arrival's.** After a write the learnt air is at
nought, the engine hangs over the target and from 40 rpm over it the
proportional part rings: a tenth of the time at 60 and over. At a settled warm
idle it has next to nothing to do with the unrest: no proportional part within
30 rpm over and 20 under the target, the differential one switched off in the
data, the integral slow to take a surplus away (*read in the code*); beside it
the stops' scatter moves by a few per cent of its variance at the most
(*measured*). **The spark stabiliser, whose
work the settled idle is, is held back by the age of the speed it goes by, one
stroke, not by its gain** (`../../ecu/README.md`, *The last tooth — why*; in the car as
release 12 since 25/12, S1, *The last tooth read on the car*).

**Do 055 and 032 belong together?** (*the owner's question*, 26/10;
*reasoned*): **not through one cause** — unseen air pushes 055 negative
but 032 positive; extra fuel pushes 032 negative and leaves 055. Both are
answers, not causes. The exception was 26/10's −2.78, learnt wrong.

**Tests**: **6g, done 29/10** — 032's idle cell back at −8.6 with 055 at
−1.11: independent (H7, H16; H17 refuted, `refuted.md` C21). **5a, done
3/11** (`42`, `vcds-step5a-warm-014-055-003.csv`): the learnt value
walked from −0.28 to −1.24 only after throttle blips, the sum at −1.2 to
−1.4; `IdleHealth` fell as it walked (93 → 41–67), 014 zero — but
straight after the motorway (`tools/afterpull.py`), so time and value
cannot be told apart. Not a test any more. **12/11 evening, 003 at three
rows a second** (`50`; S1, *The queue drive, and what the ECU sees
through a swell*): the advance's scatter goes with engine speed's (r
+0.75), not with the common part (+0.08); nothing for the regulation
narrowing the margin.

**Its links and its places in the rankings, as they stood in `open.md`:**

- A3 — **H8** throttle and idle control — The air and the idle regulation act on all four alike, and S12's wandering speed (S20 until 25/11) dated from this throttle (*owner*; that form of S12 closed 17/12 evening, no longer felt since the throttle model's fit, D18; the hesitation after an upshift, S32, is H23's, not this throttle's). Against: 055's two fields sum to the same correction at every warm idle (27/10), so a reset or the A/C gives no more air; the advance's scatter does not go with the common part (003, 12/11); 014 does not follow 055's learnt value (`refuted.md` C19); the regulator holds through 3's swells on 18 stops (15/11) — no test left for the idle; S12's wandering speed keeps it

### C44. H20 — Coolant into cylinder 3 — a weep at the head gasket or the head — closed 27/12/2026, argued

**Moved here at the owner's word, 27/12/2026.** Very unlikely, not excluded: the level does not visibly fall, no emulsion, no
steam-cleaned crown, compression even, 3 level for 32 minutes at a stretch, and
with more fuel 3 is the calmest of the four. **The coolant was never tested for
combustion gas**, and fuel would answer a dilution by steam too. **What would revive
it**: the coolant falling, bubbles at the tank in the leak-down (`plan.md` Step 3),
or a CO₂ test (`../proposals.md`, A6) that changes colour.

**H20 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

**Standing: weak, kept.** 3 is the cylinder by every measure,
which this entry needs (12/11, S1, *Every stroke named*), and steam fits
the mixture not moving and every stroke weaker (S1, *The swell's shape*).
Against: the swells start minutes into a stop and end in a step (`40`,
`47`), nothing in a weep fills and empties by the minute, and `32` grew
three times over in one long idle; **10/12** (S1, *What the level states
tell apart*; *agreed with the owner*): **weaker still** — a weep under
steady warm pressure does not stop for 32 minutes (`58`) and start again
the next day.

*Added 4/11/2026 at the owner's request*, after `43` named cylinder 3.
**The claim** (*general*): a millilitre a day past the gasket or a
hairline next to 3 enters at idle vacuum and steams the charge — a
misfire at idle on that cylinder, eased by load, a plug kept clean.

| S1 | S1s | S2 | S3 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ~ | — | — | ~ | — | — | — | — |

- **For:** one cylinder at idle; load helps — 3's deficit −21 to −26 % of
  a stroke at idle, −1 to −3 % at full load (12/11 night, *Off idle*; H3
  and H18 the same); **plug 3 the cleanest** of the 10/10 set; S2's puffs
  could be steam.
- **Against:** **the level does not visibly fall** (*owner*, 4/11) — weak
  against a weep this small; **no emulsion** (1/10, `refuted.md` C13);
  compression even (A4); **no steam-cleaned crown** on 3 — the most
  deposit (*What the forums say*, 4/11); the warm-up to 99–100.5 °C
  holds; no white smoke; **the calm after revving**, when the coolant's
  pressure is highest (*reasoned*); with the fan cycle's warmer coolant 3
  is a little better (+0.18 % of a stroke per °C; 17/11, *reasoned*). One
  AQY forum lead, 3 missing under about 800 rpm after a stop-leak (none
  ever put in, *owner*, 17/11).
- **21/12, the front probe by cylinder** (S1, *The mixture by cylinder, from the front probe*): fits as before —
  steam dilutes and leaves the mixture's strength where the probe reads
  it, 3 level with 2; no more for it than for any dilution.
- **Test:** **a combustion-gas (CO₂, "block") test of the coolant**,
  warm (item 9) — a few hundred Kč; `refuted.md` C13 never had one; it can
  miss a small weep. A leak-down (H1's test) watched at the expansion tank
  for bubbles on 3 says the same.

**Its links and its places in the rankings, as they stood in `open.md`:**

- 4 — **H20** coolant into 3 — one cylinder, at idle — nothing in it answers fuel — as before
- B4 — **H20** coolant into 3 — Fits one cylinder at idle, where the cylinder's pressure is lowest, and the fading with load; plug 3 the cleanest of the 10/10 set (*the owner*, 4/11, weak); **10/12, the review: above H4** — steam is a diluent that leaves the mixture's mean where it is, as 3's deficit does. Against: the level holds (*owner*), no emulsion, no steam-cleaned crown in the photos; nothing in it comes and goes within a minute; 3 a little better with the warmer coolant of the fan's cycle (17/11, weak); **10/12 evening**: a weep under the coolant's steady warm pressure does not stop for 32 minutes (`58`) — the CO₂ test of the coolant (it can miss a small weep, 17/11); bubbles at the tank in the leak-down (*Kept for later*, 9); the system held at the cap's pressure and the borescope in 3 (a lead, 17/11)

### C45. H22 — The ECU sees a lower supply than the injectors get — their opening delay over-allowed, rich at idle (S19, S25) — closed 27/12/2026, argued

**Moved here at the owner's word, 27/12/2026.** Its symptoms, S19 (D24) and S25 (D16), are closed. **The gap itself was measured
and stands**: with every consumer on the ECU sees about half a volt less than the
battery. That it makes the idle rich is not borne out: two renewed earths moved
neither 004 nor 032's idle cell, the cell read least negative with the lights on,
and on the frames since 19/12 the warm idle wants 1.0 % more fuel, not less. Whether
this ECU corrects the injectors' delay from its supply pins stays *not known*.
**M3 of `lambda-adaptation.md` is this hypothesis and closes with it.** The two
cables the owner means to make some day (8af, below) stand on their own. **What
would revive it**: 032's idle cell moving with the electrical load.

**H22 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

*Added 27/11, agreed with the owner.* **The mechanism** (*general*; HP
Academy's dead-time course, SAE 2025-36-0174): an injector opens late by
a time that grows as its voltage falls, and an ECU adds that time from
the voltage on its own supply pins. **Here the two are fed apart**
(*reasoned*, the fuse card and VW's manual): the ECU from fuses 10 and 29
(VW's *Checking control unit voltage supply*, Golf Mk4 2.0: 004 field 2
at least 11.5 V; terminal 30 on the test box's sockets 2+3, terminal 15
on 1+2), the injectors from J17 through fuse 32. **If the ECU sees less
than the injectors get, it over-fuels**, most at idle's shortest pulses —
an additive error, what 032's idle cell learns (−6 to −9 %, S19); a load
widens the gap (*reasoned*).

| S1 | S1s | S2 | S3 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | ✔ | — | — |

- **For — the premise measured, 27/11 evening** (8ab's 2c, `idle-log.md`;
  S25): ignition on, no current, 004 0.09–0.11 V under fuses 10 and 29
  (004's own offset); **running with a seat heater only, about 0.1 V
  under fuse 32 once the offset is off; with every consumer on, 004 12.1
  against fuse 32's 12.7 — about 0.5 V**; fuses 10 and 29 0.3–0.4 V under
  fuse 32, the lights making most of it. **The premise holds and grows
  with the load** (*measured*); the loss is mostly ahead of fuses 10 and
  29, on a feed they share with the lights and fuse 32 does not. 032's
  idle cell is additive and negative, as the mechanism makes it.
- **Its size** (*reasoned*, *general* figures): roughly a tenth of a
  millisecond per volt (a Bosch injector quoted at about 0.12 ms/V, HP
  Academy forum), so a 0.5 V gap is **about 1–3 % of an idle pulse**,
  against an idle cell of −6 to −9 %. On 15/11's logs (27/11, an ad-hoc
  script; `vcds-step8h-loads1*-004-033-036.csv`): +0.4 to +0.7 % per
  volt, r 0.17–0.20, H22's sign but weak — the logs were not made for it
  (against 004's level, not the gap; each load changes the air too):
  **not shown either way** (*the owner's objection*, held).
- **Against:** it acts on all four alike, so **it does not pick 3** (S1,
  S3); whether M5.9.2 corrects the delay from its supply pins is *not
  known* — **searched 27/11**: the original image (SW 1037352075,
  *Beetle AQY ECU flashes*) scanned for a 6–16 V axis beside a falling
  table, as bytes and words, several scalings — **nothing found**; without
  a damos it cannot be named; the gap at the injectors themselves never
  measured; H7's pressure and H11's probes (`refuted.md` C32) explain S19
  as well.
- **5/12, after the earth point C** (renewed 4/12; "plan C",
  `idle-log.md`; `vcds-stepplanC-battery-004.csv`, *measured*):
  **every consumer on but the A/C: the battery 12.9 V, 004 12.2–12.5 V —
  about 0.5 V under; one seat heater: 13.95 V against 13.71–13.75 —
  0.2–0.25 V** — **unchanged**: the prediction (004 nearer the battery,
  `plan.md` Part 2) not met. **The gap is not this earth's**; H22's
  premise stands. Good to about 0.1 V. **7/12, at the garage**: 004 12.18
  V beside the MFD's 12.5 with every load on, 13.65 beside 13.9 with
  everything off (S25); 032 over the three drives after −3.1, −2.3,
  **−4.7**: back in its band (`lambda-adaptation.md` M3).
- **10/12, Step 2's captured drive** (`66`; the earth point by the ECU
  renewed, its drop not measured; *measured*): **004 at the warm idle
  13.3–13.7 V** (the battery not read), **at the pulls 13.37–13.86 V
  against 13.79 at part load** — supply and earth hold at a pull's
  current, alike in the meter's two states (median 13.72 V); **032 from
  zero to −3.1 / +7.0 %**, so **`a032_idle_after+` not shown**, `grade=`
  met (`changecheck.py check 66`); **the drives after, −6.3 and −5.5,
  back in the band** — the renewed earth did not move the idle cell
  (`refuted.md` C27; `lambda-adaptation.md` M3).
- **Water in the ECU's bay** (9–10/12 night, *owner*, album 10/12 00:30;
  `idle-log.md`): standing water round the ECU, looms wet; **the ECU's two
  connectors clean and dry inside** (*owner*, 10/12) — the water reached
  the earth point, a cause for its verdigris of 16/11 (*reasoned*). **Not
  a symptom** (*the owner's decision*, 10/12). **The loom by the ECU has
  stood in water for a long time** (*owner*, 10/12: the small connector's
  earth wire black, a dried tide mark) — for the meter's wires, C46, *A
  wet loom*. A damp contact on the ECU's supply or earth is H22's kind of
  loss, coming and going with the weather (*reasoned*).
- **The bus cannot show it** (9/12, *measured*, `19`–`65`): the fuel
  counter (0x480) follows the injection time (0x288 b6) in proportion, no
  dead-time offset (intercept 0 to −0.6 ms) — H22 is read on 004 and the
  voltages alone.
- **The common part** (27/11, *the owner's question*): a flicker faster
  than a multimeter or VCDS shows would vary every pulse on all four (not
  excluded). **Against** (*reasoned*): **the idle is calmest with the
  loads on** (S1, *Load smooths it*), where the gap is largest, and the volts as
  such do nothing (24/12: 0.15 V of slow drift is worth a third of what the
  fan's 0.15 V is, S1, *The electrical load*); an ECU
  usually filters its supply reading; the injectors' own feed (fuse 32)
  read steady. Measurable only with the analyser across the drop (8-bit,
  about 0.08 V a step).
- **More fuel, a calmer idle?** (30/11, *the owner's question*):
  **against** (*reasoned*): (1) **the loop takes it back** within seconds
  and 032 learns it within a minute or two (`lambda-adaptation.md`); (2)
  **what calms is a load, not the fuel it brings** (S1, *The electrical load*;
  *this said the charge a stroke*): the fan's 3 % of charge comes with 13.7
  points, the charge alone with nothing; the A/C
  alone calmed it more than every other load on 27/10 (35–50 against
  about 57), and off idle 3's step lies at the same b7 loop closed and
  open (S1, *Off idle*, F); (3) **the provider's gas calmed it most**
  (14–29, 9/11) with no fuel added. Not a new hypothesis (*not added*;
  the owner decides).
- **Tests:** another day, *Kept for later*, 8af — the branch the ECU's
  fuses share with the lights found, and 2c's readings again after the
  fuse holder and the cables are renewed (the owner's intention) or the
  branch mended.

**Its links and its places in the rankings, as they stood in `open.md`:**

- A7 — **H22** the ECU's supply below the injectors' — **Measured 27/11**: 004 about 0.5 V under fuse 32 with every consumer on, 0.1 V with a seat heater only; **5/12, after the earth point C and the battery's clamps: the same, about 0.5 V under the battery** — not that earth's, and 032 back at −4.7 on its third drive (7/12); 004 0.4–0.5 V under the battery with no load, 0.54–0.63 V more with main beam. Not the common part: S19's idle cell and S25 — a fixed over-allowed opening delay where the ECU sees less voltage than the injectors get (*reasoned*; HP Academy, SAE 2025-36-0174), about 1–3 % of an idle pulse. Against: all four alike, not 3; whether M5.9.2 corrects from its supply pins not known; the idle calmest with the loads on; **Step 2's earth by the ECU (10/12): 004 holds at the pulls, 032 −3.1 from zero on the first drive** (as after 4/12's reset). Added last, *agreed with the owner*, 27/11 — 032's idle cell over the three drives after Step 2 (`plan.md`); the shared branch found and mended (*Kept for later*, 8af) another day

**The test kept for later, as it stood:**

- **8af, the ECU's supply branch** (S25, H22; *the owner*, 27/11): every
  consumer on, the black lead on the battery's plus, fuses 12, 9, 25,
  26, 20, 21, 28, 10, 29 and 32 mapped; on the minus, bare metal on the
  body and the block; the flicker fuse against fuse with the LHT00SU1
  (GND on 32's pad, 1ACH on 10's then 29's, 10 kΩ in each lead, nothing
  else joining the laptop to the car). Why: 2c (27/11) put 10 and 29
  0.3–0.4 V under 32, the fuse holder at 20–40 mV, so the loss lies in a
  feed the ECU's fuses share with the lights (S25). **The owner's
  intention**, no date, **narrowed 8/12 evening**: perhaps only **two
  cables made by himself — alternator to battery, and battery to the
  cabin's fuse box**, 25 mm² copper, crimped rings, the existing fuse
  holder (`1C0 937 549 A`) kept (any loss lies after it); read before
  and after with every consumer on, main beam included: alternator B+
  to battery plus, battery plus to the cabin box's feed and to fuses 10
  and 29; then 2c again and a captured drive; its prediction, written
  27/11: `--expect a032_idle_after+@H22 grade=@H22 b7=@H22`.

### C46. H23 — The ECU's throttle model against the throttle body fitted 2/10 — its altitude factor learnt low: through the cap to the load at a wide throttle, through the idle air's density term to the governor (S19) — closed 27/12/2026, found and put right

**Moved here at the owner's word, 27/12/2026.** **Not refuted: it was so, and it is mended.** The ECU's throttle model did not fit
the throttle body of 2/10; the model was fitted to it and is in every image since
17/12. The altitude factor, 0.60–0.78 before, stands at 0.98–0.99 (D21), the low
pulls and the hesitation after an upshift went with it (C38, D20). **That it ever
made the idle rough was not shown.** **What would revive it**: the factor learnt
low again (`tools/altfactor.py`), or another throttle body fitted.

**H23 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

*Reworded 16/12/2026 at the owner's decision.* Until then: "A poor
connector at the air mass meter, or its signal otherwise off — through
the fuel to 032, through the governor's model to the idle". The
signal's forms are settled against (`refuted.md` C35, C36, C38), the
renewed plug neither made nor cured the two states (8ae), and the
states are the ECU's cap on the load (*The low state is the load's
cap*, below). **What it is now** (*read in the code*, *measured* on
the logs): since the body of 2/10 the engine takes 0.6–0.7 of the air
the ECU's throttle model expects at 20–35° of throttle; the altitude
factor is learnt from that ratio and stood at 0.60–0.78 where about
0.96 belongs; it reaches the load at a wide throttle through the cap,
the idle through the idle air's density term, the start and four
diagnoses (*What the factor reaches*). **That the body and not the
meter causes the ratio is reasoned, not measured**: two logs before
the body — 24/9's through the old meter, 25/9's on the new one with 53
samples at 20–35° — and the meter reading the model's air within 3 %
at full throttle whenever the cap is clear (4/10, 9/10). **The model
was fitted to the body 16/12 night and is in the ECU since 17/12**
(`image`, `gate`; *The model fitted*). What below dates from before 16/12
is the record as written under the old name.

*Added 28/11 at the owner's request*, general on purpose: whatever is
wrong between the meter's film and the ECU's reading — a contact, a
crimp in the old plug, the meter's earth (contact 3, which carries its
heater current and its signal's reference), the broken lock of the
car's half (`refuted.md` C27) — not a flicker or a drift, which the
data do not show. **Why it is here: the idle calmed when the meter was
renewed (24/9)**, more than a meter's corrected error explains. (S27
for a few hours of 28/11, removed at the owner's decision.)

**What was seen at 24/9** (*measured*; S1, *Before and after each
repair*; `refuted.md` C2): the old meter in the morning (`19`, `20`),
the new one the same afternoon (`24`), both on fresh adaptations —
**`IdleHealth` 113 → 91, the dips a minute 26 → 12, cylinder 4 −9 →
−4 % and the other cylinders' weak strokes halved, while 3 did not
move (25 → 30 weak per 1000) nor the common part (3.3 → 3.2 rpm
rms)**. A meter's error is corrected by the lambda loop and learnt
into 032 (−16.4 / −13.3 % on the old meter), so the idle should not
have moved with it. **Not the rough start after high revs** (S1s): no
stretch above 4,000 rpm before any of `19`'s or `20`'s idles
(`afterpull.py --all`, 28/11).

**Read again 28/11** (*measured*; every warm standing idle, oil 93 °C
or more, A/C off, pedal at rest, minute windows; 0x280 and 0x288 of
`19`, `20`, `24`, `26`, `28`–`32`, `40`, `44`, `47`, `49`, `53`–`55`;
an ad-hoc script, not kept):

| | the old meter (`19`, `20`) | every capture since (14) |
|---|---|---|
| b7 at a warm idle | **41–49** (29 at `19`'s first, cooler idle) | **19–27** |
| engine speed's slow swing, 0.5–1.2 Hz, rms | **5.7–6.4 rpm** | **3.3–4.2 rpm** |
| engine speed, 1.2–4 Hz, rms | 4.9–5.2 rpm | 4.0–6.0 rpm |
| injection time (b6) | 52–57 | 33–41 |
| b6's slow swing, 0.5–1.2 Hz, of its value | 1.0–1.2 % | 0.7–1.5 % |

**The old meter's idle swung about 60 % more at the idle loop's own
frequency** (about 0.8 Hz, the swing the dips ride, S1, *What comes
before a dip*) and nowhere else, **with the commanded fuel's relative
swing the same**: not the lambda loop's swing, not a flicker (C2,
28/11). **The torque byte at idle stood about twice as high** with the
same plate and fuel a stroke (C2): the ECU believed in a load it did
not have.

**The claim** (*reasoned*): **the meter's reading goes into the ECU's
load and torque model, not only into the fuel**. The idle governor
works through that model, so a model wrong by a third of the air
changes the governor's loop gain, and a loop with the wrong gain hunts
at its own frequency. The lambda loop and 032 correct the fuel;
**nothing corrects the governor's model** (055 learns air, not gain).
The dips ride that hunt, so they halved with it, most on the weaker
cylinders, with 3's own deficit and the common part untouched. **So
the engine is sensitive to the meter at idle through the governor, not
the mixture**, and a few per cent now would reach 032 (S19;
`lambda-adaptation.md` M2) and, in its measure, the hunt.

| S1 | S1s | S2 | S3 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|
| ~ | — | — | — | — | — | — | — | ✔ | — | — |

- **For:** 24/9's calmer idle and its reading above; the meter's
  reading **4–6 % lower on all three logs since 8y** cleaned the plug
  and the ECU's earth (`lambda-adaptation.md` O9); the plug's lock
  broken (C27); **the old plug taken apart at 8ae** (2/12, *the
  owner*): housing brittle, lock in pieces, **terminals loose in the
  housing**, not corroded, wires undamaged (felt, not measured); the
  swap of 24/9 renewed the meter's half of every contact too
  (*reasoned*).
- **Against:** **no flicker and no drift** on the bus (C2, 28/11);
  injection the same for every cylinder to 0.2 % (C2); **since 8y
  nothing in b7 (21–25) or the slow swing** (3.4–4.2 rpm before,
  `44`–`53`; 3.3–3.6 after, `54`, `55`); 032 back at −5.5 one drive
  after 8y (C27). The common part and 3 did not move at 24/9, so S1 at
  most through the dips' rate. **Caveats**: one morning on the old
  meter, seven windows; fresh adaptations on both sides; the intake
  hose off and on with the swap; b7's meaning at idle is the dbc's
  (*Fahrerwunschmoment*), not read for this ECU.
**8ah, the meter unplugged, 1/12** (*measured*; `56`, the end of 8e's
27-minute warm stop, oil 98 °C, the everyday state; VCDS 003 alone,
set by the stall at the pull, +3,463.3 s). The plug off at 3,480.7 s
(01:41:10 on VCDS's clock), back at 3,620.9 s — **140 s**; the engine
fell to 571 rpm half a second after the pull (the owner's "nearly
stalled") and caught within a second:

| | the meter in, 2 min before | **the meter off** (from 4 s after) | in again, before the restart | 2–4 min after the restart |
|---|---|---|---|---|
| `IdleHealth` | 42 | **199** | 57 | 45 |
| speed's slow swing, 0.5–1.2 Hz, rms | 3.4 rpm | **6.5** | 4.5 | 3.5 |
| speed, 1.2–4 Hz, rms | 4.3 rpm | **11.1** | 4.8 | 4.4 |
| 3, 1, 4, 2 against the four's mean | −10, +7, +3, 0 % | **−30**, +11, +10, +10 % | −13, +5, +1, +8 % | −8, +5, +1, +3 % |
| weak strokes per 1000: 1 / 3 / 4 / 2 | 0 / 9 / 3 / 0 | **52 / 134 / 65 / 34** | 0 / 12 / 3 / 0 | 6 / 4 / 0 / 1 |
| b7 | 22.0 | **17.1** | 24.8 | 22.7 |
| injection, 0x288 b6 | 36.1 | **31.3** (−13 %) | 38.8 | 36.7 |
| the ECU's fuel counter, 0x480, a second | 309 | **334** (+8 %) | 319 | 302 |
| 003: air, g/s | 3.05 | **2.74–2.80** (its substitute) | 3.75–3.89 at once, 3.06 after 90 s | 3.27–3.40 |
| 003: throttle plate | 2.6° | **4.3–4.8°** | 3.5–3.9°, 2.6° after 80 s | 3.0° |
| 003: advance, mean | 1.7° | 2.5° | 2.2° | 2.4° |

- **The ECU's substitute under-reads the air by about a third**: the
  plate opened 2.6° → 4.3° and held; with the plug back the meter read
  **3.75–3.89 g/s** at 3.5–3.9°, so the engine took **about 3.8 g/s or
  more** without it while the ECU reckoned 2.77 (*reasoned* for 4.3°).
- **b6 is the meter's own child; the fuel counter is not**: b6 fell 35
  → 23 within 0.1 s of the pull and rose 33 → 53 in one 10-ms frame at
  the plug's return, b6 ÷ g/s 11.8, 11.3, 11.6 — **fuel reckoned from
  the air figure before anything slow acts on it** (*measured*). The
  counter rose 8 % while b6 fell 13 %: something on top added about a
  fifth, the lambda loop most likely (*reasoned*; 033 not logged).
- **Why the lambda loop did not mend it** (*the owner's question*,
  1/12; 2–10 s windows): the fuel on top of b6 rose **×1.00 → about
  ×1.20 within 5–10 s and stayed flat for two minutes**, the grade
  171–212 throughout — **either the controller at its limit, or the
  substitute run open-loop with a fixed enrichment**; which, not known
  (*general*: Bosch limits the controller's reach, this ECU's not
  read). **The governor could not help**: its air (2.6° → 4.3°) brought
  no fuel, the substitute hardly moving with the plate. **The plug back
  joined the paths at once**: b6 up in one frame, the extra correction
  gone within 5 s, the plate closed over about 50 s.
- **So the idle ran lean** (*reasoned*): about 8 % more fuel for a
  quarter or more more air, λ roughly 1.15–1.2; at the plug's return
  the fuel rose and **the engine ran up to 890 rpm on the same plate**,
  which only a lean mixture does.
- **Every cylinder misfired, 3 first and most** (to 134 per 1000, its
  deficit −30 %); roughness grew most stroke to stroke (×2.6) and less
  at the governor's frequency (×1.9). **A lean misfire, not a
  governor's hunt: 8ah reads H23's governor form neither way.** It
  does show **b7 follows the meter** (22 → 17; to 30 at the return):
  the torque figure is built on the meter.
- **On the bus**: 0x280 b0 bit 7 set for exactly the 138 s without the
  meter (never otherwise); **the ASR lamp** (0x1A0 b1 bit 1) lit 2.4 s
  after the pull **until the restart** (the owner's photo, 01:42:34);
  **no engine lamp**. Fault memory: **P0102 (G70) and P0112 (G42),
  "too low", sporadic** — **G42 is in the meter and on its plug**, and
  contact 1's 4.6 V with the plug off (15/11, C2) most likely G42's
  line held up by the ECU (*reasoned*).
- **After the restart** 3 −20 % for two minutes, −8 % after; b7 25 and
  003 3.3–3.4 g/s at 3.0° for the first minutes.

**What it means for 8ae** (*reasoned*): **little margin to lean at
idle, 3 the least** — fits every form in list B, tells none apart. A
contact's error is a few per cent (8y's 4–6 %), not a third, and **at
a steady idle the lambda loop and 032 take it out** — today's is 032's
idle cell (−4.7 %). **A poor earth (contact 3) lifts the signal**: the
ECU fuels richer and the loop removes it — the negative idle cell. So
8ae was predicted to move 032's idle cell and 003's air, not the
roughness (`plan.md`, *After a change*). **b6 at 10 ms shows the
signal unfiltered** (C2: no flicker on 20 captures) and **a terminal
not home shows at once** (near-stall, ASR lamp, P0102/P0112).

- **Tests:** **`alt1` done** (16/12; *`alt1` read*): 006.4 read through
  a drive, the code's reading held. **`alt2` and `alt3` done** (16/12
  night; *`alt2` and `alt3` read*): both fit the recipe's curve, held
  out. **Step 4**, the plug measured from behind with the engine
  running (*the owner*, 3/12), **dropped 16/12** (*the owner*): the two
  states are the cap (`refuted.md` C38). **The throttle model fitted
  to the body of 2/10** (*the owner*, 16/12: the new body stays — it
  works well, its stop is better, its idle switch can be heard):
  **built 16/12 night** (*The model fitted*; `plan.md` Part 2 at 27bb6c3, *The
  throttle model's fit*), **written and driven 17/12** (*`image`
  read*, *`gate` read*); what it leaves open is whether the factor
  stands still through a drive and whether the idle's air at its
  calibrated gain moves anything.
  **The model fitted** (16/12 night, *measured*; `altfactor.py --fit`,
  92 logs with 003 and a load field since 3/10, 103,016 steady samples
  off the cap): by the map's cells the air over the model reads
  0.98–1.00 at 10°, 0.82–0.96 at 15°, 0.69–0.81 at 20°, 0.56–0.76 at
  30°, 0.73–0.84 at 35°, 0.94–1.01 at 40°, deeper the higher the speed
  — **and along each speed's row it is one angle everywhere: 15.2°
  reads as 14.3°, 20.0° as 16.9°, 29.9° as 20.8°, 35.2° as 27.3°,
  39.9° as 38.2°**. Those five columns read at the body's angles put
  every covered cell from 1,840 to 4,000 rpm at 10–45° at 0.93–1.06
  (all but two 0.97–1.04), two drives held out at 0.95–1.05, and the
  factor the adaptation would settle at 0.95–1.02 where the original
  model gives 0.60–0.80. *Reasoned*: **the body of 2/10 opens, or
  reads, differently through the middle of its travel** — up to 9° at
  30° — the whole of "the factor is low": no pressure, no leak, no
  meter; potentiometer or bore, the logs cannot say. **The transient
  fuel follows the same map** (`plan.md` at 27bb6c3, *The transient fuel, before
  and after*): on the original model a tip-in to 30° is dosed for 83
  counts of load where the air rises by 52, 30° to 40° for 8 where it
  rises by 38. The two bodies on the bench and the original refitted for one captured
  drive were **closed by *the owner*, 22/12** (`../proposals.md`, was C5
  and C6).
  **8ae** — **the plug renewed the night of 1–2/12** (*the owner*; the
  test start without a fault; the new terminals closed tubes, not
  gold-plated, gripping tighter than the old split springs); **its
  captured drive 2/12** (`60`, *8ae read*). **8ah done 1/12**. **The
  2018 meter cannot be refitted** (C2's test): thrown away (*owner*,
  28/11).
**8ae read** (2/12, `60`; *measured*; `changecheck.py check 60
--record 8ae`): **as predicted on the grade (66), 3's floor (−6.5 %)
and the common part (2.70 rpm rms)**; **the idle air and 032's idle
cell not shown** — 003 at the warm stop 3.07 g/s, as on `54` and `55`,
032 −6.3 cold, −4.7 at the end, as on `56`–`58`. Fault memory empty,
no near-stall, no lamp: every terminal home. **Not predicted — 003 at
full throttle 15–25 % lower than to 17/11 at every speed** (388–432 mg
a stroke against 460–535), the fuel and
the acceleration not weaker; `61` back at 508–525 mg. **Not the
cold**: `58`'s night at −3 °C had the highest b7 and fuel at full
throttle of all.

**The low state is the load's cap — read 16/12** (*the owner's
session on the altitude factor*; *measured* with `tools/altfactor.py`
on every VCDS log with a load field and 003, the code *read* in
`ecu/README.md`, *The altitude factor, the throttle model and the cap*).
- **The code**: the meter's load is filtered and **cut off at `CA92`**
  — a map on engine speed and throttle (`0x8D26`) × the altitude
  factor × the intake air's factor — before it becomes `A6`, the load
  every map reads; VCDS's load field is 256 × `A6` over that cap, so
  **a field at its top, 99.5 %, is the load on the cap**. The factor
  `C00C` is learnt inside a throttle window (25° to 50–80° at about
  1,900–4,500 rpm; full throttle outside it) by the meter's load less a
  throttle model's (`0x8E08` × the same two factors), so it settles at
  **the measured air over the model's in that window**. Reset value
  0.898; the cap's map about 1.3 × the model's at full throttle.
- **The load field at full throttle** (2,500–5,300 rpm, 80° or more):
  on the cap in **142 of 145** samples on `60`, **48 of 48** on `65`,
  **52 of 56** on `66`, **129 of 129** on `81` — the low drives,
  415–442 mg a stroke — and in **none of 207** on 24/9 (75.7–87.0 %,
  517 mg; `19`, the old meter's morning, A008.4); `61`, high, 7 of 20
  at 520 mg, the cap just above the air. The low state's marks all
  follow (*reasoned*): only with the throttle open (the cap's map
  starts at 40°), the same shape over speed, **three times the
  smoother** (a product of two tables, not a flow), the lambda loop
  closed adding 6–22 % (fuel reckoned on the cut load), more advance,
  the car pulling the same.
- **The factor rebuilt, minute by minute** (load field, 003's air and
  the cap's map give the factor × the air's factor): **0.99 on 24/9**;
  **0.85–0.90 at the start of every drive after a reset** (`66` 0.897,
  `81` 0.868, `63` 0.852); falling to **0.60–0.65 within 6–12
  minutes** once the drive reaches the window (`66` 0.88 → 0.595 over
  minutes 3–12, 385 of 435 window samples under the model), its pulls
  then on the cap; **rising when the throttle is held wide inside the
  window** (`66` 0.60 → 0.73 over minutes 21–27, the pulls turning
  high; `81` 0.65 → 0.77). `loop1`'s 006.4, 0.648, is the same figure
  read directly. The cap clears the engine's air at about 0.75 and cuts
  it below.
- **`alt1` read** (`82`, 16/12; **006.4 logged beside 003 and 014
  through a whole drive**):
  - **−34.4 % before the start with 032 at 0.0 / 0.0** after the
    owner's fault clear, −23.4 % after his clear at the end (−22.7
    before it): **a fault-memory clear does not reset the factor** —
    the kept memory's whole clearing does (an ECU write, a battery
    disconnection; `ecu/README.md`).
  - **It moves as the code reads**: 45 steps, 30 up and 15 down —
    **14 of the 15 down at 20–35°** (the other at 18°), **22 of the 30
    up at 35° and wider** (the rest at the rows beside a wide throttle,
    or the second writer's one count on a 338 s overrun); **not a count
    in 57 minutes of standing idle** (−24.2 %). −34.4 → −35.2 at 30°,
    to −28 % by minute 15, −22 to −26 % through the pulls of minutes
    29–45, down 1.5–3 points in each stretch at 25–32°.
  - **The pulls stood at the cap's edge**: 006.4 −21.9 to −27.3 %, the
    field at its top code in 22 of 27 full-throttle samples, 477 mg, b7
    182 — **high by the bus (`HH`), cut by about 3 %** (`79`, `80`
    clear: 495–514 mg, b7 188–190). The plan's "under 99.5 % through a
    pull begun above about −28 %" **missed**: the intake air's term
    left out — the product 0.716, under the 0.75 at which the cap
    clears. **Not against the code's reading** (its mark: a pull on the
    cap with 006.4 above −20 %; none); the owner's "2,000 rpm in fifth,
    foot to the floor, 99.5 % at once" is the same edge at −25.8 %.
  - **The rebuild holds** (`altfactor.py --direct`, tolerance set
    before, A008.5): **all 100 stable minutes within 0.02** (medians
    −0.019 to +0.020); of 6,879 single samples off the cap 2,790
    outside it, median +0.002. A drive without 006 reads **the factor
    times the intake air's term** to 0.02 — **not the factor alone**
    (A009.3: the factor by itself misses in 59 minutes, up to −0.057).
  - **The idle beside it**: −24.2 % through the stop (`loop1` −35.2 %;
    the product at idle 0.72, `81` 0.76, `79` 0.79), and 2, not 3, the
    weak one (S1) — again the idle's picture and the factor apart.
- **`alt2` and `alt3` read** (`83`, `84`, 16/12 night; 006 before and
  after each, 014 033 003 between): **006.4 −23.4 → −26.6 % through
  `alt2`, −26.6 → −18.8 % through `alt3`** — kept across the 1½ hours
  between, as the code reads; the pulls high in both (b7 186, `HHHHH`
  and `bHHHH`), torque over b7 1.09 and 0.98 — **and the load field at
  its top code in all fourteen** (A010.1, 17/12: 11 of 12 and 15 of 16
  paired samples; 68 and 59 of 014's own samples at 99.5 %; the
  auditor's 31 of 32 and 42 of 45): **high b7 and the top code
  together — the cap's edge, as `alt1`**. **Held out of the fit and
  read against the recipe's curve before the write** (`altfactor.py
  --check`; reproduced in the cloud to the digit): **`alt2` fits** — 10
  cells 0.96–1.02 at 2,000–3,040 rpm, 10–35°, the window 0.966 (93
  samples); **`alt3` fits** — 11 cells 1.00–1.05, the window 0.987
  (56); **the 40° column covered by neither**: at 40° and wider the
  curve rests on the fit's own logs.
- **`image` read** (`85`, 17/12; the fitted model's first drive,
  `fuel134-adv8-swing6-throttle.bin`; 032 055 006 before and at the
  stop's end, 014 033 003 between). **006.4 −10.2 % before the start**
  (the reset's value, as predicted) **→ −1.6 % at the end of the warm
  stop** (predicted −6 to +3; the gauge's −10 to +5 met). **Rebuilt**
  (`altfactor.py --image`): the load over the model inside the window
  **0.94** (0.65 against the original model), 0.92–0.98 by band, 1.04
  at 80–95°; the factor × the air's term at idle 0.971–0.975. **Every
  pull high** (24; b7 192, 525 mg, the highest of 38 drives), the field
  79–84 %; **six full-throttle samples at 99.5 %**, each the first after
  the throttle reopened on an upshift — the load passing the model for
  a sample as the manifold fills, not the cap holding a pull. **The
  factor standing still** — the gauge needing 006.4 through a drive —
  has no drive of its own (dropped 17/12 evening for the next image);
  006 at the start and end of later sessions reads it. 055 −1.14 g/s at
  the stop's end (predicted up 0.5–0.9 from `alt3`'s −1.49: up 0.35),
  −0.88 at the end. The idle's field 20.3 % where it read about 30: the
  scale (D follows the factor), not the charge — 2.90 g/s as `81`'s.
- **`gate` read** (`86`, 17/12; the fitted model's second image, its
  write resetting the factor; 032 055 204 before, 032 055 006 at the
  end, idling): **006.4 −1.6 % at the end**, as on `85` — the fit's
  gauge (1) met on a second write; gauge (2), the factor between a
  session's start and end, has no 006 at this start and is read at the
  next. **Every pull high** (b7 191–194, sixteen), 515 mg at
  3,000–4,500 rpm. 055 −0.02 / −1.31 g/s at the end; intake 54 °C.
- **The pulls after the fit** (17/12, *the owner's* report that `85`'s
  pulls felt less willing above about 5,000 rpm, and whether the fit
  took fuel; `60`, `65`, `66`, `79`–`85`; `ecu/README.md`, *Full
  throttle on the fitted model*). **Not less fuel: the most of any
  drive** (54.0 µl a stroke at 4,500–5,000 rpm in 3rd; `81`, on the
  cap, 49.6; injection byte 195–201 against 161–162), the richest front
  probe (0.865 V; `81` 0.68–0.74, loop closed). **The spark differs:
  21.8 / 22.5 / 24.4° at 4,500 / 5,000 / 5,500 rpm against `81`'s 24.0
  / 25.9 / 29.6°** — the map read at the real load, 3.5–5° later;
  `alt2` and `alt3` (cap's edge, old model; A010.1) read as `85`.
  **The torque the acceleration needs** puts `85` with `alt2`, `alt3`
  and the middle of the original's drives, 0–5 % under `81` above
  5,000 rpm — within the method's resolution (36 l more fuel aboard).
  So the low state's pulls ran on about 4° more advance than
  calibrated, near λ 1, at most a few per cent stronger at the top;
  whether knock control allowed it was not known then (020 never
  logged) — **read from the bus 18/12: it did not** (a retard in 14 of
  `81`'s 16 pulls, 40 knocks in 211 s; on `67`–`84` 28 of 33 pulls on
  the cap against 6 of 40 at the true load; `refuted.md` D21, *The pulls 020 never
  rode*).
  *Reasoned*: the fit took nothing away. **17/12 evening** (*the
  owner*): **S8 reopened**; the spark there goes back 2.2–3° in the
  next image (the corner moved onto the pulls' load, 17/12 night),
  read on 020 (`plan.md` Part 2 at 27bb6c3, *The spark at the top*) — **done on
  `gate` and read** (`refuted.md` D21, *By events*; S8: it pulls to the top again,
  *the owner*). **Where the pulls stand on the map** (17/12 night,
  A011.2): `A6` 140 / 137 / 132 / 121 at 4,500 / 5,000 / 5,500 /
  6,000 rpm and over, by 003's air and by 014.2 × the cap × the factor
  alike; 003.4 there is the main spark map less 22.0°, to 0.63° rms
  over 362 samples — the second map carries no weight at full throttle.
- **Read off the frames** (20/12, *measured*; `altfactor.py` and
  `loadaxis.py` on `94` and `97`, the ECU's own `A6`, `CA92`, `C00D`
  and `9A`, 8 samples a second; `plan.md`, *The tools off VCDS's
  logs*). **D is the code's**: rebuilt from `C00D` and `9A` it equals
  `CA92` / 100 in 13,510 of 13,537 samples at the corner on `94` and
  16,181 of 16,234 on `97`. **The rebuild holds** (`--direct`): every
  stable minute within 0.02 (52 and 55, medians −0.005 to +0.013),
  where `A6` from 003's air reads every minute about 0.025 low — the
  log's line for `A6` (0.2707 × mg + 0.24) under the ECU's own by
  about 3 %. The factor × the air's term at idle 0.958 and 0.948; the
  load over the original model inside the window 0.61 and 0.69.
  **Against the recipe's curve** (`--check`): `97` **fits** (the window
  0.938 and 0.980); `94` **does not fit** — every cell at 1,840–2,640
  rpm 0.96–1.03, the misses at 3,040–4,000 rpm and 10–15° alone (0.73
  to 0.90, 9 to 49 samples) — *reasoned*: the plate closing on a lift,
  which the frames catch at 8 a second where VCDS's 003 came once; not
  weighed against the fit until a second drive shows it.
- **Why the factor is low: the air against the plate's angle** (steady
  samples, 1,800–4,500 rpm, `A6` from 003's air over the model at 003's
  angle): **24/9 1.02 at 12–20°, 0.99 at 20–25°, 0.97 at 25–35°, 1.01
  at full throttle** (273, 128, 103, 164 samples); **every log since
  3/10 0.82–0.88, 0.67–0.72 and 0.56–0.67** (0.73 once), 0.79–0.94 at
  35–50°, 0.97 at full throttle with the cap clear (4/10, 9/10). **24/9
  is `19`, still the old meter** (it over-read, `refuted.md` C2; A008.4
  accepted), so not a clean reference. **The one log on the new meter
  and the original body is 25/9's** (`vcds-knock-020-026-003.csv`, no
  load field, no capture): **0.90 at 12–20° (59 samples), 0.94 at
  20–25° (36), 0.93 at 25–35° (17, all in the window), 0.99 at full
  throttle (11)**; quartiles at 20–35° 0.92–0.94; too few steady
  samples to stand alone (4–9); the cap there not known; without the
  air's term. **So the step stands between 25/9 and 3/10 — 0.93–0.94
  to 0.70–0.72 at 20–35° — on one thin log before it**; 24/9 about 4
  points above 25/9, the old meter or the day. **Between them the body
  was renewed** (2/10, Pierburg `7.03703.13.0` for the VDO original,
  kept; `vehicle-history.md`), with the valve cover, breather and
  plenum gasket, none of which sets air against angle (*reasoned*).
  **Not a leak and not the meter**: either would put a third into 032's
  part-load cell, which reads +2 to +9.4 %. *Not known*: bore or
  potentiometer; both ends agree after 098, only the middle does not.
  The body is the only part of the October work that sets air against
  angle — not isolated by a measurement.
- **003's air is the load after the cap** (*read in the code*, A008.4,
  16/12 evening): 003.2 is reckoned from `CA90`, the load already cut
  at the cap, times engine speed. **On the cap 003 shows the cap's air,
  not the engine's** — the low drives' 415–442 mg is the cap, the real
  air at those pulls in no log (b7 follows the cut load too); `A6`
  "from 003's air" is the ECU's own load, not a second measurement. For
  the fit: no sample at or near the top code is a target (`plan.md`
  Part 2, *What is fitted*).
- **The idle against the factor** (`captures.csv`: the factor from each
  stop's `air`, `rpm` and `load014`, 0.60–0.86 on 38 captures;
  Spearman, 17–20 captures from 12/10 to `66`): grade +0.04 to +0.22,
  time in swells −0.27 to +0.04, 3's deficit and weak strokes within
  ±0.21, 014's rate −0.20 to +0.06 — **nothing shown**; 032's idle cell
  −0.39 to −0.42 (n 16–17, under what counts). The low drives' 4.5
  misfires a minute against 1.4 (S3) does not hold on the factor.
- **What measures the factor — nothing does** (*the owner's question*,
  16/12; *read in the code*, `ecu/README.md`, *The adaptation*): a
  pressure sensor's path (`C010` into `C00C`) sits behind a switch
  (`0x6D80`) left at 0 — **no barometric sensor; the factor is
  reckoned**: the meter's load against the throttle model (engine speed
  and **the angle from the body's potentiometer**) × the intake air's
  term. **The meter** (G70): a third low at 20–35° would stand in 032's
  part-load cell (+2 to +9.4 %), and it reads the model's air to 3 % at
  full throttle. **G42**: reads the outside air (C35), its term 0.95–1.08.
  **The potentiometer — new with the body of 2/10**: an angle read 3–5°
  larger than the plate's mid-travel would give the 0.6–0.7 (*reasoned*,
  a plain plate's open area); so would a bore or plate of another shape;
  either is the body (`../proposals.md`, C5, tells them apart). As a
  pressure, 0.60–0.65 would be about 3,500–4,200 m (*general*), where
  about 300 m is true.
- **What the factor reaches — every reader traced 16/12**
  (`ecu/README.md`, *Who else reads it*; *read in the code* unless
  marked):
  - **The warm idle, one path: the idle air.** The pre-control × a
    curve on the factor (0.89 at 0.70 or below), then pre-control,
    adaptation (055.3) and regulator (055.2) × the air's density term,
    128 / factor — 1.45 at 0.70 or below, 1.12 at the reset value. At
    0.60–0.70 **the pre-control stands at 1.29 times and the governor's
    air works at 1.45 times what a factor of 1 gives** (1.2 and 1.3
    times the first minutes after a reset). The regulator takes the
    level back within seconds; what stays is the gain and a pre-control
    that over-serves every step (*reasoned*; H8).
  - **Measured beside it** (every log with 055): learnt air −1.0 to
    −1.5 g/s on an idle of 3.1–3.3 g/s since October (`loop1`: −1.51,
    regulator −0.11, factor 0.65), −0.73 on 11/9, before the body; in
    22 settled windows with 003, 014 and 055 the two sum to −1.03 to
    −1.34 g/s over a factor × air term of 0.74–0.88 — the predicted
    way, about a third of the predicted size: **neither shown nor
    excluded**.
  - **Not reached**: the idle's spark; the warm idle's fuel (the
    meter's load, far under the cap); the lambda controller's maps; and
    **014** — no reader of the factor writes its counter or state.
  - **The start and the cold phase**: cranking fuel × 0.89 at 0.70 or
    below (0.96 at reset); the phase after a start with coolant at
    about 10–40 °C (idle 100 rpm up, its own spark and mixture) **is
    ended when the factor is under 0.70** — the same cold start runs
    with it or without it by where the last drive left the factor.
  - **Four diagnoses stand still under 0.72–0.74**, each only at a
    standing closed-throttle idle: the tank ventilation's check, the
    idle speed's check, one that takes hold of the lambda controller,
    one not read; most warm stops since October ran without them.
    **Whether a stop differs with them**: 014 at 8.4 a minute under
    0.72 (13 captures) against 1.9 over (23) — **gone without the
    image-change days of 12–15/12** (5.8 against 4.2, 8 and 15
    captures, z 0.6); grade, 3's weak strokes, dips the same — *not
    shown*.
  - **The model's load in the meter's place** (`D0CC` bit 1): only on
    the air mass meter's own diagnosis, 2.3 s at a time (read again
    28/12: `ecu/README.md`, *An upshift at every moment*; the collapsing
    reading at a wide throttle, as it read to then, cannot come in this
    calibration); never seen on the car's frames.
  **So a factor of 0.65 where about 0.96 belongs reaches the idle
  through the governor's air alone**; 032's idle cell has no path from
  it but that air (the −0.4 above is not explained by the code).

*The meter's two states, below (3–10/12), were read before the cap was
found; the cap explains them (above; `refuted.md` C35, C36, C38). Kept
for their measurements.* (the full text before 18/12: [open.md at
b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/open.md))

**Not one night: the meter's two states** (3/12 and 9/12, *the owner's
questions*; *measured*, every capture with pulls, kept in
`captures.csv`'s `wot_mg`, `pull_ratio` and, since 9/12, `wot_b7`; not
made a symptom, *the owner's decision*, 3/12). **b7 at full throttle
falls in two groups**: on the remap (to 3/11) all nine drives high, b7
185–194 at 4,500 rpm; on the original map six high (183–194: `42`,
`46`, `51`, `58`, `61`, `62`), **eight low (153–172: `43`, `49`, `55`,
`56`, `60`, `63`, `64`, `65`)**, two between (`53`, `54`), and **`66`
both**. On the low drives b6 and the fuel a stroke fall about a tenth,
003 reads 13–17 % less air at full throttle and about 4 % less at idle
(3.05–3.10 g/s against 3.14–3.38) — **an error at full throttle, part
throttle reading alike** (*Only with the throttle open*) — while **the
acceleration does not weaken** (*the owner*: "the car pulls exactly the
same"). **The garage's three** (`63`–`65`, 8/12) all low; `63` turned
low within the drive, `65` the lowest of 28 (b7 157, 418 mg). **`66`
(10/12, adaptations just reset)**: **the first nine pulls low** (b7
149–160, 397–425 mg), **every pull from the tenth high** (03:15:35 on,
b7 181–186, 442–488 mg). **Pull by pull** (`wot_pulls`, 10/12; two
seconds in 3rd or 4th at 3,500–5,300 rpm): the remap's nine high but
one pull between (`28`); on the original map six of seventeen read both
— `43` LLbH, `49` LLLLLLLLHL, `53` LHHH, `54` HHbbLLbbHH, `63`
HHbbbLLLLLLLL, `66` LLLLLLLLHHHHH — the rest one state (`60` LLLLLLL,
`65` LLLLLLLLLLLL, `55` LLLLLbL, `61` HHH, `62` HHHH). `66` changed
within four minutes of ordinary driving, no stop, G42 and 004 the same;
`changecheck.py check` prints the state pull by pull. **The idle did
not follow** (*measured*, one drive): `66`'s stops after the change
read 3.07 g/s, the low state's idle figure, fuel 1.10 l/h as always.
**The drive home the same afternoon** (VCDS 014 003 020 only): **all
thirteen pulls high** (463–502 mg, 83–90 g/s), twelve hours and four
drives later; its warm stop again the low state's idle figures (3.06
g/s, 3.6° advance) and 014 as on the low drives (S3, *Against the air
mass meter's state*).

**Not the warm-up, and not a step met once in the drive** (10/12, *the
owner's question*; *measured*, every pull of nineteen drives on the
original map against minutes since start and oil): **the first pull
high on nine drives, low on ten** (high at 11–17 minutes, oil 85–103
°C; low at 9–18 minutes, 83–92 °C) and **low late as well** (`44` at
35 minutes, `63` 31–40, `56` thirteen after its restart); b7 against
minutes ρ +0.11, against oil +0.20 (116 pulls) — not a rule. **It
turns both ways with no key-off**: low to high on `43`, `49`, `53`,
`66`; high to low on `63`, `54`, `49`. Pulls seconds apart read alike;
a change shows across one to four and a half minutes without a pull.

**Nothing on the bus or in VCDS switches with it** (10/12, *the
owner's question*; *measured*, the six switching drives, every byte
and bit of the fourteen identifiers and every VCDS field logged, 001,
003, 004, 014, 020, 033, Spearman against the pull's b7): **only what
the ECU reckons from the air follows in all six** — 0x280 b1, b4, b7
(ρ +0.79 to +1.00) and 0x288 b6 (+0.81 to +1.00); no flag, status,
temperature or other unit's byte; 0x488, 0x5D0, 0x5D8 do not move. In
VCDS likewise only 003's air and advance and the lambda loop at full
throttle (*What the maxima follow*, the ECU's own lambda loop); 020, 014's recognition and 001's status bits do not. `66`'s
004 drifted, not stepped; on 2/12 at −5 °C `60` read low and `61`–`62`
high. **Nothing measured switches with it but the reading's own
consequences.**

**What the maxima follow, and which reading is right** (9/12, *the
owner's question*; *measured*, every full-throttle second of the 27
captures with pulls, 3rd and 4th at 3,500–5,300 rpm, b7 brought to
4,500 rpm, torque by `drivescan.py --pulls`, fuel off 0x480, the
hour's weather at Ruzyně from Open-Meteo):

- **Two states, not a drift**. The map's five tables cannot move the
  meter's reading (`refuted.md` C33).
- **Nothing measured goes with it**: not the outside temperature (−5.0
  to +9.2 °C), pressure (956–989 hPa), density (1.18–1.29 kg/m³),
  humidity (68–97 %), hour, oil (86–107 °C), minutes since start, tank
  or 032; **nor the factor on the bus** (0x488 b3 0x8D throughout `60`,
  `61`, `65`; not the factor the ECU works with, 16/12); **nor a reset
  of the adaptations** (9/12, *the owner's question*; against
  `idle-log.md`): after resets the next drives read high, between or
  low, and it switches with no reset between. **It switches within a
  day** in the same weather (3/11 `42`/`43`; 12/11 `49`/`50`; 1/12
  `56`/`58`; **2/12 `60` low at 03:30, `61`–`62` high at
  09:00–10:00**) **and drifts within a drive over minutes, either way**
  (`63` 188 → 153 in six minutes, `60` 150 → 172, `43` 165 → 184).
- **The engine's torque does not follow it**: within drives 0.33 Nm per
  bit of b7 where b7 claims 1.06 (r 0.14, 716 s); between drives −0.3
  (r −0.32, 25 drives); **`60` against `61`–`62`**: 161 Nm against 174
  and 158 at b7 153 against 194 and 193.
- **The fuel follows it about half-way**: low drives 49.3 µl a stroke
  against 53.8 (−8 %) at b7 −13 %. The counter agrees with the pump to
  0.6 % over a tank ([`docs/firmware/fuel-check.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/fuel-check.md)) and shows **the remap's leaner top**
  (the original's high drives 7 % more fuel at the same b7; C33 has the
  remap taking 3–7 %) — the method reads a few per cent.
- **By the ECU's own figures the low reading is impossible at the
  outside air's density**: λ 0.83–0.97 and a filling of 81–88 % on the
  high drives, **λ 0.73–0.87 and 64–73 %** on the low — a fifth of the
  breath gone that the acceleration does not show.
- **The ECU's own lambda loop says the same** (10/12, *the owner's
  question*; 001 on `53`, `63`, 033 on `49`): **in the low state the
  loop stays closed at full throttle**, adding +6 to +22 % (`63` +10.9,
  `53` +6.3) with the probe switching, **where every high pull reads
  0.0 with the probe at 0.79–0.82 V** (the map's enrichment; the loop
  opens at about b7 160–170, S1's *The lambda control does not set
  it*). That is the ECU's own probe finding more air than read, and why
  the fuel follows only half-way (*reasoned*).
- **Not the pedal: the loop opens on load** (10/12, *the owner's
  question*; 0x280 b5 at every pull of seventeen drives, 003's plate on
  `53`, `63`, `66`). **The throttle is on its stop in both states**: b5
  a median of 218 (canfuel's pedal calibration, [`frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md)), 003's plate 88.3–89.8° low,
  87.7–89.8° high. **The loop's opening follows b7**: open in 8–19 %
  of samples below b7 160, 50 % at 160–170, 65 % at 170–175, 90 % at
  175–180, all but one of 150 above 180 (lower at 5,500–6,500 rpm); at
  b7 180+ with b5 150–180 closed in 28 of 36, with b5 180+ open in 231
  of 238. **The enrichment is withheld because the computed load stays
  under its line** (*reasoned*).
- **Only with the throttle open** (10/12 evening, *the owner's
  question*; 003's air by speed and angle, `60` against `61`, `62`,
  with `65`, and between pulls within `43`, `53`, `54`, `63`, `66`).
  **Up to about 35° the two states read the same air** (0.98–1.08 in
  every cell of 3–35° at 2,000–4,000 rpm; within the switching drives
  a median of 1.04). **The deficit appears only where the throttle
  stops throttling**: 0.84 at 35–50° and 3,000–4,000 rpm, 0.84–0.88 at
  70–95° and 4,000–5,000, at full throttle 0.83–0.91 in every 500 rpm
  from 2,500 to 6,500 (356–429 mg against 409–509), the g/s still
  rising with speed in both. **At one reading it is there or not by the
  throttle**: about 35 g/s reads alike at 35–50°, 9 % low at full
  throttle. **The low state is the smoother**: b7's frame-to-frame
  scatter 0.12 % against 0.41 % (0.53 % on the remap), within the
  switching drives 0.11 against 0.40; tip-in no slower (0.53 s against
  0.38 s, p 0.19).
- **The ECU's advance follows its reading** (003): at full throttle
  **20.3–21.8° at 3,000–3,800 rpm on the five low drives, 18.8–19.5 on
  the fourteen high** (20.3–24.0 against 18.8–20.3 at 3,800–4,500);
  `53` and `54` 18.0, with the most retard in 020 (`refuted.md` D21).

**So the lower figure is the wrong one** (*measured*; the rated 170 Nm
and 85 kW set b7's scale at 185–191 on `19`, the road confirmed it at
0.95, [`docs/firmware/frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md), *The scale*): the same air in both
states, read 13–17 % low at full throttle in the low one. **What it
cost**: full throttle about 8 % leaner — λ about 0.95 instead of 0.87,
as lean as the remap ran its top for eight years (*reasoned*); no loss
of pull; above 5,300 rpm the low drives' 020 retarded more, the weather
mixed in (`refuted.md` D21, *Against the meter's two states*). **What switches it:
the altitude factor, moving the cap** (16/12, *The low state is the
load's cap*). Not the meter's earth (it would read *high*), and **not
the meter's supply, reference or signal path**: a fault on the voltage
reads alike at one voltage whatever the throttle (*reasoned*;
`refuted.md` C36). **Unmetered air between the meter and the throttle**
(9/12, *reasoned*) would have to open under load; at idle the throttle
on the low drives 2.34–2.54° against 2.44–2.63° (the direction, not
apart); the idle's air from the fuel about 3.29 g/s, the low ones 6–7 %
under; against it, the 35–50° cells at 2,000–3,000 rpm read alike
(`refuted.md` C36, *What would revive it*). **A look at the meter's
hose and clamps costs nothing.** **Not the plus's level, and not 8ae**
(*the owner's questions*, 9/12): the low state came with the old
alternator and stays with the new; H22's gap at the ECU read alike on
27/11, 5/12, 7/12, 8/12 while the state switched; Bosch's HFM 5 takes
8–17 V at under 0.1 A (*What the literature says*); the renewed plug
neither made nor cured it. **Step 4 as written** (dropped 16/12;
canfuel's [`d177ba4:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/d177ba4/docs/engine-health/plan.md)) read at rest and at 3,000 rpm
in neutral, about a tenth of a pull's flow (*reasoned*); kept as it
was (*the owner*, 9/12). **A meter on a lead into the cabin during a
drive is not done** (*the owner*, 9/12).

**The intake's temperature — read on `step2`, 10/12: the outside air's**
(the sixth research, 9/12). G42 sits in the meter (contact 1, 8ah) and
is 004's fourth field. Air 40–50 K warmer is 13–17 % thinner, which
would make the meter right and the acceleration wrong (*reasoned*).
**No warm-air intake on this car** (*the owner*, 9/12, off the car):
**the air box draws outside air from the front, by the driver's
headlight**; VW's `06A 253 041 AD` is the 1.6's preheating (VW Classic
Parts' engine-code line names only 1.6 engines). **Read on `step2`'s
pulls** (`66`, VCDS 014 003 004; *measured*): **G42 7.5–10.5 °C
through every full-throttle pull of the first half** — **7.5–9 °C at
the low pulls, 9–10.5 °C at the high** — 16.5–25.5 °C at the pulls
after the standing idles, 11 → 45 °C over a 26-minute idle (51 °C on
`63`). **So the low state is not warm air drawn in** (`refuted.md`
C35).

**Not the ECU's earth either** (9/12, *the owner's question*;
*reasoned*): contact 3 runs to the ECU's pin 12 (0.2 Ω at 8y, 15/11),
so a poor ECU earth lifts the meter and the ECU's reference together
and cancels; it would show in 004 (H22). **`step2` logged it** (10/12,
`66`, a low drive): 13.37–13.86 V at the pulls against 13.79 at part
load — neither the supply nor the ECU's earth sags at a pull (H22).
**A fixed loss in the signal's volts does not read low by more per
cent at more flow** (Bosch's curves, *What the literature says*): the
curve is flatter at the top, so it is a larger error in g/s, a smaller
one in per cent.

**A wet loom, and the old meter's high reading — one cause?** (10/12,
*the owner's question*: the loom by the ECU long in water (not its
connector, *owner*, 10/12; *Water in the ECU's bay*, H22), the small
connector's earth wire black inside at Step 2; *reasoned*):
- **Which way a corroded wire moves the reading depends on where it
  is** (Ohm's law): **the meter's earth** (contact 3) reads **high**;
  **the ECU's own earth** cancels (*Not the ECU's earth either*), shows
  in 004; **the signal wire** (contact 5) reads low by a fixed share
  only if the ECU's input draws current (not known). **A leak between
  two wires** pulls the signal towards the other wire — towards G42's
  (contact 1, 4.6 V with the plug off) high below it and low above,
  most at a pull's 4–5 V; against it, the low state reads about 4 % low
  at idle too.
- **What was measured**: contacts 3, 4 and 5 end to end at 8y (16/11),
  0.2–0.5 Ω with the leads alone 0.2–0.5 Ω, inside VW's 1.5 Ω.
  Contacts 1 and 2, and wire against wire or body, not measured: **a
  leak is not measured**.
- **Against one cause for both**: the old meter's high reading (032
  −16.4 / −13.3 %) went with the meter and its plug half on 24/9 while
  the loom stayed; the old plug's loose terminals fit it (*reasoned*).
  **The low state came only on the original map** (none of nine remap
  drives through a wet October); it outlived the new plug (8ae) and
  Step 2's rings.
- **What the data can say** (`66`'s 004): **G42 dipped 0–1.5 K at the
  pulls in both states alike**, too coarse to see a small leak.
- **Against every form on the wire, since 10/12 evening** — settled,
  `refuted.md` **C36**, with the owner's agreement: a fault on the
  signal's voltage reads alike at one voltage whatever the throttle,
  and would pass the flow's scatter through where the low state is the
  smoother. **The wet loom stays H22's** (*Water in the ECU's bay*).
- **What would show it**: both plugs off, each of the meter's five
  wires against the others and the body on the highest Ω range — open
  is sound, kΩ to MΩ a leak. *Proposed 10/12; a note here, not for the
  plan (the owner, 10/12)*; since the evening it would test H22's
  water, not the two states.

**What the literature says — the meter's research** (9/12, *the
owner's request*; Ross-Tech, VW, Bosch; English, German, Czech):

- **No hot-film meter reading in two states was found.** The trade
  knows a meter that **slowly loses its reading, often with no fault
  code** (Ross-Tech's tech tip, 2013; Ross-Tech's wiki, P0102; Hella,
  10/9/2001, VW TDI); Bosch's HFM 5 and 6 change after about
  80,000–100,000 km (F. Wolff, Rostock with IAV, 2012) — this meter
  was eleven weeks old.
- **The one temporary error documented is water** (Hella, 9/10/2007,
  **Golf IV TDI**: a saturated filter, humidity at the element, power
  lost, functional again once dry; Bosch, US 7,487,034 and WO
  2006/108734, no direction). **Not the rain, at least not alone**
  (*measured*, Open-Meteo at Ruzyně): `55`, `56`, `60` low with no rain
  in 48 hours, and **the three days with both states (3/11, 1/12, 2/12)
  were dry**.
- **Bosch's sheet for the HFM 5** (sensor catalogue, about 2003, pp.
  56–57, `w124performance.com/docs/Bosch/Bosch_HFM_MAF_sensors.pdf`;
  *manufacturer*): supply 8–17 V at under 0.1 A, output 0–5 V; pins 1
  the temperature sensor, 2 the supply, 3 the signal earth, 4 the 5 V
  reference, 5 the signal; accuracy ≤ 3 %; **"only part of the
  air-mass flow is registered by the sensor element"**. This meter
  (housing `0 280 218 002`, `vehicle-history.md`) is not among its five
  part numbers; their curves share one shape.
- **What the curves leave** (*reasoned*): about 1.3–1.7 V at idle,
  3.8–4.8 V at a pull; **no plain loss on the signal's wire, the earth
  or the reference makes the pattern alone**, and the supply is out of
  it above 8 V. **Pulsation reads low on a slow film** (US 5,668,313;
  US 6,556,929; *general*). Since 10/12 evening the error is shown not
  to be a function of the signal at all (*Only with the throttle open*).
- **Ross-Tech's rule**: a healthy meter peaks at about 0.8 × rated hp
  in g/s — **about 91 g/s for 85 kW**; the high drives 89–94, `60`, low,
  87.4: **the peak would not tell the states apart**. The part-load cell
  +3 to +9 in both, inside VW's ±10 % (`vcds.md`; `lambda-adaptation.md`,
  *Off idle*).
- **Weighed**: no ranking change. A look at **the meter's inlet screen
  and sensor opening, the air box's clean side (the putty of 12/10) and
  the filter's fit** costs nothing — **not planned** (*the owner*, 9/12:
  no real effect). On 12/10 the screen was clean
  (`photos/airbox-2026-10-12-outlet-maf.jpg`).

**The ECU's own software?** (9/12, *the owner's question*; *reasoned*;
answered 16/12 by the cap, *The low state is the load's cap*):
- **For**: the low state only on the original map; inside the ECU it
  reaches the advance and b7 in full, the fuel half at full throttle
  and not at all at idle (*The idle in the two states*); only with the
  throttle open, and smooth, as a modelled value would be. **Bosch's
  patent EP 0 485 418 B1** (priority 1989; *general*) takes the air
  from a map of throttle angle and speed × a learnt height factor where
  return flow spoils the film.
- **Against**: both flashes carry the same code, the remap's five
  tables no meter curve (`refuted.md` C33); it drifts within a drive
  and both ways (*Not the warm-up*); the patent's range ends at about
  3,000 rpm; 0x488 holds through the switch (*Nothing on the bus or in
  VCDS switches with it*; 16/12: the byte on the bus is not the factor
  the ECU works with, `C00D`, which does move — *The low state is the
  load's cap*); the low pulls' level wanders more (b7 149–173 against
  181–197).
- **The owner's three forms** (10/12 evening):
  - **Damp in the ECU** (H22's *Water in the ECU's bay*): acts on the
    signal's voltage, against it as *Against every form on the wire*
    (*A wet loom*).
  - **The original written back wrong on 3/11**: a wrong byte is fixed
    and cannot switch within a drive; **a read-back by the tuner
    compared with the original's SHA-256** (the owner's private artifact
    *Beetle AQY ECU flashes*) would close it. Not planned.
  - **A learning still settling, a thousand km or so**: **the low state
    came on the reflash's own day** (`42` high, `43` low) and both
    states turn up all through with no trend; 032 and 055 cleared
    (24/11, 10/12) without the state following; no M5.9.2 adaptation
    learning over a thousand km found (*general*). So not this.
  - **The flash images cannot answer it** without a map definition.
- **What would decide it** *(decided another way 16/12: the states are
  the ECU's cap, *The low state is the load's cap*; Step 4 left the plan
  the same day, canfuel's [`d177ba4:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/d177ba4/docs/engine-health/plan.md))*: the meter's voltage beside 003, through a
  drive's pulls — **only full throttle shows the state**. *Proposed
  10/12; declined by the owner the same day: the plug too cramped to
  drive with the probes on it.*

**The idle in the two states** (9/12, *the owner's question*;
*measured*, `changecheck.py`'s figures of the sixteen drives on the
original map with five seconds or more of full throttle, against b7 at
full throttle; Spearman with the seconds above 4,000 rpm before the
stop and the date held out; Mann–Whitney, eight low against six high):

- **Nothing on 3 or the common part.** Common part 2.89 against 2.94
  rpm rms; 3's level −12.0 against −11.3 %; its floor, swells, depth,
  longest floor, weak strokes none apart (p 0.2–1.0); time in swells 22
  against 12 % (p 0.2); grade 54 against 64 (p 0.6).
- **014 apart**: misfires a minute at the warm stop **4.5 against 1.4**
  (p 0.013), **3's share 91 against 71 %** (p 0.011), holding with the
  revs and date held out (ρ −0.59, −0.56) and before the garage (4.0
  against 1.4, p 0.05). Over all 24 drives, remap included, not (ρ
  −0.13): the remap's high drives counted 4–12 a minute.
- **4's level** +2.0 against −0.6 % (p 0.013); **the injection's slow
  swing** 1.05 against 0.86 % (p 0.03); dips 6.3 against 3.6 a minute
  (p 0.06).
- **What the ECU reckons at idle follows; the fuel does not.** 003's
  air 3.05–3.10 g/s low against 3.16–3.38 high, advance 3.4–4.1°
  against 2.6–3.2 (p 0.004 each); **the fuel off the counter the same,
  11.4 µl a stroke** (1.09 l/h at 797 rpm), the loop's mean and 032's
  idle cell alike. The low reading does not reach the idle's mixture
  (*measured*); the reckoned load and advance do (*reasoned*).

**Weighed** (*reasoned*): 28 figures on sixteen drives give one or two
such differences by chance; two pass — 014 with 3's share, and 4's
level — so **014 is a lead, not a finding**: the low state through the
reckoned load and advance, or the low drives being those with the most
full throttle (ρ −0.60) and high revs before the stop (−0.64). **Checked
9/12** (S3): it holds without `42`'s zero, and on the long stops every
low drive counted more than every high one. **Per weak stroke of 3's,
014 counts twice as many on the low drives** (S3, *Against the air mass
meter's state*): half of it the detector's ruler. The ranking and the
fit tables are not changed (*a lead; the owner's to weigh*); the
lead does not hold on the factor itself (*The idle against the
factor*).

**Its links and its places in the rankings, as they stood in `open.md`:**

- A8 — **H23** the ECU's throttle model against the throttle body of 2/10 (until 16/12: the air mass meter's connector or signal) — **The new meter of 24/9**: the engine is sensitive to the meter at idle through the governor's model (the old meter: b7 twice, the 0.8 Hz hunt 60 % larger, the dips doubled, the common part and 3 unmoved). Against: no flicker or drift on the bus, the same injection for all four; it cannot make 3 or the common part's scatter; 8ah (1/12) drowned its governor form in a lean misfire on all four; 8ae's renewed plug (2/12) moved neither the idle, its air nor 032. **Two states since 3/11** (*Not one night*, *What the maxima follow*): eight of sixteen drives on the original map read 13–17 % low at full throttle while the car pulls the same, **only with the throttle open** — not the wire, a damp ECU board (`refuted.md` C36), the weather, the warm-up, the plus, 8ae or the ECU's earth; G42 the outside air's in both states (`refuted.md` C35); the low state's lambda loop at full throttle adds 6–22 % — the ECU's own probe finding more air than read (10/12); on the low drives 014 counted 4.5 a minute at the warm stop against 1.4 (S3). **A wet loom** (10/12): the meter's wires sound end to end at 8y, and the remap's nine high drives on the same loom stand against it; the wet loom stays H22's. **16/12 — the two states are the ECU's cap on the load, not the meter** (*The low state is the load's cap*; `refuted.md` C38): the load field at 99.5 % through the low pulls, the altitude factor that moves the cap learnt from the meter against a throttle model and standing at 0.60–0.78 since the throttle body of 2/10 (0.99 on 24/9); the meter sound at full throttle with the cap clear; **the idle's figures not following the factor** (17–20 captures), the 4.5 against 1.4 not holding on it. Added last, *at the owner's request*, 28/11 — the meter's inlet screen, the air box's putty and the filter's fit — a look, costs nothing, **not planned** (*the owner*, 9/12: no real effect, only 014 reads differently); **`alt1`**, 16/12: VCDS 014 006 003 on an ordinary captured drive (`plan.md` Part 1); the factor's readers **traced 16/12** — the idle air the one path into the warm idle; Step 4, the plug measured from behind, **dropped 16/12** (*the owner*); 032 at the end of drives; the two throttle bodies on the bench, the original back for one drive and a recipe that holds the factor up **closed by *the owner*, 22/12** (`../proposals.md`, were C4 to C6)

## D. Symptoms closed

Moved out of `open.md` when it was condensed, 20/10/2026. Each was closed at
the owner's decision; the full entries, with every measurement, are in
canfuel's [`d327332:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/d327332/docs/engine-health/open.md). **Heard or seen again → it
reopens in `open.md`.**

### D1. S6 — the exhaust is not tight — closed 12/10/2026
The joint behind the converter: the pipes read 54.2 and 55.0 mm against the
connector's 55 (*owner-measured*), so the narrower one moved in it even fully
tightened. Shimmed with thin stainless sheet and exhaust sealant on 12/10
(`photos/exhaust-joint-2026-10-12-*.jpg`) and not heard since; it lies behind
both probes, so it was never the idle (A13). Heard again → the hangers, then a
welded joint.

### D2. S7 — the cold start — closed 26/9/2026
Fixed by the new injectors (C3). Of 14 captured starts in `24`–`38`, 13 had
`StartDip` 0 and one 15 rpm, cold and warm alike; crank to first firing
0.69–1.38 s, a spread rather than a trend.
**24/10/2026, one bad start, kept closed** (*owner's decision*): after
about 4 hours parked outdoors, nose uphill, it caught and died at once, as
if without fuel; the next start and every other that day normal, the first
such in about a month. Not captured. A tank just filled to 51 l makes a
pickup starving on the slope unlikely (*reasoned*); a rail that lost its
pressure while standing fits (*general*), as does the first tank of Orlen
Verva 100 (`idle-log.md`, 24/10). **Another → S7 reopens.**
**25/10/2026: reopened** (*owner*): the cold start of the morning died at
once again, the second ran. Back in `open.md` as S7; this entry stays as
its history.
**31/10/2026: closed again, as the fuel** (*the owner's decision*,
30/10: one clean cold morning on OMV would close it). **Reopened**: of the
eight first starts after a stand on Orlen Verva 100 with the second can of
BG 44K (24/10 afternoon to 29/10 afternoon), six were bad — caught and
died (24, 25, 28/10 afternoon), carried by a held starter (26/10,
`StartDip` 218), did not fire at all in 3–4 s (29/10 morning), caught a
little (29/10 afternoon, `StartDip` 103) — one hesitant (27/10, primed)
and one about clean (28/10 morning). Primed and plain alike, so not a rail
draining while standing; after hours outdoors and out of the garage alike.
**On OMV MaxxMotion 100plus**, filled 29/10, four in a row without a fall:
30/10 morning after 16 hours (`StartCrank` 0.77 s, `StartDip` 0, coolant
20 °C; a slight hesitation, about 8 km of OMV in the lines), 30/10
afternoon (0.70 s, 0, coolant 38 °C, about 30 km on OMV) and evening
(clean, not read), and **31/10 morning after about 12 hours in the garage,
cold: about 0.7 s, `StartDip` 0, coolant 22 °C, oil 26 °C, 17 °C in the
garage, the battery 12.6 V** — in the 18–25 °C band where the Verva's
starts failed, and clean as before 24/10 (*owner*, album). At the Verva's
rate four clean in a row is a chance of well under one in a hundred
(*reasoned*). **The Verva or the 44K in it**: the OMV fill ended both, so
they are not split; the day on 44K in OMV (23–24/10) had no bad start,
which leans weakly to the Verva. What the fuel did is not known — the
reasoning offered while it was open (vapour through N80's small leak,
H16; deposits wetted by the cleaner, H13) is in the full entry. **Not
the cause**: the hose of 25/10, the oil of 26/10, the cable and pedal of
27/10, the clearing of 24/10 night (all after the first bad start); the
plugs and leads of 21/10 (clean starts until 24/10). The full entry, every
start with its figures: canfuel's [`3a8121f:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/3a8121f/docs/engine-health/open.md),
S7. **Another bad start on OMV → S7 reopens**, on the engine or the map
(H14, H7) — with one thing to read first: **5–6 l of the same OMV from a
can, filled 8/9 and so about eight weeks old, went in on 31/10** after
these starts (`vehicle-history.md`), about an eighth of the tank. Stored
petrol loses the light ends a cold start lives on (*general*), but eight
weeks in a closed can diluted eightfold is a weak suspect
(*reasoned*). **The first start with it in, 2/11**, after about 36 hours
in the garage at 16 °C (album, 08:22): **`StartCrank` 0.80 s, `StartDip`
78 rpm, `StartClt` 18 °C**, the battery 12.5 V — the first dip on OMV,
and inside the good month's own: 74 and 118 rpm on its clean starts after
10–19 hours at 12–14 °C of coolant (`idle-log.md`, 4/10, *The starts
measured from the capture*). The longest stand and the coldest coolant
on OMV so far. **Felt clean** (*owner*): a slight dip heard, which he
takes as normal; nothing near a stall, which is what the bad starts did.
S7 stays closed.

### D3. S8 — "loses breath above 5000 rpm" — closed 4/10/2026; reopened 17/12/2026 as "less willing above about 5,000 rpm at full throttle, and not quite healthy to the ear above 6,000", closed again 17/12/2026 evening
On the hard drive of 4/10 (`28`) b7 eased from 185 to 181 between 4,000 and
6,000 rpm rather than dropping, and the car pulled better at the top. Its
criterion — a held pull in 4th to 6,000 rpm with the display's `Power` — was
met only in part.

**Reopened 17/12 evening at the owner's word, closed again at his word the
same evening** (after `wot3`, `87`): the pulls are back, and **the sound
above 6,000 rpm he can hardly tell apart — probably the engine's general
noise at those revs**; he took the top end as it is. **On `87` he held 3rd
on the limiter on purpose**: 4.6 s at 6,220–6,340 rpm (capture 2,710.2–
2,714.8 s, the throttle floored; the ECU's torque 0x280 b1 down from 171
to 122–128 at 6,355 rpm, the limiter's intervention), 003.4 flat at 30.8°
in VCDS, **020 at 0.0 on all four fields throughout** (`vcds-wot3-014-
003-020.csv`, 388–392 s) — the knock control heard nothing at the limiter.
Whether the top end has its margin in warm air is read on 020 once more at
about 20 °C (D21; `plan.md` Part 1), a reading of the map, not
of this symptom. What stood under the symptom while it was open:

**What is felt** (*owner*, 17/12, `85`, the first drive on the fitted
throttle model): the pulls less willing above about 5,000 rpm,
"weaker again".

**What is measured** (C46, *The pulls after the fit*; `ecu/README.md`,
*Full throttle on the fitted model*): **not less fuel** — the most a
stroke of any drive and the richest front probe; **the spark 3.5–5°
later** at 4,500–6,000 rpm than on the days with the load on the cap
(21.8 / 22.5 / 24.4° against `81`'s 24.0 / 25.9 / 29.6°), the map
read at the load the engine has; the torque the acceleration needs
0–5 % under `81`'s above 5,000 rpm, inside what the bus tells apart.
So the seat has a mechanism and the bus no figure for its size.

**The cause is read in the map, not one the hypotheses differ on**:
until 16/12 the ECU's cap on the load made the pulls read the spark
map one to two columns to the left; the fit ended that. **No column
is added to the fit tables** and the idle's ranking is untouched —
like S4 it stands outside it; H23's entry carries the reading.

**What is done about it** (*the owner*, 17/12 evening; `plan.md` Part
1, *Next*, Part 2, *The spark at the top*): the next image raises
nineteen cells of the main spark map — up to 3° at 4,600–6,520 rpm,
each row on the columns of load its pulls read; **at the pulls' own
load, `A6` 137–141 to 5,500 rpm and 121 above 6,000, they add +2.25 /
+3.0 / +2.9 / +1.5° by band: `81`'s spark to 5,500 rpm and 2° under
it above** (*the owner*, 17/12 night, before the write: the corner
moved onto those columns; *as first built*, on the columns 110–140
for a load of 120–128 the pulls do not have, it gave +1.1 / +2.0 /
+2.4 / +1.6° — the audit's A011.2 — and the audit asked that it be
left so) — and
**020 is logged through its pulls**, because on the capped days the
knock control was taking that advance back from 4 and 2 above 5,300
rpm (S4). The rule it is read by is written there before the write.
**Read on `gate`** (`86`, 17/12; S4): the corner reached the engine
(003.4 23.3 / 24.8 / 27.8 / 33.0° by band, about a degree under the
forecast, the knock control's share included); quiet to 6,000 rpm,
2 retarding above 6,000 in 18 of 20 samples — "back by half" by the
rule as written, **withdrawn 17/12 night**. **His word** (*the
owner*, 17/12 night): the car drove well and pulled to the top,
nothing heard, much like the earlier maps; he will not have spark
taken out of the whole corner for a retard that was always there at
the top, and had meant to ask for more. **Read again by events** (S4,
*By events*; the knock control in the code): to 5,900 rpm the image
knocks no more than the original map did, and from there it is field
2 on the climb past 5,950 rpm, as on the original, only in every pull
— so **the corner stays for the drive home**, which logs 020 through
six pulls, three from about 1,500 rpm lifted at about 5,800 and
three carried to about 6,300 (`plan.md` Part 1, *Next*; what was proposed then — the
top two rows back to the map's own and a little more at 5,000–5,600
rpm — is dropped). **His second word the same night**: the aim
is this car on this petrol, not the original map — no knock above
6,000 rpm at all — and on reflection **the engine does not sound
quite healthy to him above about 6,000 rpm** (S4, *The owner's aim*).
So **`wot2` was built** — the rows at 6,200 and 6,520 rpm capped at
29°, under the original, the rest of the corner kept; nothing is
added at 5,000–5,600 rpm. **His third word**: no knock anywhere. By
cell (S4, *The whole map by cell*) `gate` knocked on the row at
5,000 rpm's stretch too — 4,800–5,300 rpm, five knocks in 50 s on
three fields. **His fourth**: the map made right over the whole
range is written before the drive home — **`wot3`**
(`69cc4028…8707`): `wot2`'s cap and **the row at 5,000 rpm two of
the corner's steps back** (`plan.md` Part 2, the rule, *`wot3`*),
half of what the corner gave this symptom at 5,000–5,300 rpm. **The
sound above about 6,000 rpm is part of this symptom and of S4** (his
decision). The torque by the acceleration not read.
**Read on `wot3`** (`87`, 17/12 evening; S4, *`wot3` read*): **one
knock in 212 s of full throttle, none from 5,900 rpm over eight
pulls** — the knock went with the spark, so it was knock (*reasoned*,
as written before the write); 003.4 flat at 30.75° from 6,200 rpm.
*The owner*: the pull cleaner, a hair less power about 5,500 rpm, the
same above; the sound above 6,000 rpm hard to tell at speed. The
torque the acceleration needs over b7's 0.97 (median of fifteen pulls;
`gate` 0.90), 0.85–0.91 at 5,000–6,000 rpm and 0.76 above 6,000 in
3rd — inside what the bus tells apart (`drivescan.py --pulls`).


### D4. S9 — the rich lambda trim — closed 4/10/2026
032 at −16.4 / −13.3 % on the old MAF, −3.1 / +4.7 % on the new one and near
zero at every read since: the old MAF over-read (C2). The airbox, found cracked
ahead of the MAF and sealed on 12/10, is a possible cause of that over-reading,
not shown.

### D5. S10 — oil at the back of the head — closed 4/10/2026
The valve cover gasket: the hardened original, then a wrong part on 2/10
(C17), replaced on 4/10 by Elring `915.653`; dry since, hot and cold. Neither
the ventilation nor the gasket was the idle (A15). The re-tightening stays in
`plan.md`'s standing items. *(26/10: re-tightened again by the
owner in the week of 19/10, hundreds of km on the gasket by then; the item
left the standing items at his request.)* *(16/11, the upper intake off for
the lower gasket, `plan.md` 8z: the cover's nuts tried by the owner, all
tight, none turned.)*

### D6. S12 — a hesitation on tip-in and after a gearchange — closed 4/10/2026 (reopened 10/11/2026 in a new form: D18, D19; D27 (S30), S32)
Withdrawn by the owner after watching for it: in his judgement mechanical play
in the mounting or the driveline, and the hesitation itself no longer felt.
*Reopened 27/10 at the owner's request (D18): felt all along,
and 014 counted on the road at such moments. Whether play or combustion
is open there.*

**Reopened 10/11/2026 night at the owner's request, in a new form**
(D18): a sudden hard jerk now and then at a crawl and on
moving off, as if the throttle were let go — not the pedal. What
follows stays as it was.

**Closed again 27/10/2026 evening, by the owner: the accelerator pedal
was sticking, and greasing it cured the jerk.** On the drive after it
(`test/fixtures/vcds/vcds-pedal-drive-2-014-003-055.csv`) the throttle
could be fed in smoothly for the first time with this car; the play of
the engine mounts is still felt but is ordinary (*owner*). The pedal
measurement is in `idle-log.md`, 27/10 evening. **What it does not
close:** 014 counting on the road at steady 1800–2200 rpm and 25 % load
went on after the greasing, with no tip-in — that is kept in `open.md`
S3, not here.

What `open.md` said while it was open, kept as it stood:

> **Widened by the owner, 27/10 evening: both — after a gearchange and
> on a tip-in after engine braking.** *Briefly this said "not the
> gearchange, only after engine braking"; he corrected it the same
> evening.*
>
> *Closed 4/10 by the owner as play in the mounting or the driveline
> (`refuted.md` D6); reopened 27/10 at his request.* **A jerk or hesitation
> as the throttle goes back on in the next gear**, felt for a long time
> (*owner*). **On 27/10 he watched 014 on the road and saw it count at
> exactly those moments**, and reads it as misfires rather than play. The
> log (`vcds/vcds-step6k-2-014-055-001.csv`, the drive before the A/C stop):
> **two episodes counted in steps of 12 while driving, 12 → 24 → 36 at
> about 2100 rpm and 12 → 24 → 48 at about 1900 rpm, both at 25–26 %
> load**, detection `aktivováno`; and **four shorter ones, 12 (once
> 12 → 24), at 1160–1920 rpm and 25–30 % load**, also `aktivováno`, one of
> them at 06:45 with the coolant at 55 °C (*re-read 27/10*). The gear is not in the log, so that
> they were tip-ins after a change is the owner's, not the log's. ⚠ The
> other changes in that field at gearchanges came with detection
> `deaktiv.` and read 13–18, not steps of 12: not misfires (*5/11: they
are, one each at a load- and speed-dependent weight, `open.md` S3, What the
number is*) (one 13, at
> 07:03:44, came with detection still `aktivováno` and cleared 2 s later).
>
> **Not settled that it is combustion** (*reasoned*): misfire detection
> reads crank speed, and **play that lets the engine rock as the drive
> takes up again shakes the crank** — exactly what H12 says and what the
> owner first concluded. A misfire on tip-in after a lift is also
> plausible: the overrun fuel cut leaves the port walls dry, and the first
> firings after it run lean (*general*). **What tells them apart**: a
> capture (0x280's engine speed per 180°) across a few such tip-ins — a
> firing that fails shows as one short step, the rocking of a mount as a
> slow oscillation at the driveline's frequency; or the same tip-ins with
> the clutch slipped gently, which takes the driveline out.
>
> **A third, mechanical, measured 27/10 evening: the pedal stuck** exactly
> where a tip-in starts. Ignition on, engine off, the plate came off its
> 5.6° rest **in jumps of 1–4°** (5.6 → 8.7 → 10.0) through the band where
> the ECU switches from idle to part load (about 9.5°); **greased, it moved
> in 0.4–0.5° steps**, the sensor's own resolution, and felt smoother
> (*owner*; `idle-log.md`, 27/10 evening). A pedal that breaks free opens
> the plate in one lurch, which the foot cannot feather — a jerk with no
> misfire in it. **It does not explain 014 counting** at those moments, so
> it would be one cause beside the other two, not instead of them. **The
> next drives tell**: whether the jerk is gone or milder, and whether 014
> still counts at the tip-ins.

### D7. S13 — the throttle's routine at every ignition-on — closed 2/10/2026
20–30 s of the throttle seeking its stops at every ignition-on. The new
throttle body does the same after its own completed 098, so it is how these
parts behave (C16).

### D8. S15 — a constant sputter from the exhaust near the engine — closed 12/10/2026
Heard from 9/10, at every load. The cold tailpipe test of 12/10 found no leak,
and since S6's joint was shimmed the same day it has not been heard at all: in
the owner's reading it was that joint all along. *The entry used to say that
joint could not be the source; the owner's ear on the car outranks that.*

### D10. S18 — cylinder 3 dropped out, cold, with a tick at camshaft rate — closed 24/10/2026
**What happened, 18/10** (*owner*): on a short gentle drive cold the engine
ran on three cylinders for a while, with a tick that followed engine speed;
**P0300 and P0303** stored, the first cylinder the ECU ever named. The tick,
off the owner's video: once per 720°, camshaft rate, all four firing beneath
it (`photos/tick-2026-10-18-cold-spectrogram.png`). Cylinder 3 dropped out
again with the lamp flashing; after a restart all four ran. That afternoon,
warm, the tick came back for a few minutes and went by itself; **014 read
two bursts under part load, 270 and 351**, where sixteen earlier logs never
read above 72 driving. The cleaner's tank had just run out.

**Since**: **no tick, no three-cylinder running, no lamp** on any drive
from the evening of 18/10 through 24/10 (*owner*) — `39`, `40`, the first
44K tank driven hard with long stretches at 5000 rpm, full-throttle pulls
on most of them; fault memory empty after `39`, over 19/10 and on 23/10.
**And the hardest test the car can be given**, 24/10 (*owner*): about
340 km in the day, about an hour of it above 4000 rpm, much held at 5000,
with none of it — the misfires under load of the 18/10 afternoon
included.
**The look inside, 19–20/10**: on 3 alone a layer of deposit come away from
the exhaust valve and the crown (`idle-log.md`).

**Closed at the owner's decision**, on the run of clean drives that
`plan.md` Part 2 (*The S18 drives*) set as the reading: it faded, which
reads for **a flake of deposit under 3's exhaust seat** (`open.md` H13)
over a lifter or valve that hung (H1), and does not prove it. Not settled:
the cause. **Heard or seen again, above all cold → it reopens in
`open.md`**; item 5's drive rules in `plan.md` stay until the map goes back.
*(26/10: they left `plan.md` at the owner's request — he keeps them as a
habit until the map goes back, not as a step.)*

### D11. S22 — a tick once per engine cycle, heard during the hydrogen clean — closed 9/11/2026
**Closed at the owner's decision, 9/11 evening, as the clean's own
sound**: he heard it clearly only during the clean, before it only now
and then while driving, and standing it did not tick much before or
after; the once-per-cycle part of the sound is in every engine-bay
recording since 12/10 at about the size it had in the clean, and stood
out only on 18/10 (D10). *Reasoned*: oxyhydrogen in the charge burns
faster and peaks harder, so the cylinders' usual small difference
(`evidence.md` S1, *A steady pattern over the cylinders*) is heard louder.
**Heard again in normal driving, clearly → it reopens in `open.md`.**
**Reopened 11/11/2026 night** (*the owner's decision*): heard again at a
warm stop after a hard motorway run, no clean, "the same pattern, or
nearly, only quieter" — `open.md` S22. Kept here, as everything is.
The entry as it stood in `open.md`:

*Added 9/11 at the owner's request.* **During the hydrogen clean of 9/11**
(`plan.md` 8), oil 97–102 °C, the provider's machine holding the engine
at about 1,750–2,150 rpm, the bonnet open: **a regular tick from the
engine** (*owner*). **He hears it at other times too, more under load**,
and reads it as the valves (*owner*). It never stops; **only its
loudness changes** (*owner*, and the recordings agree).

**What the recordings show** (four phone videos at the engine bay,
album 10:25:26, 10:25:54, 10:31:22 and 10:39:18, 9–35 s each; the
envelope of the sound at 2–12 kHz against the engine speed on the
capture at the same moment; *an ad-hoc script, not kept*): **the
strongest rhythm in every one is once per two crank revolutions** —
17.1 Hz at about 2,050 rpm, 15.3 Hz at about 1,840 and 14.7 Hz at about
1,770, each the camshaft's frequency to within the engine speed's
reading. Following the engine speed, it is the engine, not the machine.
Across 3 s windows it stands **3 to 10 times above the spectrum's
median and never drops out**, rising and falling over seconds.
**It comes in bursts** (*owner*, 10:50: "in cycles, perhaps two a
second, audible in one and not in the next"): measured cycle by cycle
on the videos of 10:39 and 10:50 (a fifth, 33 s at about 1,960 rpm),
the tick is loud in about a third of the cycles, **in stretches of a
median 0.3 s (about five cycles) with quiet ones of 0.3–0.7 s between**,
and those bunch into episodes of several seconds; the stretches are
irregular, with no fixed period (the tick's strength correlates with
itself only out to about half a second).

**Read** (*reasoned*): **one source, once per cycle** — one valve's
lifter, one injector, one cylinder's exhaust port leaking at its
joint, or one cylinder's combustion different from the others (S1's
steady pattern, *A steady pattern over the cylinders*, gives that
rhythm too). The band, 2–12 kHz, is where a mechanical tick sits
rather than the exhaust's beat, which leans to a part, but the sound
alone cannot exclude combustion. **One microphone cannot say which
cylinder.** **Not the same as** S16 (in neutral, cold, gone with the
clutch pedal down: the gearbox side) or 8/11's cold clatter of the
first two seconds (H1); 18/10's tick (`refuted.md` D10) came with
cylinder 3 out and did not come back. **The hot recording of 26/10
found no lifter at idle** (H1); this one was off idle.

**After the clean** (9/11, stop 7, bonnet open, neutral, oil 101 °C;
album 12:06:57, 112 s at idle, and 12:09:20, 62 s, 13 s at idle then
about 45 s at **about 1,120 rpm** — not 1,800, the capture says; the
same envelope against the capture's engine speed; *ad-hoc script, not
kept*): **the once-per-cycle rhythm is still there, as strong** —
its amplitude at the camshaft's frequency **7.8 times the envelope
spectrum's median at idle and 8.2 at 1,120 rpm**, against **4.1–10.7**
in the eight videos of the clean at 1,770–2,060 rpm by the same
measure. **It is there at idle too**, which the clean's recordings did
not test. **The idle video moves the phone along the top of the plenum,
A-B-C-D twice** (read off the frames; the last place beside the throttle
body, as he described cylinder 4 at the clean's dictaphone recording,
so *reasoned* 1-2-3-4): the rhythm 10–17 times the median at every
place and the level within 2 dB — **no place louder**. The plenum sits
over the cam cover, so the phone was not on it (*reasoned*). **Read**
(*reasoned*): the tick did not go with the clean, which is a part's
(H1's lifter, H2's port) or one cylinder's steady difference in burn
(S1: 4 short and 2 strong were kept), not a deposit's; which cylinder
is still not said — the stethoscope on the cam cover, hot (`plan.md`
9), and at idle is enough now.

**Against the earlier engine-bay recordings at idle** (9/11 evening, *the
owner's question*; every album video with the bonnet open and a clear
firing line; the same measure, engine speed from the sound's own firing
line; *ad-hoc script, not kept*): the once-per-cycle part **7.1** on
15/10 (the vacuum gauge, warm, 3½ min), **1.7 and 4.9** on 14/10 (the
gauge, cold), **3.3–4.2** on 12/10 (the cold exhaust test), **16.4 on
18/10** (cylinder 3 out with its tick, `refuted.md` D10), and **7.8**
after the clean. **So the rhythm is in every recording, at about
today's size, and stood out once — 18/10**; the clean's videos at
1,750–2,150 rpm (4.1–10.7) are not above it either. ⚠ The phone's place
and distance differ from video to video, and with all four cylinders
firing a little unequally (S1's steady pattern) a once-per-cycle
part is expected in any recording; this measure cannot tell a tick
from that. **The owner** (9/11 evening): he heard the tick clearly during
the clean, before it only now and then while driving, and standing it
does not tick much now — nor did it before; **the clean's sound he takes
for an anomaly of the clean itself**, its extra hydrogen and oxygen in
the intake. *Reasoned*: a charge with oxyhydrogen in it burns faster and
peaks harder, so one cylinder's difference becomes louder; the
recordings neither confirm nor refute it. **Whether S22 stays a symptom
is the owner's to decide** (asked 9/11 evening).

**Tests**: the same recording **after the clean**, at the same engine
speed, against these four — a deposit's tick (H13) would change, a
lifter's would not; **the phone close to the cam cover above 1, then
above 4**, the same distance, engine at about 1,800 rpm, for which end
is louder; **the stethoscope above each cylinder, hot** (`plan.md` 9);
and the capture's crank speed at the same moments, which shows one
cylinder's combustion and not a lifter's tick.

**Heard again 9/11 night, standing** (*owner*; `plan.md` 8c's reading
before the swap, coolant 78–95 °C, not filmed): **the valves' ticking at
idle with every load off**, quieter than during the clean; **not with the
A/C on**; less, then probably again, in the loads-off minutes after it.
`IdleHealth` 130–140 loads off against 90–100 with the A/C on the
display at the same time. **Added here at the owner's decision, not
reopened** (it was standing, not in normal driving). *Reasoned*: it
follows the idle's roughness, as the combustion reading above would
have it; a lifter's tick would hardly change with the A/C's few rpm.

### D12. S24 — the coolant reading dropping fast, and P0118 sporadic — closed 12/11/2026
**Closed at the owner's decision, 12/11, to be reopened if it comes
back**: **old engine oil standing round G62's pins**, from the earlier
leak at the back of the head (S10, D5), found and cleaned 11/11 late
night; the drive after it (12/11 night) stored no P0118, read 39–100.5
°C with no step and the plateau back where every capture has it, and
**the sample-to-sample dither of 11/11's warm stop** — in VCDS's 001 and
on the MFD's video — **was gone**: a clean fan cycle, 96–99 °C, with no
reversal. *Reasoned*: the film carried the noise, the 4–6 °C higher
plateau and P0118; the thermostat and the fan are not in it. **It comes
back as the dither** (a step up and back between two 001 samples, or the
MFD's CLT flicking by degrees from second to second) **before any
code** — that reopens it, in `open.md`. 001 stays in the logged drives
(`plan.md` 8f).
**The entry as it stood in `open.md`:**

*Added 11/11 night at the owner's decision.* **On the drive of 8k**
(8k, `idle-log.md` 11/11 night, 21:24–22:29) **the MFD's coolant rose to about 110 °C in
places and fell back fast — once from about 107 to 90 °C within a few
seconds** (*owner*), faster than an engine's coolant cools (*general*).
**The fault memory after it: 16502 / P0118, G62, signal too high,
sporadic** (22:29, `vcds/vcds-step8k-drive-faults-after.txt`; not there
at 21:23) — a signal too high on an NTC sensor is the open-circuit
end, the ECU seeing a very cold engine (*general*).

**What VCDS saw at the warm stop after it** (001, 22:37–22:43,
`vcds-step8k-warmstop-001-033-014.csv`, `…-001-036-014.csv`, about one
sample a second): **99–106.5 °C, rising and falling smoothly in steps
of 1.5 °C over cycles of about a minute**, no jump — the radiator
fan's cycle (S1, *The radiator fan's cycle*), not a dropout. **Against
every capture**: the MFD's coolant is 0x288 b1, the ECU's own reading
([`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md)); **over all 41 `_z1` fixtures it
never read above 102.8 °C**, and at warm stops it cycles between 92–97
and 100.5 (*an ad-hoc script, not kept*). **So 11/11 night read about
6 °C higher than any capture before** — the cycle at 99–106.5 in VCDS,
about 110 on the MFD — as well as dropping fast.

**Read** (*reasoned*): **two things**. The fast drops and P0118 fit **a
contact resistance in G62's circuit** — its connector, its wire or the
sensor: a series resistance on an NTC divider reads colder, and an open
one reads the coldest and stores P0118. The higher plateau is not
explained by it (a contact reads colder, not hotter): **the engine
running hotter** — the coolant's level, the thermostat or the fan — or
the sensor's own curve. *Superseded 12/11: the plateau went with the
oil (below).* *Not known*: whether this car's fan is switched
by the ECU from G62 or by its own switch in the radiator. **The
cluster has no coolant needle** (*owner*: a blue lamp below about
62 °C, a red one when too hot or, flashing, when the coolant is low);
**its own sender**, a separate circuit, reads on 0x420 b4
([`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md), question 10; 8.6–9.7 °C under the
ECU's on `47`, H21, *A second, on the bus*): a fault in G62's ECU
circuit alone steps their difference, which a capture reads.

**The owner's reading** (11/11 night): **perhaps all linked** — the
idle cell nearer zero takes less fuel away at idle, the mixture burns
better, the idle is calmer. *Reasoned*: it fits the second research's
"a mixture or dilution limit rather than a spark limit" (S1, *How the
weak strokes follow each other*), whichever moved the cell — the
canister or S23's second loop; it is read by setting 032's idle cell
against `IdleHealth` over the next drives (8f), and G62 adds its own
correction on top.

**What it touches**: the ECU corrects fuel, ignition and idle by G62,
so **a warm stop read while G62 reads wrongly is not a clean reading**;
and if the fan follows G62, a fan held on adds electrical load, which
calms the idle (S1, *load*). **8k's record warm stop (`IdleHealth`
25–40, everyday state, oil and coolant 100 °C) was read with that
open; 12/11's stop with G62 sound settled to 34–50 (below)**, so G62
made at most the last few points. Not in the fit tables (*The open hypotheses*).

**Tests**: *done 11/11 late night and 12/11*: the coolant's level,
cold (fine); G62's connector looked at, cold (the oil, below); 001 on
the next logged drive (12/11, below). **Left**: 001 on every logged
drive (`plan.md` 8f) — **the dither** (a step up and back between two
samples) is the early sign, before any code; **a capture on a drive
with the MFD out**, which reads 0x288 and 0x420 b4 far faster than
VCDS — a fault in G62's circuit is a step in their difference, a hotter
engine moves both. **Both codes cleared by the owner after the
session** (11/11 night, 032/055 read first); **on 12/11's drive
neither came back** (P0300 and P0303 did, S3).

**Found, 11/11 late night** (*owner*, the album 23:55–00:13): **the
coolant's level fine, as for weeks**; **old engine oil from the earlier
leak at the back of the head (S10) caked round G62's connector**, the
one place it stayed, and it softens and runs when warm (*owner*).
**Inside, on the sensor's own socket, a film of oil standing round the
pins** (23:55); on the harness side the four contacts bright and clean
but **a brown ring of oil round the purple seal and up the shroud**
(23:56, 23:59). No green, no loose terminal. **Cleaned** with a rag
and contact spray, both halves and the harness round it; the sensor
pulled from its housing to clean it (about 10 ml of coolant lost), its
O-ring whole and greased, back to its stop, the clip in, the connector
latched (00:11). **Read** (*reasoned*): oil between the pins is a leak
path across the NTC's divider that moves with heat — **it fits the
fast drops and P0118 better than a contact did**, which the photographs
do not show. *This added "the higher plateau it does not explain"
until 12/11*: a film is not one fault but a leak between whichever pins
it bridges — **across the sensor's own pair it lowers the resistance
the ECU reads, which an NTC reads as hotter; from a pin at a higher
potential into the signal it raises it, colder, up to P0118**
(*reasoned*; which of G62's four pins is which is not in this
repository). Both directions are open to oil round all four, so the
film can carry the plateau too — and the drive after took both away
(below).

**The first drive after the cleaning, 12/11 night** (001 over 52
minutes, `vcds/vcds-step8n-drive-032-036-001.csv`): **39–100.5 °C, no
step of 3 °C or more, the plateau back at 100.5** as in every capture;
**no P0118**; the sensor dry at 80 °C and after the motorway (*owner*).
**So the oil was it, and the 106.5 of 11/11 was G62 misreading, not a
hotter engine** (*reasoned*, one drive).

**The same sensor sample by sample, before and after** (12/11, a cloud
session; 001's coolant at VCDS's 0.9 s, *an ad-hoc script, not kept*).
**Before**, the warm stop of 11/11 (22:39–22:43,
`vcds-step8k-warmstop-001-036-014.csv`, 281 samples): 99–106.5 °C, **a
step of 1.5 °C in 86 of 280 intervals and 32 reversals** — the reading
**dithering a step up and back from one sample to the next** (100.5 102
100.5 …) on top of the fan's cycle; the stop before it
(`…-001-033-014.csv`, 62 samples) has 21 steps, 10 reversals and **two
steps of 3 °C**. **After**, the stop of 12/11 (01:52–02:00,
`vcds-step8n-stop-014-001-036.csv`, 516 samples): 94.5–99 °C, **24
steps and no reversal at all** — the fan's cycle, 96 → 97.5 → 99 and
back, each level held for tens of samples; the 52-minute drive before
it, 139 steps in 3,481 intervals. **The MFD at 22:33 on 11/11** (the
album, a 72 s video of the display at that stop, read once a second):
CLT 100–106, **flicking by 1–3 °C from one second to the next** (104
106 104 105 104 106), OilTemp a steady 100 — the same dither on 0x288,
where 0x288's step is 0.75 °C ([`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md)), so
it is the signal, not the rounding. **Read** (*reasoned*): before the
cleaning G62's reading was noisy at every sample and 4–6 °C high; after
it, quiet and on its old plateau. **The film did all three — the
noise, the plateau, P0118 — and nothing points at the thermostat or
the fan.** A fault still in the circuit would show the dither again
before any code. **The calm stop is not G62's**:
the stop near home on 12/11, the same place and as long, read 90–120
→ **34–50, mostly about 40** with G62 sound (*owner*) — the settling of
a long warm stop, as on `43` and 10/11 evening, not a fan held on.

*Re-read 12/11 (a cloud session, the owner's question)*: the last
paragraph's "the settling of a long warm stop, as on `43` and 10/11
evening" holds for the level alone — **the length and 014 were new**
(`open.md` S1, the warm stops' table, 12/11 night).

### D13. S23 — the new rear probe's signal falls to zero under load, P0137 — closed 12/11/2026
**Closed at the owner's decision, 12/11, to be reopened if P0137 or a
zero at idle or under load comes back**: **the new rear probe's own
fault**. The old rear probe, refitted on the same harness 12/11 after
midnight, read healthy on two drives — 12/11 night (0.575 V at a warm
idle, zero only on the overrun's fuel cut) and the captured drive of
12/11 (`49`; at the long stop 0.59–0.61 V sinking towards 0.2 V as the
old probes always did, never zero) — with **no P0137** and the fault
memory empty before, between and after. The new probe goes back to the
seller and a new one replaces it (`plan.md` 8e) — **superseded 24/11**:
the warranty claim was refused (no company registration number for a
professional fitting), and the same part was bought elsewhere the same
day, due by 29/11 (*the owner*); the harness's broken
terminal and the cracked wires found on 10/11 stay as found and are
mended in 8e with the new probe: both sockets on new VW terminals, the
cracked lengths cut away (*the owner*, 25/11; first written to wait
for 8q). **It comes back as P0137, or 036 at 0.000 V outside the
overrun** — that reopens it, in `open.md`.
**The entry as it stood in `open.md`:**

*Added 10/11 evening at the owner's request.* **On the relearn drive of
10/11** (`47`, `vcds/vcds-step8d-drive-014-032-036-2.csv`, 036 field 1 at
VCDS's ~1 s), the rear probe fitted that morning:

| 10/11 (local) | at idle | under load (the highest in each minute) |
|---|---|---|
| 16:26–16:50, on the road | 0.5–0.6 V at the stops | **0.67–0.76 V** at every high load; 0.00 on every overrun (the fuel cut) |
| 16:51–16:56 | 0.48–0.54 V, flat | 0.59–0.63 V |
| **16:57–17:22** | **sinking, 0.39 → 0.24 V** at every queue stop | **never above 0.44 V**, even at 75–97 % load |
| **17:23–17:28** | — | 0.00–0.41 V, means 0.02–0.12 |
| **17:29 to the stop's end** | **0.000 V**, then 0.03–0.14 at 17:37 | **0.000 V at 93 % load** |

036 field 2 read `neOK` 17:29–17:30, then `OK` again. **The fault memory
after the drive (17:33:27): 16521 / P0137, bank 1 sensor 2, signal too
low, sporadic**. At the stop (17:37, `vcds-step8d-end-probes-030-033-036.csv`):
**the front probe switching 0.06–0.73 V**, 033's correction within
±2.3 %, **the rear 0.03–0.14 V**; 030 111 / 111; **041 25.5 / 22.9 Ω**,
both heaters on. **The owner cleared P0137**; then **034, 046 and 037
under basic settings, all OK** (the album, 17:44–17:48), **037 reading
the rear probe at 0.535 V and 036 at 0.575 V, `OK`** (17:47:45,
17:48:46) — back to normal within minutes of a cooler idle; the fault
memory empty at 17:50 (`vcds-step8d-end-faults-after-cattests.txt`).
The owner will look under the car at the rear probe's lead once it is
cold (`plan.md` 8e).

**What it is** (*reasoned*; the probe's behaviour *general*): a
zirconia probe in the rich gas of full load reads 0.7 V and more, so
**0.000 V at 93 % load is not the gas** — the signal did not reach the
ECU whole: **the signal lead shorted to ground or to its own earth, the
connector, or the new probe failing**. **The ceiling falling from
16:57**, with the idle sinking, reads as the same fault beginning, not
as the mixture. That it came back at a cooler idle points at heat: **a
lead too close to the exhaust**, the new probe's lead tidied by the
owner that morning (`vehicle-history.md`), or the connector. **The old
rear probe's sinking (9/11 night) was a different shape**: it rose back
to 0.6 V at 1,500 rpm and was never zero under load (H11, *The reading
before the swap*). **The switch of 10/11 morning to the front's swing**
(11:54:45, swinging to 0.78 V) **was not this either** — it passed rich
gas.

**What moved with it** (10/11 night, *the owner's question*: anything
in VCDS or on the bus; every 036 sample of `47` against engine speed,
b7, throttle, 014's load, the fuel flow, coolant, oil, the A/C, the
brake, 032 and time, and 30 s idle windows against `IdleHealth` and
the dips; *ad-hoc scripts, not kept*):
- **The A/C lifts it at idle.** Switched on at 17:06:13, the rear probe
  went from 0.28–0.38 to **0.50–0.56 V within 15 s** and held there
  while the compressor ran (b7 23 → 30–50, the fuel 290 → 340–530
  µl/s); switched off at 17:09:39, it slid back over about a minute to
  0.30. Over the A/C-off idles of 16:57–17:22 it leant a little lower
  with a higher coolant (r −0.32), nothing with the fuel or b7. **On 9/11
  night the old rear probe did not rise with the A/C** (H11, *The
  reading before the swap*).
- **The collapse came with the second A/C stretch and the brisk end**:
  the A/C on at 17:22:42, the rear probe's mean 0.27 → 0.10 V in the next
  minute while the drive turned brisk (to 97 % load), 0.000 from 17:29.
- **Nothing with the idle**: over 14 idle windows of 30 s before 17:23
  the rear probe and `IdleHealth` or the dips show no relation worth the
  name (if anything rougher with the probe higher, the opposite of a
  lean idle's prediction).
- **Read** (*reasoned*): a leak from the signal to earth reads more as
  the probe's own resistance rises, and a zirconia probe's resistance
  rises as it cools; **more load means hotter gas at the rear probe**,
  so a leak would pull it down less with the A/C on — as seen — and
  most at a long idle, which is where it sank. A heat-sensitive leak that later
  became a short fits all three phases; so would, on a sound circuit, a
  converter that passes lean gas at idle and less of it under load —
  except that no gas reads 0.000 V at full load. H21 (*A shared
  earth*) and `plan.md` 8g read it.

**Found at the harness, 10/11 evening** (*owner*, the album
21:32–21:36; the probes' leads and connectors under the black cover he
had tucked them into that morning, the old ones having hung loose):
- **On the rear probe's harness side, a blue wire's insulation cracked
  right behind the connector, with a pale green crust on the copper
  showing through** (verdigris, *general*: copper corroding in damp) —
  strands starting to show; perhaps a red wire beside it too (*owner*:
  hard to tell).
- **The rear probe's connector: one pin bent a little, and the pins of
  different colours** — yellow, silvery and copper-coloured — which may
  be oxidation (*owner*); contact spray went in that morning.
- **The front probe's connector did not latch fully** when it was put
  back that morning (*owner*).
- **Which wires** (*owner*, the album 21:49–21:50): the probe's own
  half is numbered 1–4 with **white, white, grey, black**; **the
  cracked blue wire meets the outer white — a heater lead of the rear
  probe**, not its signal. **A second damaged place: a brown wire to the
  front probe, its insulation worn dark and cracked, meeting the front
  probe's grey** — by Bosch's usual colours black the signal, grey the
  signal earth, white the heater (*general*, not read off this probe's
  sheet). Both lie inside the black plastic box the leads are tucked
  into.
- **Read** (*reasoned*): a cracked, corroding wire next to others is
  where a damp leak to a neighbour or to earth would be. **The rear
  probe's heater lead** reaches S23 only through a leak into the
  signal beside it — a heater lead carries 12 V switched, so a damp
  path from it would push the signal up, not down, unless the leak is
  from the heater's earth side; *not known*. **The front probe's
  signal earth** is H21's own mechanism: a resistance or a leak there
  shifts the front reading, most at idle where the heater draws most —
  **the one candidate here for S19's idle cell surviving the swap**.
- **A broken terminal, suspected** (*owner*, 10/11 night; the album
  21:32:45 bears it out): in the rear probe's harness-side socket **one
  outer terminal shows four pieces in a cross where every other
  terminal, in both sockets, shows the two springs of a V** — as if both
  springs had split. A broken spring presses weakly on its pin: a
  contact whose resistance moves with heat and shaking (*general*).
  **It is the cavity that meets the probe's black wire** (*owner*,
  10/11 night) — **the rear probe's signal**, by Bosch's usual colours
  (*general*). The front socket latched fully on the second try
  (*owner*).
- **Read** (*reasoned*): **the likeliest cause of S23.** A weak, broken
  contact on the signal itself explains the reading moving with heat
  and shaking; and **0.000 V exactly** is what the signal reads when it
  is joined to its own earth — the next terminal carries the signal
  earth (the probe's grey), so a loose piece of a split spring touching
  it, or corrosion bridging them, would give it, where an open contact
  would leave the ECU reading its bias, about 0.44 V (*the bias*:
  `plan.md` 8g's evidence). Not proven until the terminal is out.
  **Doubted by the owner, 11/11**: the split looked too symmetrical, as
  if made so, though odd that one socket's terminal had it and the
  other's not; and whether the falling voltage itself can be trusted.
  *Reasoned*: P0137 stored says the ECU's own input saw it, so the low
  reading was real at the ECU, wherever it came from — the probe, the
  spray, the terminal or the wire. **Left open**: 8e postponed to the
  end, 8g dropped (*the owner*); the rear probe watched through 036 at
  VCDS sessions (`plan.md` 8f) — it has no direct hand in the mixture
  (SSP 175), and no probe code was stored before 10/11.
- **The terminals after** (the album 22:18): a turquoise tinge on the
  springs of several terminals in both sockets, not only the broken one
  — verdigris starting, as far as a photograph shows (*reasoned*);
  cleaning does not undo it, new terminals do.
- **The contact spray, a second mechanism** (the research of 11/11):
  **Bosch, Denso and Saab all forbid contact spray or grease on a
  probe's connector** — Bosch: *"ambient air is required for the
  operation of lambda sensors"* (*Lambda sensors* brochure); a probe of
  this kind takes its reference air in along its own lead, between the
  strands and the insulation, and a solvent drawn in with it lowers the
  probe's whole curve, a false lean (*trade press*; the patents call it
  a characteristic shift down). It went into this probe's connector
  that morning: **it fits the sinking phase** — the ceiling falling
  under load from 16:57, back after cooling and the basic settings'
  revs — **and not the exact 0.000 V at 93 % load**, which VW's own
  table reads as the signal joined to earth: the broken terminal
  spring. So both may have acted. Whether these two Bosch parts breathe
  through their connector or only at the probe's own grommet is not
  known from the sources; **the tape over the harness side is not
  expected to starve them** (fabric tape, not a seal) — the rule from now
  on: nothing sprayed or greased into either probe's connector, and the
  probe's own lead and connector never sealed airtight (`plan.md` 8e).
  A rear probe that sinks slowly on a hot drive without reaching zero
  would point at the spray or the air; a zero at the terminal.
- **Why on 10/11** (*owner*, 10/11 night): that morning he tucked the
  new probes' spare lead into the box with the harness, where the old
  probes' leads had hung outside — so the wires were pressed together
  there for the first time, the cracked ones included. *Reasoned*:
  pressure that closes a crack against a neighbour, warmed by the
  drive, fits a fault that appeared on the first long drive after it
  and went at a cooler idle; S19's idle cell, older than that, would
  need the front signal earth to have been poor before.
- **The harness runs up through the engine bay into the cabin to the
  ECU, with no earth point on the way** (*owner*, 10/11 late night): the
  probes' signal earths close inside the ECU, at its plug. The battery
  taken out again that night, so 032 relearns from zero on the
  repaired harness (`plan.md` 8f).
- **The first start after the tape** (11/11 00:05, a cold start after
  about six hours, idling only; `vcds/vcds-harness-taped-cold-030-033-036.csv`,
  the album 00:06 and 00:10): the front probe read lean (0.015–0.025 V)
  through the secondary air's first 100 s, then switched 0.08–0.78 V
  with its correction within −5.5 to +2.3 %; **the rear probe at 0.425–
  0.44 V while its heater warmed (`vyp.` to 135 s), then rising flat
  to 0.535–0.575 V by 160–220 s — the healthy shape — and from 222 s
  moving between 0.31 and 0.61 V with the front's swing**, never under
  0.3 V; 030 111 for the front, 010 / 110 for the rear (ready, its
  heater cycling, its regulation not yet on — it read 111 at the hot
  stop of 10/11). **No zero** — no sign of S23 cold. 032 0.0 / 0.0
  (reset), 055 −1.12 / 0.00 g/s at 830 rpm; `IdleHealth` **64** on
  the MFD at 1–2 minutes (*owner*: about 70 with the secondary air,
  rising after), `Misfires` 1. **Not an exception**: every captured cold start
  reads calmer in its first two minutes than after — 58–98 at 60–120 s,
  then 110–160 at 2–5 minutes (`18`–`44`, coolant 10–27 °C; *ad-hoc
  script, not kept*) — the window H11, *The idle without the lambda
  loop*, already describes. The rear probe joining the front's
  swing on a converter a few minutes from cold is what a store not yet
  working gives (*reasoned*); the hot drives decide S23.
- **Taped by the owner the same night**, everything he could see
  (`plan.md` 8e), so the drives after are a before-and-after test: S23
  coming back or not, and where 032 relearns (`plan.md` 8f). A front
  connector not latched would let the front probe's contacts move —
  for H21 at the front, and for nothing measured yet.

**Does the rear probe touch the mixture** (*the owner's question*, 10/11
night): **a little and slowly, yes** — this ECU runs a second loop on
it, which shifts where the front probe's loop sits (SSP 175, the
second loop; 037 field 3, ±1200 ms, `vcds.md`), within limits; and it
is what the converter's and its own diagnosis read, so it can set a
code and in time the lamp (P0137 was stored sporadic and lit nothing;
the lamp stayed out on the bus while the engine ran). **So 032's end
value on 10/11 is likely bent by S23** (*reasoned*): the idle cell
reached −6.3 % at 16:58, as the fault began, and came back to −3.9 %
over 17:10–17:24 while the rear probe lay low — the second loop asking
for fuel, the cell following; **−6.3 % is the cleaner reading of the
relearn**, −3.9 % not.

**What it touches**: **H11's mark 1 on 10/11** (the end value, above);
**H11's mark 2 from 16:57 on 10/11** (unreadable)
and **the warm stop at the end**, run with the ECU seeing a lean rear
probe — how far the rear loop moves the front's set point at idle on
this ECU is *not known* (*read in the code 18/12*: its proportional
part, up to some tens of controller updates of hold on the rich side —
tenths of a per cent of mixture at most; the integrator stands still
at the idle; `ecu/README.md`, *The rear loop and the bias*). **Not the idle**: the idle was as rough before
16:57, with the rear probe flat, as after (H11, *The relearn drive*).
**In the fit tables since H21** (the probes' wiring, added at the owner's
request the same evening): ✔ there, — everywhere else; the look under
the car and at the sockets settles it.

**Back, and steady, 11/11 night** (8k, `idle-log.md` 11/11 night; the first hot drive
since the tape): **P0137 stored before the drive** (21:17, sporadic,
from a drive since the clear of 10/11 17:50; `vcds/vcds-step8k-precold-faults-before.txt`),
cleared by the owner; **stored again on the drive and present at its
end** (22:29, 35-00, no "sporadic"; `vcds-step8k-drive-faults-after.txt`).
**At the warm stop after it, 036 read 0.000 V for all four minutes**
(22:39–22:43, oil and coolant about 100 °C, the everyday state; its
result `OK` and `neOK` by turns; `vcds-step8k-warmstop-001-036-014.csv`)
— **zero at idle too now**, where 10/11 had it only under load and
then at the stop's end. **The tape did not cure it**, and a warm
engine now holds it: the broken terminal, the wire or the part
(*reasoned*). **The new probe or the harness** — the old rear probe
back in for a drive tells them apart, if it is still to be had (the
owner thinks he threw it out); otherwise the signal wire's continuity
and its leak to earth, cold, from the probe's connector to the ECU's
pin while the lead is flexed (`plan.md` 8e). Not measured running: no
one under the car with the engine on, and the pins not probed (*the
owner*, 11/11). **What it bends**: 032's idle cell, by the second loop
(above) — 8k's idle cell is read with that in mind.

**Both rear probes measured cold, 12/11 just after midnight** (*owner*,
a multimeter on the probe's own four pins, out of the car): **the new
one 8.3 Ω across the two whites (the heater), every other pair and
every pin to the body open**; **the old one 9.2 Ω, the rest open**. So
**no short between the new probe's signal and its signal earth cold** —
not the 0.000 V by itself; a fault that opens only hot cannot be seen
this way. Both tips dark grey and dry (the album 00:29). **The old rear
probe refitted the same night**, to tell the part
from the harness: **zero again with the old probe → the harness**
(the broken terminal, the wire); **no zero → the new probe**, back to
the seller.

**The drive on the old rear probe, 12/11 night** (`vcds/vcds-step8n-drive-032-036-001.csv`,
52 minutes with a brisk motorway stretch, then a warm stop): **036 at
a warm idle a median 0.575 V** — the healthy level behind a converter,
not rich; **zero only in 48 short stretches, the longest 31 s, every one
at 1,100–5,300 rpm** — the overrun's fuel cut; **never at idle or under
load, and no P0137**. **So the new rear probe was the fault**, not the
harness (*the owner's decision*: it goes back to the seller and a new
one replaces it). The broken terminal and the cracked wires stay as
found (`plan.md` 8e). **At long warm stops the old probe sinks**
(`vcds-step8n-stop-014-001-036.csv`; 12/11's `vcds-step6w-stop-014-032-036.csv`;
read 12/11): at 12/11 night's stop a median 0.14 V (0.085–0.65); at
the captured stop of 12/11 0.59–0.61 V for eight minutes with short
drops to 0.09–0.1 V, the drops growing, a median 0.19 V from 11:31 —
**the sinking at idle the old probes showed on 9/11 night** (H11, *The
reading before the swap*), never at zero and no P0137.

### D14. S21 — P0440 stored and the engine lamp lit, the evaporative system — closed 15/11/2026

**Closed at the owner's decision, 15/11, to be reopened if P0440 comes
back or the tank lets out a strong overpressure at the filler cap on a
hot day**: **the canister had been bypassed** by an earlier owner, the
tank's line joined straight to N80's (found 11/11, below), so the tank
was sealed whenever N80 was shut — the summer overpressure — and the
ECU's flow check found too little answer when it opened N80 in winter —
P0440, 1/2018 and 6/11. **Repaired**: the canister plumbed back 11/11
(sound, it passes everywhere), the old N80 replaced 14/11 (Bosch
`0 280 142 353`, `vehicle-history.md`). **Since**: no P0440 on any
reading from 6/11 to 15/11; basic setting 070 `TEV OK` on 14/11 (the
valve to 23.4 %, the lambda controller −7.8 %, 0.24 g/s); **the ECU ran
the check itself on 15/11 and passed it** (`TEV OK`, +7.8 %, 0.08 g/s;
`evidence.md` S1, *The second drive on the new N80*); no hiss at the cap
at a warm stop on 15/11 (one cool day). ⚠ The summer overpressure has
not met a summer since the repair. What the trims made of the purge
path (the idle cell, the part-load cell) stays with S19 and H16 in
`open.md`. The entry as it stood in `open.md` until the close:

*Added 6/11 at the owner's request.* **On the drive home of 6/11 the
engine lamp came on, steady**, the first time in years; oil at 90 °C,
the idle "relatively OK" (*owner*). **The fault memory read that
evening** (`photos/vcds-faults-2026-11-06.jpg`): one code, **16824 /
P0440, evaporative emission system, 35-10, malfunction, sporadic**. 032
and 055 were read before the owner cleared it by hand
(`photos/vcds-adaptations-2026-11-06.jpg`; S19). **The same code as
1/2018** (`vehicle-history.md`, *Fault memory*), never repaired and not
stored on any reading since, until now.

**What was ruled out at once** (*owner*, 6/11): **no fill on 5/11 or
6/11**, so not a filler cap left loose after a fill; **the hoses around
N80 not touched** in 5/11's work at the injector connectors and the
gasket's edge (`idle-log.md`).

**What sets it is not known.** These files hold no description of how
this ECU checks the system; block 070 opens N80 and reads the lambda
(`refuted.md` A6), but whether the ECU runs a check of its own while
driving, and what fails it, is not in `vcds.md`. The fault memory as VCDS reads it
shows no freeze frame (S19; the ECU keeps one for a generic reader's mode
02, read in its code 27/12/2026 — `vcds.md`), so when in the drive it was stored is known only
by the lamp. **A steady lamp** is the ECU flagging an emissions fault,
not the flashing misfire lamp of the standing items (*general*);
**sporadic** says the fault was not present when it was read (*general*,
VCDS's status). The ordinary causes of P0440 are N80 sticking or not
sealing, a cracked or loose hose, the canister, and the filler cap
(*general*).

**Read with H16** (*reasoned*): N80 passed "really little" air at rest
on 25/10, and P0440 of 2018 was already that hypothesis's history; the
code back is the first sign of the evaporative system that is a fault
code and not an inference from the trims. **Not the idle**: the same
drive, at a warm stop, read `IdleHealth` **73**, `Misfires` **6**,
MisfAvg **8.6** (S1; the A/C off, the blower on 1), in the range of the
days before. **Read by what follows**: the code back after the clearing
says a standing fault, not back says a one-off; the fault memory is read
on 9/11 anyway (`plan.md` 8). **Read 9/11 at every phase: no P0440**,
only the cut's codes (`vcds/vcds-step8-faults.txt`).

**Read 11/11, with P0172 and every recent code** (*the owner's
question*: one cause, or only the car driven more? the research of
11/11; scripts not kept). **Of eleven codes since August three came by
themselves** — P0303 (18/10), P0172 (23–24/10), P0440 (6/11); P0411 and
P0137 follow found faults (the torn secondary-air hose, the rear
probe's harness), the rest were provoked (cuts, a hose pulled, the
stick on the pedal). **The car is driven far more**: about 75 km a day
since 23/10 against 2–14 km a day in every year since 2018; the one
period like it, 9/2017–2/2018 (about 68 km a day), holds the first
P0440. *Reasoned*: the purge check runs at every warm idle, so a system
near its threshold shows a sporadic code more often the more the car is
driven — **it explains P0440 coming back well, P0172 less** (5/2019 came
in a year of little use). **How the check works** (VW's manual for the
2.0 in the Golf IV; Bosch patents US5243853, US5604305): with no leak
detection pump it is a flow check — at a warm idle without load N80 is
opened and the lambda correction and the idle air watched; too little
answer is the fault, and a load on the idle weakens the answer. **One
part fits both codes**: VW's fault table for this engine names N80
under 16556 and 16824 alike, and a valve that leaks a little while
closed would feed vapour the idle trim takes up (rich) and leave
little to answer when opened (P0440) (*reasoned*). **Against or not
shown**: the canister cut off on 25/10 left the idle cell as it was
(*the tank's line, in truth: the canister was found bypassed 11/11*)
(cold only); out of the car N80 hardly passed air — by mouth, about 0.1–
0.19 bar at most against 0.6–0.7 bar of vacuum across it at idle, so
weak; P0440 not back on 9/11; and neither explains the positive
part-load cell. **Separate causes fit as well**: P0172 from the
regulator's cracked vacuum hose found in its window, P0440 from N80, its
line or the canister's vent. **The car's own data**: no step in 032 at
any fill (none larger than one VCDS step); live 001 at a warm idle
−1.6 to +0.6 % in every session; the warm idle's fuel flow on 0x480 no
different with the tank full or low beyond about 3 %; both codes of 2026
in the bottom third of a tank (two cases). **The one odd record is 24/10
night** (`41`, P0172 still stored, its adaptation in force): +20.5 %
while warming, against −2.6 to +6.2 % in nine other cold sessions — the
stored cell was taking away fuel the engine no longer needed, so
P0172's rich source was passing and gone at a cold idle, when nothing
is purged. The test left is `plan.md` 8a's: 032 before and after the
new one (the old valve under the gauge declined 11/11, *the owner*) —
**14/11, the first drive: −9.4 / +7.8 % before, −8.6 / +7.8 % after;
15/11, the gentle second: −9.4 / +5.5 %** — the idle cell not moved
by the valve (H16, *What decides it*).
⚠ 0x288 b2 bit 5 (*not looked into* in [`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md))
is set in the captures with the lamp lit and clear in `41` with P0172
stored — perhaps the ECU's lamp request; not decoded, nothing rests on
it.
**The canister itself** (*the owner's question*, 11/11; *reasoned*,
*general*): never replaced, so its charcoal is the original. A canister
that holds less with age gives less to purge, so the ECU's check sees
a smaller answer when it opens N80 — **P0440 without a faulty valve**,
likelier in the cold when the tank gives little vapour (both P0440s,
1/2018 and 6/11, came in winter) — **but it would not give P0172**,
which a canister flooded with liquid would (rich purge, and granules
into N80). Its signs: a fuel smell near it when the tank is warm,
granules rattling or in its hoses (none on 6/11, `idle-log.md`), a
crack, a vent blocked by dirt or a stone. Looked at and blown through before N80 is changed
(`plan.md` 8j, 11/11); replaced only if P0440 comes back with the new valve.
**The cap opened at a warm stop in November: no hiss** (*owner*,
15/11, at `52`'s stop, at about 11:23; the tank near full after
14/11's fill, about 10–13 °C outside by the intake air on the road;
if it was at about 11:23 the ECU was purging, the valve 20 % open —
S1, *The second drive on the new N80*). One cool day with the purge
running; `plan.md` 8m's hot day is still the check. **Not a symptom**
(*the owner's decision*, 15/11).

**The tank under pressure at the filler cap** (*owner*, 11/11, from
past summers): in summer, a hot one above all, **every time the fuel
filler cap is opened the tank lets out an overpressure, clearly more
than a faint psst** — pressure, not a vacuum; whether his other cars
do it he is not sure. *General*: a sealed tank that breathes only
through the canister builds some pressure in heat, and a short puff is
common; whether this car has a valve that holds a pressure on purpose
is not in these files. *Reasoned*: a strong one says the tank's path
to the canister passes vapour too slowly — the valve at the tank or
the filler neck, or the line kinked or blocked — so the canister gets
less to purge and the ECU's check a smaller answer (fits P0440);
against, both P0440s came in winter, when there is little vapour
anyway, and it would not give P0172. A vacuum would have named the
canister's vent; it is not that. Not N80 (H16), which sits after the
canister. Heard with the old cap; the new one (about early 10/2026) has
not met a summer. Tested in `plan.md` 8j: the tank's line off at the
canister before the cap is opened, and how it takes air.
*Explained the same evening by the finding below.*

**11/11 evening: the canister is not in the circuit** (*owner*, at the
car, the right rear wheel arch, the liner off; the album, 17:02–17:27).
**The line from the tank is joined straight to the line to N80**: the
thick cream hose from the valve at the top of the filler neck (white
body, black rubber top, *owner*) goes into a black rubber elbow, held by
a worm clamp, and on into the thin cream line printed `1C0 201 …` that
runs forward to the engine; **the canister's port on top stands open,
nothing on it**, a small hole beside it (the album, 17:18:22). The owner
sees only two ports on it. **When and by whom not known** — not done in
his time by his own account, so an earlier owner's, perhaps when the
tank was replaced (`vehicle-history.md`; *reasoned*), perhaps for a
leaking canister, as the fuel filter was once only taped (*owner*).
Dried white runs down the canister's side; what they are, not known.
Its number, read off it out of the car: **`1HM 201 801 B`** on its end,
the housing `171 201 813` (the album, 18:06–18:23); no longer sold
under that number by the owner's search. **Out of the car** (*owner*,
the borescope): nothing rattles; inside the ports a plastic grid and
spring plate, whole and dry to the eye. **Sound**: the line across its
top is **a seam from manufacture**, not a crack — two halves joined,
as the owner reads it off the part (a parting line or a weld) — cleaned and
photographed close (the album, 18:55), it runs straight on along both
ports and through the moulding's gate mark; and **with both top ports
closed nothing passes when blown in at the vent** (*owner*). Both ports
whole, the small one a barbed nipple. *For about an hour this said "its
top is cracked across, the small port broken short", from an end-on
photograph; the owner doubted it and the close-ups settled it.*
**What it means** (*reasoned*, from how
the system works, *general*): the tank's vapour reaches N80 **with no
charcoal and no opening to the air** between. So **the tank is sealed
whenever N80 is closed** — the summer overpressure at the cap above —
and **each time N80 opens, the intake draws raw tank vapour**, rich
when the fuel is warm and hardly anything when it is cold, instead of
air drawn through the charcoal. That fits **P0440 in winter** (both
of them: the check opens N80 and little answers), and it **takes back
"it would not give P0172"** above: in warm weather each purge is
straight vapour the trim has to take away. The negative idle cell
(S19) is a candidate for it only warm — 25/10's test, which closed the
line at N80, was cold (H16, *corrected*). **The test is the repair**:
the canister plumbed back (`plan.md` 8j), then 032 and item 6's warm
stops against the readings before.
**The same evening, the parts around it** (*owner*): the line to the
engine free (passes with N80 off it; with N80 on, nothing — the valve
seals closed, as on 6/11). **The valve at the top of the filler neck,
VW `1C0 201 756`** (the album, 17:45:43): **by mouth nothing passes
either way unless it is moved**. What it is, is not in these files; a
valve there is commonly a gravity or roll-over valve, open upright and
closing when tilted or flooded (*general*) — held in the hand it may
simply have been tilted. **If it is closed upright**, it seals the tank
on its own and starves the purge whatever the canister: the summer
overpressure and P0440 both, a second time over (*reasoned*). Its test:
blown through held exactly as fitted (`plan.md` 8j). **Done 11/11
evening** (*owner*; the number read clear, the album 18:31:11): **held as it
sits on the car it passes; upside down nothing passes either way unless
it is shaken** (*owner*). A gravity or roll-over valve, working: closed
when inverted or flooded, so that liquid fuel cannot reach the canister
(its neighbours in VW's numbering, `… 201 751`/`752`, are sold as
gravity valves, *general*). **Not the cause**: the summer overpressure is
the bypass alone. *This said "stuck" for a quarter of an hour: the first
test had held it upside down.* **The canister blown through** (*owner*,
11/11): in at either top port, out at the other; with that one closed,
out at the vent at the bottom, a little harder — **it passes everywhere**.
Why it was bypassed is not known: the canister shows no fault; the
owner's guesses — at the same time as the leaking fuel filter was
taped, or a cracked rubber piece at one port joined straight across
rather than replaced (11/11) — cannot be checked.

**The first drive on the canister, 11/11 night** (8k, `idle-log.md` 11/11 night; 032
logged over 65 minutes, `vcds/vcds-step8k-*`): 032 read **−7.0 /
+7.0 %** before it (21:17, the bypass's last value), was reset by the
clear of P0137, and **relearnt from zero to −3.9 / +2.3 % by the end
of the drive, −3.1 / +2.3 after the long warm stop** (22:49;
`vcds-step8k-end-adaptations-032-055.csv`) — against **−6.3 / +6.3
within 37 minutes and −3.9 / +7.0 at the end** on 10/11's relearn,
with the bypass. **Read** (*reasoned*): **the part-load cell is the
reading** — it learnt +3.9 early, touched +6.3 once, and sat at +2.3
for the last half hour, where it held +6.3 to +7.0 with the bypass;
part load is where the purge flows, and S23's second loop (S23, *Does
the rear probe touch the mixture*) would push it up, not down. **The
idle cell is not clean**: P0137 stored on this drive and the rear
probe at zero at the stop after it (036 was not logged on the road),
which pulls the idle cell towards zero as on 10/11. **The second
drive, 12/11 night, on the old rear probe** (healthy, no P0137;
`vcds/vcds-step8n-*`), relearnt from zero again to **−5.5 / +2.3 %**:
**the part-load cell +2.3 on both drives — the canister's**; the idle
cell back near the bypass's −6 to −7, **so the idle side was S23's and
the canister did not move it**.
**The third and fourth drives, 12/11** (032 reset by the clear after
the second): a 40-minute MFD drive that morning, then the captured
brisk drive (`49`, `vcds/vcds-step6w-*`): **−14.8 / +2.3 % after the
first, −7.0 / +8.6 after the second**, 055 −0.84 → −0.98 g/s, no code.
**The part-load cell is not the canister's after all**: +2.3 on three
drives, +8.6 after the fourth, with its five full-throttle pulls
(*reasoned*: the cell learns where the
drive spends its part load, and a purge gas that changes with how hot
and how full the canister is moves it with the drive; H16, *Read 12/11,
the captured stop*). The owner's reading: the canister emptied by the
brisk drive (*owner*, 12/11; *reasoned*, not measured).

### D15. S16 — a tick in neutral, cold, with the clutch pedal up — closed 2/12/2026

**Closed at the owner's decision, 2/12**: never pursued since 12/10, and
shown not to touch the idle (the idle graded the same with the pedal up
and down, D27 (S30), H12 until 2/12). **Heard again and taken further → it
reopens.** The entry as it stood in `open.md`:

*Owner*, 12/10: a regular tick at a cold idle in neutral, **gone with the
pedal down** — the gearbox side. **Not pursued** (*owner's decision*): the
idle graded the same pedal up and down (H12). Out of the fit tables.
*Reasoned* (6/11): gearbox rattle in neutral is excited by the crank's
unevenness at idle, so the tick could be S1 heard through the gearbox.

### D16. S25 — the supply sags at idle under load, the MFD down to 12.1 V — closed 8/12/2026

**Closed at the owner's decision, 8/12**, after the new alternator
(fitted at Step 1, 8/12). **What was seen** (*owner*, 27/11): on the
MFD at idle with more consumers on, sometimes only 12.1 V.
**The readings that close it** (a multimeter on the battery's posts,
warm idle, *owner*; `63`): with the headlights, the rear window heater
and the blower **13.56 V** (26/9, the old alternator: 12.72); with every
consumer at its maximum, the A/C and both seat heaters included,
**12.78 V** — **as before**: the same full state on 7/12 read 12.5 on
the MFD, which was calibrated against the battery on 15/11 but reads
0.3–0.4 V under it under a heavy load (11.7 against 12.12 with main
beam, 15/11; 12.4 against 12.68, 27/11), so about 12.8–12.9 V at the
battery (*reasoned*; *the owner's remark*, 8/12 evening), and 27/11's
every load but the A/C 12.68 V; VCDS 004 under that load **11.83–12.39 V**, as 7/12's 12.18
— so with everything on the ECU's own supply at idle is where it was,
and the MFD would still read about 12.1–12.7 (0.3 V over 004, 27/11,
7/12). The new machine charges at idle under the usual loads where the
old did not; that it does not keep up with everything on at idle speed
was read as possibly this alternator size's normal (*reasoned*, 27/11).
**What stays open elsewhere:** 004's gap of about 0.5 V under the
battery with every consumer on — H22 and `lambda-adaptation.md` M3, the
earth by the ECU (`plan.md` Step 2) and the supply branch (8af). Its
column in the fit tables (✔ for H22, ~ for H4) went with it. The full
entry, every reading since 26/9: canfuel's [`dd9fb38:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/dd9fb38/docs/engine-health/open.md),
the heading *S25*. **Seen again with the usual loads → it reopens.**
**Since** (*owner*, 11/12 evening): **14.5 V on the MFD** at a warm
idle after the drive home with every consumer off — never seen on the
display before; within a regulator's usual 14.0–14.8 V, which a cold
battery pushes up (*general*). Not a symptom (the owner).

### D17. S26 — a loud squeal from the engine bay now and then, the accessory drive — closed 10/12/2026 (reopened 11/12/2026, D25 (S26))

**Reopened 11/12** at the owner's decision: heard again at a warm idle
after a short drive, three days after Step 1. The entry below is as it
stood at its closing.

**Closed at the owner's decision, 10/12**, after Step 1 (8/12: the
ribbed belt, the alternator, the water pump and the timing belt's
tensioner and idler renewed). **What was heard** (*owner*, 28/11): from
time to time a loud squeal from the engine bay, "as if something with
dragging bearings had started turning", standing and driving, often
after the A/C was switched on but not only then. **Recorded once**
(1/12, from the cabin, warm idle): a pure tone at about 600 Hz with its
harmonics, its pitch not following the engine, stopping within a
quarter of a second — read as the ribbed belt slipping by stick-slip,
not a bearing (*reasoned*). **What closes it** (*owner*): not heard on
the drive after Step 1 (`63`–`64`, the A/C on once), nor on the two
drives of 9/12, nor on Step 2's captured drive (`66`, 10/12) — the
squeal heard before is gone. **Which part it was is not known**: the
owner allows the pump or the alternator itself as well as the belt; all
three were renewed together. It stood outside the fit tables (no
hypothesis here is of the belt or its pulleys), so no column goes. The
full entry: canfuel's [`2754a61:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/2754a61/docs/engine-health/open.md), the heading
*S26*. **Heard again → it reopens**, and then the compressor, the
steering pump and the ribbed belt's tensioner are what is left.

### D18. S12 — the drive's unevenness: the speed wandering at a held pedal, a hopping at a light pedal — closed 17/12/2026 (reopened 18/12/2026 as the hesitation after an upshift, S32 since 23/12, and 22/12/2026 as the jerking at a light pedal, closed again 23/12, D19; the wandering stays closed)
**Reopened 22/12 at the owner's word, the jerking at a light pedal**:
"maybe we closed it, but it still happens" — on the reading of the
ECU's closed-throttle flag, which chatters at a light held pedal and
steps the spark 11–13° with each turn (D19). The speed
wandering at a held pedal stays closed here.

**Reopened 18/12 at the owner's decision**: the hesitation after an
upshift with the pedal floored again still happens now and then, less
often; the hopping and the wandering stay closed here. What follows
stays as it was.

**Closed at the owner's word, 17/12 evening**, after `wot3`: since the
throttle model was fitted (`fuel134-adv8-swing6-throttle`, written 16/12)
it no longer happens to him — "maybe placebo". Not measured either way:
nothing on the bus was read for it after the fit; the reading that put it
on the new throttle body's idle switch and the ECU's load at a light pedal
is below, as it stood. The jerk at a crawl, the driveline's play, left it
for S30 on 2/12 and stays open, not pursued (*the owner*). Its column
left every hypothesis's fit table the same day; the ranking, re-read
without it, unchanged — it was a mark for H8 (✔), H0, H22 and H23 (~),
none of which it ranked.

**Read on the bus after closing** (17/12 evening, *the owner's* question;
a scratch scan of `60`–`87`, each capture alone; gears by km/h per 1,000
rpm; the closed-throttle rest at 0x280 b5 35 on every capture). Three
drives on the fitted model (`85`–`87`) against twenty-four before
(`60`–`84`, the same throttle body):

| | before: median (range) | `85` / `86` / `87` |
|---|---|---|
| 0.4-s windows in 2nd at 8–35 km/h holding an idle-switch flick | 20 % (12–34) | 15 / 10.5 / 17 |
| the engine speed about its 0.4-s trend in those windows, rpm rms | 8.8 (7.2–12.6) | 7.3 / 6.6 / 8.8 |
| the same without a flick | 5.8 (4.8–8.2) | 5.9 / 5.8 / 5.4 |
| flick over none | 1.5 (1.18–2.46) | 1.24 / 1.14 / 1.63 |
| a light, steady pedal (b5 36–75 held within 4 counts for 2 s, 3rd–5th, 1,400–2,600 rpm), rpm rms about the 0.4-s trend | 3.98 (3.39–4.79) | 3.20 / 3.94 / 3.42 |
| b7 at the flick, open less rest, median | −1.4 (−2.3 to −0.2) | +0.3 / 0.0 / −0.9 |

**The direction he feels, the size not shown**: the flicks fewer and the
engine swinging less with them on two of the three, the light pedal's
scatter at or under the bottom of the range on two, the torque step at the
flick smaller on all three — every figure inside the range of the drives
before, and each drive's driving decides how often it crawls in 2nd. The
wandering at a held pedal (4-s windows, the pedal within 2 counts, over 30
km/h) reads nothing: too few windows a drive and as many high as low.
*Reasoned*: the flick's step is the load the ECU reckons at the reopening,
which the fit made the air the engine takes (S12 above, *Since the image of
16/12*) — a smaller step is what the fit would give; three drives do not
make it a measurement, and the symptom stays closed on his word.

**The hesitation after an upshift, read on the bus** (18/12, *the
owner's* question: whether the large retards `knockbus.py` reads as the
throttle opens are the engine "not wanting to go for a second or two"
after a gear change with the pedal floored again — and that it came
**in the higher gears too, 4th and 5th, where the car never spins a
wheel** and the traction control, `idle-log.md`'s reading of one event
on 21/10 (`40`), cannot be it (*his word*, 18/12; this said "at high
revs too" until he put it right the same day). A scan of every `_z1`
capture, each alone, kept the same day as `tools/tipinscan.py`). A reopening: 0x280's throttle byte under 80
within the four seconds before, then 205 or over for 2.3 s on end —
**413 of them**.
- **Not the traction control**: its request (0x1A0 b0 bit 0) stands in
  **3 of the 413** — `40` at 3,575.6 s, `67` at 1,608.5 s, `82` at
  2,446.4 s — each in 2nd gear after a 1→2 change: 3 of the 123 in
  2nd, **none of the 148 in 3rd, none of the 142 in 4th and 5th**. *The
  owner is right*: in the higher gears it was never that.
- **Not the knock control**: b4 − b1 over the first second after the
  reopening has a median of 0.6 bit, and the 68 reopenings where it
  averages four bits or more gain speed as the other 329 do (the first
  second's km/h over the second second's 0.96 against 0.95; in 3rd to
  5th from 4,000 rpm 0.89 against 0.91, 42 and 108 of them). The large
  retard as the plate opens is real — one cylinder's, D21, *The
  pulls 020 never rode* — and costs that cylinder's share only.
- **What shows: the ECU's own torque comes back slowly** (what holds it
  was read on 23/12: the load's cap, up to a second old after a lift at
  high revs; D20, *What holds it*). 0x280's b7 —
  and b1 and b4 with it, so the load, not the spark — against its own
  level 1.5–2.5 s after the plate is open: the time until it holds 95 %
  of that level for five frames, and the share of the first second's
  torque under it. In 3rd to 5th from 4,000 rpm, no traction request:

  | | reopenings (drives) | to 95 %, median | 0.5 s or more | 0.75 s or more | the longest | 15 % or more of the first second missing | the most |
  |---|---|---|---|---|---|---|---|
  | the remap (`19`–`40`, to 21/10) | 16 (8) | 0.29 s | 3 | 0 | 0.64 s | 2 | 19 % |
  | the original and the images on its throttle model (`42`–`84`, 3/11–16/12) | 114 (29) | 0.31 s | **33** | **14** | **1.18 s** (`66`, 1,194.6 s) | **29** | 30 % (`62`, 1,372.8 s) |
  | the fitted throttle model (`85`–`88`) | 33 (4) | **0.04 s** | 2 | 0 | 0.66 s | **0** | 14 % |

  The fit against everything before on the original: z 3.4 on the time
  and 4.7 on the share missing (a rank test); the remap against the
  original, no difference (z −0.2 and 0.6). Each of the fit's four
  drives the same way: 13, 7, 7 and 6 reopenings, half a second or
  more in 1, 0, 1 and 0. In every gear and at every speed: 15 % or more
  missing in 35 of 345 before the fit, in none of 65 since.
- **In 4th and 5th alone — where he feels it** (18/12): before the fit
  113 reopenings, **half a second or more in 28, 0.75 s or more in 13,
  15 % or more of the first second missing in 22** — every one of them
  with the engine at 4,000 rpm or over in the new gear (22 of 61 in
  4th, 6 of 19 in 5th; 8 of 50 in 3rd), **none of the 33 below 4,000
  rpm**: it follows an upshift taken from high revs. The four longest
  on file are all there: `66` 1.18 s, `65` 1.10 s and `62` 1.08 s in
  4th, `53` 1.04 s in 5th. Since the fit 29 reopenings in 4th and 5th:
  one of half a second or more (0.66 s, in 5th), none with 15 %
  missing.
- **And the car does not pull while it is low**: the first second's
  gain in km/h over the second second's is 0.96 (quartiles 0.86–1.02)
  with under 5 % missing (66 reopenings), 0.89 at 5–15 % (54), **0.80
  (0.39–0.87) at 15 % and over (30)**. `55` at 1,290.2 s, 3rd → 4th
  at about 6,200 rpm and 125 km/h: b7 114–116 through the first half
  second, 138, then 172 from 0.75 s on, the speed standing at 125 km/h
  for 0.6 s; `60` at 1,208.0 s, the same change: 100, 102, 134, then
  151 from 0.5 s, the speed standing for 0.4 s. The clutch is home
  from the first frame on both (26.4 km/h a 1,000 rpm).
- **How long**: of the 33 slow ones 26 took 0.5–0.9 s and seven
  0.9–1.2 s, the longest on file — "about a second or two" in the seat
  (*owner*).
- *Reasoned*: the plate is at its stop from the first frame, so the lag
  is not in the pedal, the cable or the plate — it is the load the ECU
  reckons after a reopening, which fuel and spark are both read from,
  running behind the air for up to a second; the fit made that load
  the air the engine takes (below, *Since the image of 16/12*). Which
  part of the old model lagged is not read in the code. **So what he
  felt on `85` is measured, on four drives** — and he still feels it
  now and then (18/12): S12 reopened in this form, S32 from 23/12, closed
  24/12 (D20).

*Condensed 2/12/2026 at the owner's request; the full text, S20's
included, is in canfuel's [`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md), this
heading. One symptom since 25/11* (*the owner's decision*: S20, the speed
wandering, joined it; each hypothesis kept the stronger of its two
marks, the ranking unchanged). **The jerk at a crawl left it for S30 on
2/12** (*the owner's decision*: the driveline's play); S12's marks
re-read on it and kept, the hopping and the wandering carrying them.

**Since the image of 16/12** (*owner*, 17/12, `85`, the first drive
on the lambda loop's smaller swing and the fitted throttle model;
recorded here at his word, 17/12 evening): **the tip-in cleaner, and
the hesitation after an upshift with the pedal floored again gone**.
*Felt*, one drive; nothing on the bus had been read for it then —
**read 18/12** (*The hesitation after an upshift, read on the bus*,
above). *Reasoned*: the
load is no longer clipped at the cap as the throttle reopens — on
`85` the load field touched its top only in the first sample after
each reopening, where before the fit it stood there through the pull
— so the fuel after a gearchange is reckoned on the air the engine
takes (C46, *The pulls after the fit*). The hopping and the wandering
were not named in it: *not known* whether they changed; the display's
days on the next image say.

**The hopping at a light pedal** (*owner*, 25/11): a small hopping at a
light, steady pedal, like a bad lambda probe but milder. **Off idle the
stroke-to-stroke scatter is largest at a light pedal and the same on all
four** (*Off idle*, F) — the common part, not 3 — and **the same after
the probes' sockets were renewed** (`55`, `refuted.md` C31). At the
owner's "teď" on 26/11 (21–25 km/h, 1,615–1,960 rpm) **the pedal sat at
its rest 80 % of the time, touching 49–57 about once a second**, no 014
rise, no cylinder of its own: the edge where the ECU passes between its
closed-throttle control and part load (*reasoned*). **What would tell**:
the hopping with the pedal held clearly off its rest, with "teď".

**The edge is the throttle body's idle switch, and the engine swings
with it** (*measured*, 3/12; ad-hoc scans over `tools/torquesim.py`'s
`load()`, every `_z1` capture). **The owner, 2–3/12 night** (the
display's video, 00:09): at a crawl he feels the car jerking at the
moments the display's pedal flicks 0–6 % — the flick firmware 2.0
smooths on the display ([`docs/firmware/frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md), *The pedal*); the
engine still gets it.
- **A switch, not the plate**: 0x280 b5 never takes a value between
  its rest and the first step — 35, then 45 and up on the new throttle
  body; 38, then 44 and up on the original (`17`, `19`, `24`). The ECU
  holds the rest value while the idle switch is closed (*general*: this
  throttle body carries one; not from a datasheet). **The new throttle
  body (2/10) is new with its switch, and its switch clicks audibly;
  the original's never clicked** (*owner*, 3/12: he took it as worn).
- **At a crawl it flicks in a rhythm, and the engine swings with it**:
  runs of four or more flicks 0.3–0.5 s apart, mostly in 2nd, on every
  capture with driving since 25; b7 swings 5–8 Nm and engine speed tens
  of rpm in step (`50` at 14 km/h: b5 35 ↔ 55 every 0.39 s, b7 31 ↔ 39,
  1,926 ↔ 1,951 rpm). **The engine's speed about its trend over 0.4 s in
  2nd is 1.3–1.8 times as unsteady while the switch flicks** (rms 9.0
  against 5.6 on `47`, 10.0 / 5.6 on `50`, 8.5 / 6.0 on `55`, 10.2 / 8.0
  on `62`) — a loop through the driver's foot: the torque step moves the
  car, the foot moves on the pedal, the switch flips again (*reasoned*).
- **The new throttle body flicks far more often**: 11–20 % of 0.4-s
  windows in 2nd at 8–35 km/h since 2/10, 0–0.5 % on the original's
  three captures with driving — three drives with little 2nd gear (46,
  277, 109 s), so a lead, not a measurement. The new switch opens 10 raw
  counts above rest where the original opened 6; the cable was taken up
  1–2/10 and slackened 27/10 (`vehicle-history.md`).
- **Not a fuel cut** (*measured*, 3/12, `50` at 841–843 s): the
  injection time (0x288 b6) holds at 43–45 through every flick; only b7
  swings. The forums' form — a switch stuck closed above the overrun
  cut's engine speed, the fuel cut on and off (*general*, VW forums of
  older cable-throttle engines, no AQY source found) — is not what this
  car does. What the ECU changes at the flick (the advance, most likely,
  *reasoned*) is not on the bus; 003 logged at a crawl would show it.
- **No test** (*the owner's decision*, 3/12: he lives with it; the
  switch's flicking is not the idle's).

**The speed wandering at a held pedal** (S20 until 25/11): hard to hold
the speed steady since the job of 1–2/10, which fitted the new throttle
(Pierburg `7.03703.13.0`) and took up the cable's slack; seen also
during the EPR flush of 26/10 (soft: the stick, P0507 and 055's
learning were in it). **The pedal works the throttle by a cable**, so
what wanders is the plate or the engine's torque at it. **A held plate
holds the car on every throttle** (`42`, 3/11), and since the pedal was
greased (27/10) the plate is held as still as on the old throttle — **this
part lives in the pedal, the cable and the plate**, a little better since
(*owner*, 28/10). Not S1: above idle with the pedal held.

**To catch any of it**: "teď" in the chat at once on a captured drive;
the capture reads the stroke, the load, the pedal and the cylinder.

### D19. S12 — the jerking at a light held pedal — closed 23/12/2026

**Closed at the owner's word, 23/12**, after release 9: "completely solved
for me, not a single jerk", then "close S12". It was the ECU's, not the
engine's, and two things of it: **the spark's step at each turn of the
closed-throttle flag** (release 7 took it out) **and the overrun's fuel cut
coming at a pedal still held** (release 9). **What would revive it**: a jerk
at a held light pedal on an image with both changes.

**S12 as it stood**: reopened 22/12 at his word on the reading below ("that
jumping of the spark is, to me, exactly the jerking at a light throttle.
Maybe we closed it, but it still happens"), five days after D18 closed its
older form. It had been open since 18/12 for the hesitation after an
upshift too: **that was S32 from then, a symptom of its own** (D20; *the
owner*, 23/12). The speed wandering at a held pedal was not said to be back
(D18); the jerk at a crawl is S30's; **the jerk as the pedal is released is
S31's and stays open** (*the owner*, 23/12: "not a single jerk" does not
cover it). In the hypotheses it was H8's ~ and no other's: the throttle
body's idle switch is the trigger, the step and the cut the ECU's own. The
symptoms by number below are `open.md`'s.

**The closed throttle's flag at a held pedal** (22/12 evening, *the
owner*: the counts off the idle might be the jerk; *measured*, by
scratch scripts then and `tools/closedflag.py` since;
`../../ecu/README.md`, *The closed throttle's flag,
and the spark it switches*). The ECU's flag for a released pedal
(register `88` bit 1; on the bus 0x280's throttle byte at its floor,
35) **flips 3,629 times in 127 minutes of driving** on `97`–`103`, `107`
and `109`, **2,661 of the flips in 227 runs of three and more inside a
second and a half**: a median of 1.1 s, the longest 25 s and 139 flips
(`109`), 497 s together — 6.5 % of the driving — at a median 43 km/h
(a quarter under 32, a quarter over 70). In a run **the plate stands
still** at the angle the flag turns on — 8.2° at 1,000–1,500 rpm, 10.0
at 1,750–2,000, 10.8, 11.7, 12.6 at 2,500–2,750, to 16.5 at 3,500 —
the load `A6` 31–35 on both sides, **and the spark steps between the
idle's table and the main map at every flip: 12.0 / 19.5° at
1,000–1,500 rpm, 12.0 / 23.2 at 1,500–2,000, 13.5 / 26.2 at
2,000–2,500, 15.0 / 27.0 at 2,500–3,500**. The fuel goes on (no cut
inside a run); the ECU's torque byte moves two counts; **the engine's
acceleration, a quarter of a second either side, by 6 to 24 rpm/s down
at a closing and 11 to 18 up at an opening** (medians, 1,500–3,000
rpm) — small, of the order of 0.5 km/h a second in 3rd. **35 of the 64
counts with the car moving follow a flip within 0.6 s** (S3). **Not
this image's**: by 0x280 alone, the runs come 1.5, 2.5, 3.3, 2.3, 0.7
and 1.6 a minute of driving on `30`, `40`, `47`, `55`, `60` and `66`,
the factory's image, 2.2 and 2.4 on `75` and `82`, 1.2, 1.0 and 1.0 on
`85`, `91` and `94`, 1.8 on the nine. **And not the throttle body of
2/10 alone** (22/12 night; the floor of the byte was 38 on the old
body, 35 since): on the three drives before it, `17`, `19` and `24`,
0.8, 0.4 and 0.5 runs a minute of driving (3, 13 and 6 runs; 24, 10
and 12 flips a minute for 21–43 on `25`–`30`) — there before, about a
third as often; three drives, each its own roads. **The old body's
idle switch was worn** (*owner*, 22/12 night, of the two bodies on the
bench at the job of 1–2/10): the old one's switch made no sound as the
plate came to rest, the new one's clicks — the two bodies differ in the
very part the flag is read from. *Reasoned*: a switch that no longer
snaps turns over at a less sharp point, which fits the old body
turning a third as often; how it does so is not known. *Reasoned*: a pedal
held at the plate's angle where the lever meets the idle actuator's
dashpot position, the flag chattering there, and a step of 11 to 13°
of spark with each turn — of the order of a tenth of the stroke's work
at that load (*general*; a twentieth by the ECU's own torque byte).
**What it is not shown to be**: the jerk he feels. The bus cannot show
a jerk (S30), the engine's own answer is small, and a jerk "as if the
throttle were let go" with the pedal held is what one closing of the
flag would be. **The flag is the throttle body's idle switch, read
straight** (the routine read to its end, 22/12 night;
`../../ecu/README.md`): the switch closed sets it in that pass, the
switch open clears it, and only at the plate's learnt stop is there a
hold — off the idle nothing damps it. **What was to tell**: the step
taken out of the released-pedal table — **release 7** (nine cells from 1,800 rpm
brought to the main map's spark, the table's second column moved from
load 30 to 26; of the flips in chatter at 1,550–4,300 rpm 94 % stand
at `A6` 26 and over and lose their step, 4 % at 22–26 keep part of it,
2.5 % under 22 all of it) — and what he then says of the
seat: if the jerking goes with it, this is closed for good (*the
owner*). **It went, all but the rare one
below, and that one with release 9.**

**Release 7 read** (`115`, 22/12 night; 19.4 minutes moving, held at a
light pedal as asked: 1,575 flips, 81 a minute, 40 episodes;
`tools/closedflag.py`). *The owner*: at the car "definitely better, now
and then it still jerks when lifting off, the oscillation I think is
gone", then "the jerking when crawling along is gone, a really very
positive change"; the same night "the jerking at a light pedal is
fixed" — **and what is left: at a gentle pedal now and then a jerk "as
if it lost power"**. *Measured*: **the spark's step at a flip 0.00 °CA
at the median, one of 1,216 at 6 and over**; at a load of 22–26 4.5 at
the median (23 flips), under 22 13.9 (12), at 1,300–1,550 rpm 4.5 (60).
**The car's acceleration at a held light pedal is half as uneven**: its
change across 0.7 s at 1,500–2,900 rpm and `A6` 20–42, one gear, the
plate still, spreads by 0.81 km/h a second for 1.55 on the nine drives
before (7.2 and 12.7 minutes), a loss of 3 and more in 0.58 % of the
time for 3.07 % (a scratch script; the roads were not the same). **So
the bus does show this jerk, against what is said above, and it went
with the step.**

**The fuel cut at a held pedal — what is left** (*measured* on `115`;
`tools/closedflag.py`; the code: `../../ecu/README.md`, *The overrun's
fuel cut, and why it comes at a held pedal*). With the flag set for 1.2 s
on end (1.0 in 4th, 0.8 in 5th) over about 1,830 rpm the ECU shuts all
four injectors as for a pedal let go, and does not ask the load. **Eleven
of the drive's 31 cuts came at a pedal still held** — the plate at 6 to
9°, `A6` 24 to 28 — from 0.04 to 3.1 s long, the engine speed swinging
by 95 to 195 rpm; at 884.1 s a cut of 0.06 s, 2,193 → 2,079 → 2,256 rpm
in 3rd, is the drive's largest jerk. Of the 30 changes of acceleration
of 3 km/h a second and more at a light pedal 14 stand within a second of
a cut, six of the largest twelve; **the other sixteen have no cause on
the bus**, most with the spark and the plate still. **Not new**: 27 on
the nine drives before, none to eight a drive, about as many for each
minute of such driving. *Reasoned*: the spark's steps covered it.
**His question, is it the column at load 22**: in small part. As the
load falls through 26 to 22 with the flag set the spark still goes from
25° to 10–16° in a tenth or two of a second, but that is a third to half
a second after a release (S31) and at a few reopenings; at a held light
pedal such a step stood in 1.2 % of the time. **What would take the cut
out**: the ECU asking the load with the flag set too — ten bytes, 34 of
38 such cuts gone in a replay of ten drives — **release 9**.

**Release 9 read** (`116`, 23/12 night; 21.1 minutes moving, the second
half at a light held pedal; `tools/closedflag.py`, the rest scratch
scripts). *The owner*, at the car: **"completely solved for me, not a
single jerk"**; no "teď" at any time. *Measured*:
- **28 fuel cuts, none at a held pedal** (none or one predicted; `115`
  eleven of 31), all at a load of 11 to 21. **It is the change and not
  the road**: eleven times the switch stood closed for the ECU's wait on
  end with the load at 24 to 27, where the factory's rule cuts, and the
  fuel stayed on every time (on `115` ten such, nine cut).
- **The overrun's cut**: the flag set for 1.61 s before it at the median
  (about 1.6 predicted, 1.21 on `115`); 173 s without fuel in all.
- **The spark at a flip as on `115`**: 0.00 °CA over the cells moved,
  none of 914 at 6 and over; 61 flips and 1.57 episodes a minute (81 and
  2.06).
- **The car's acceleration at a held light pedal is more even again**:
  its change across 0.7 s (the plate within 1.5°, one gear, 1,500–2,900
  rpm, `A6` 20–42) spreads by 0.29 km/h a second for 0.45 on `115`, a
  loss of 2 and more in 0.12 % of the time for 0.47 (6.9 and 6.7
  minutes; a stricter measure than the one above, so the two rows of
  figures are not to be set side by side; the roads were not the same).
- **The cut's end, C34's question**: seven cuts went on for 0.3 to 2.7 s
  with the plate taken up from its rest by 3 to 4° under the switch
  (eight on `115`), each ended by the switch opening. He felt none of
  them.

### D20. S32 — a hesitation after an upshift with the pedal floored again — closed 24/12/2026 (reopened 28/12/2026 for another cause)

**Closed at the owner's word, 24/12** (01:59, at the end of the night's
driving on release 10): one hesitation in some two hours, and that from 1st to
2nd on a wet road with the ESP lamp blinking — the traction control, not this.
**It was the ECU's own cap on the load**, worked out about once a second at high
revs and carried from the lift into the next gear; release 10 raised it at the
top row, so that an old cap no longer cuts. **What would revive it**: the
hesitation in 3rd to 5th, dry, on an image with that change — and then its
cause is another, since the cap is out of the way.

**Reopened 28/12/2026 at the owner's word, and not for the cap**: felt once more at
4th to 5th on release 15's first drive, the cap out of the way — the lambda
controller carried lean from the lift into the pull. Closed again 29/12, mended by release 16: D29;
what follows here is the cap's, as it was closed.

**Release 10 read** (*measured*, `120`–`130`; `tools/tipinscan.py`, the cap from
0x6B6's page 0; predicted in `plan.md` at
[15309f1](https://github.com/PoJD/aqyecu/blob/15309f1/docs/engine-health/plan.md),
*The load's cap*):
- **The cap never under 150 from 4,000 rpm, as predicted**: 11,924 samples over
  the night, the lowest 158.7 / 157.5 / 158.8 / 152.6 on `120` / `128` / `129`
  / `130` (115 to 139 on eight of the nine captures before).
- **No slow reopening in 3rd to 5th from 4,000 rpm**: nine, the longest 0.15 s
  (six slow of 46 before). *By itself nine clean ones say little* — by the old
  rate they come by chance in about three nights of ten; the cap is what says
  it.
- **Two slow ones in 2nd on `128`**, at about 2,500 to 3,000 rpm: the other
  thing, below, which no cap holds and he did not report.
- One reopening of `120` with the traction control's request in it, in 2nd
  (1,454 s).
- The pulls as before: the air a stroke, b7 and the pulls' torque within what
  two drives differ by.

**S32 as it stood**: *a symptom of its own since 23/12/2026* (*the owner's decision*, S12
closed the same day: D19). First felt and gone in 10/2026
(D6), gone again with the throttle model's fit of 16/12
(D18), **reopened 18/12**: "now and then it still happens" — surely less
often than before, on the motorway in 3rd, 4th and 5th at full throttle
perhaps not at all any more; he watches for it and reports it (*owner*).
**In the higher gears, 4th and 5th, where the car never spins a wheel**
(*owner*): the engine "does not want to go" for a second or two after the
change.

**What the bus shows** (18/12; `tools/tipinscan.py` over every `_z1`
capture; the figures in full, by gear and image, in D18,
*The hesitation after an upshift, read on the bus*): a reopening is
0x280's throttle under 80 within four seconds, then at 205 or over for
2.3 s on end — 413 on file.
- **Not the traction control**: its request in 3 of 413, each in 2nd
  after a 1→2 change; none of 148 in 3rd, none of 142 in 4th and 5th.
- **Not the knock control**: the reopenings with four bits of b4 − b1
  or more gain speed as the others do.
- **The ECU's own torque comes back slowly** — b7, with b1 and b4, so
  the load it reckons, not the spark — while the plate is at its stop
  from the first frame. Half a second or more to 95 % of its level in
  **36 of 130 reopenings in 3rd to 5th from 4,000 rpm before the
  throttle model's fit (16/12)**, to 1.18 s, a quarter with 15–30 % of
  the first second's torque missing, the car gaining less speed
  meanwhile; in 4th and 5th 28 of 113, **every one taken at 4,000 rpm
  or over in the new gear, none of the 33 below**. **Since the fit 2 of
  33** (0.64 and 0.66 s), none with 15 % missing.
- So the "now and then" he still feels is about what the bus shows:
  rarer, shorter — *reasoned*: what is left may be the same lag at its
  tail, or something the drives did not catch.

**What holds it: the cap on the load, up to a second old** (read 23/12
at the desk, `../proposals.md` C3; the code: `../../ecu/README.md`, *The
cap is up to a second old at high revs*; scratch scripts). The ECU works
the cap out in its slowest loop, a turn of which lasts about 0.16 s to
4,200 rpm and 0.6 to 1.2 s above 5,000. Lifted at 6,000 rpm, it may
work out a cap for a shut plate at those revs — 115 to 134 where the new
gear needs 178 — and hold it until the next turn; the load is cut to it
meanwhile.
- **Seen in the ECU's own cells** (0x6B1; 46 reopenings in 3rd to 5th
  from 4,000 rpm on `94`, `97`–`101`, `103`, `107`, `109`): **all six
  slow ones are this**. `97` at 1,225.1 s: the meter's own load 140–151
  from the first frame, the cap 128.8, `A6` 128 for half a second; the
  cap goes to 179.6 and `A6` to 145 within 0.15 s. Three more, 0.40 to
  0.49 s, the same.
- **The old captures agree** (every one read again, 0x280 alone, 215
  reopenings in 3rd to 5th from 4,000 rpm): **of 37 after a lift under
  5,400 rpm none is slow, of 178 after one above it 44** — and the
  shorter the plate was shut the more often, 14 of 40 at 0.4 to 0.6 s,
  none of 9 at a second and more.
- **Why the throttle model's fit took most of it**: the same old cap is
  scaled by the altitude factor, which the fit brought from 0.6–0.8 to
  about 0.97. In the slow ones b4 stood at 0.73–0.80 of its level
  before it (medians by gear), at 0.88–0.92 since.
- **What it costs today**: the air goes in all the same — the plate is
  on a cable — and the fuel is dosed for the load that was cut: **6 to
  17 % less injection for 0.3 to 0.9 s** (eight reopenings). The front
  probe stays on its rich side (0.82–0.89 V). **The car's acceleration
  does not show it**: on the four where it can be read 6.0, 5.3, 1.4 and
  0.8 km/h a second meanwhile, 5.8, 5.8, 1.1 and 1.2 after. So that this
  is the second or two he feels is **not shown**; before the fit, with
  up to a third of the fuel missing, it is likely (*reasoned*).
- **Not the other two candidates**: the transient's retard and the count
  in register `9E` lower b1 alone, and b1 stands within 0 to 2 bits of b4
  through the wait on all six; b1 is held down (the spark late, to −14°) for the first tenth or
  two only, the ECU's own softening of the reopening. b7 is the driver's
  wish let up by a filter, 0.1 to 0.2 s behind b4 on the six.
- **2nd gear is another thing**: the slow ones there start at 2,000 to
  3,500 rpm, the cap clear and `A6` at the meter's own load, which
  climbs as the engine does. Nothing holds it. **Seen once in 3rd** (`136`,
  25/12, 2,031 s: 0.93 s from 3,090 rpm, 8 % missing, no request of the traction
  control's): the pedal floored from 2,750 rpm after four seconds at a light load, no
  upshift; the cap well over the load. Told to *the owner*; not what S32 was.

**The fix: release 10** (*the owner*, 23/12: built at once, into the car
with the next write; `../../ecu/README.md`, *The load's
cap at the top row*). Nine cells of the cap's map, in both its tables: the row at 6,240
rpm takes 5,040's, a shut plate reads 160 in both. **The cap stays as old
as it is; an old one no longer cuts**: about 155 at the least from 4,000
rpm, where the most the meter read after a reopening is 154.6. **What it
must show** (the plan of 23/12, linked above, *The load's cap*): on 0x6B6 no cap under
150 from 4,000 rpm (the lowest 115 to 139 on eight of nine captures), and
no reopening in 3rd to 5th from 4,000 rpm at half a second or more. **What
it can say of him**: the bus's part of this symptom is gone with it for
certain if the first holds; whether the second or two he feels goes too is
the seat's to say, and if it does not, the cause is another. **The change run
through at the desk** (23/12, the whole ECU; `../../ecu/README.md`, the same
section): with a shut plate's cap held 0.6 s into the new gear release 9 cuts
the load to 120 and gives 17 % less fuel, release 10 follows the meter and
cuts nothing.

**In the hypotheses** it was H23's ✔ (the model whose fit took most of it);
— everywhere else. **The
idle's ranking is untouched**: S32 is a driving symptom and ranks
nothing.

**`…-tel2` read** (`91`, 19/12 night; `tipinscan.py`): ten reopenings
after a lift, **none slow in 3rd and up from 4,000 rpm** (six, the
longest 0.31 s); two slow in 2nd (2,875 and 2,507 rpm, 0.99 and 1.31
s); the traction control's request in none. No "teď" from him.
**`wot4tel3` read** (`94`, 19/12 evening; `tipinscan.py`): fourteen
reopenings, **one slow in 3rd and up from 4,000 rpm** — 5th at 4,656
rpm, 0.67 s to 95 %, 6 % of the first second missing, b4 − b1 4.0;
the rest 0.19 s or under; the traction control's request
in none. No "teď" from him.
**`cyl2860` read** (`97`, 20/12 early morning; `tipinscan.py`):
fourteen reopenings, **one slow in 3rd and up from 4,000 rpm** — 3rd
at 4,416 rpm, 0.56 s to 95 %, 8 % of the first second missing, b4 −
b1 5.1; four slow in 2nd (2,919–4,903 rpm, 0.57–1.05 s); the traction
control's request in none. No "teď" from him.
**Release 6 read** (`107` and `109`, 21–22/12; `tipinscan.py`):
seventeen reopenings, **two slow, both in 3rd** — 4,611 rpm, 0.62 s, and
4,568 rpm, 0.54 s, 11 % of the first second missing in each; none in 4th
or 5th (0.42 s the longest); the traction control's request in none. No
"teď" from him.
**Release 7 read** (`115`, 22/12 night): one reopening, 0.19 s; none
slow. **Release 9** (`116`, 23/12 night): no reopening.

### D21. S4 — knock retard on 020's field 4 (cylinder 2 by the code), near the limiter on field 2 (cylinder 3) beside it, and cylinder 4 a little short under load — closed 27/12/2026

**Closed at the owner's word, 27/12**, after a night's drive with many long
pulls in 5th nearly to the limiter: the first two without a knock, then
cylinder 3 once in each, Knocks 4 on the display — acceptable to him, and
watched there from now on. **It is closed as accepted, not as cured**: the
knock is real knock on 2 and 3, it goes with the intake air and the spark
(*The knock by the intake air*, *The spark over CAN*, below), and the knock
control takes it back 3 °CA at a time within seconds.
**What stands unanswered, and is not pursued**: the row at 5,000 rpm on its
step back in air under 12 °C, which no captured drive has ridden; the row at
5,600 rpm there, 8 knocks in 82 s on `136` and `140` (`../proposals.md`, *Declined*,
C59); why cylinder 4 reads rougher than 1 off the idle, which two steps of
fuel at a light load did not move. **What would revive it, at his word**: a captured drive
that reads like `136` (17 knocks in 175 s at 4,800–5,900 rpm under 12 °C), a
knock in warm air again and again, on 1 or 4, or at the idle, or a retard that
stays. Every captured drive's knocks are still read
(`knockbus.py`, `ecuframe.py --knocks`) and reported to him.
**S5, the same window's noise with no combustion in it, was closed the same
day** (D22), and H5 with it (C42).

**S4 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s, S4 this entry).

*Condensed 2/12/2026 at the owner's request; every log's figures as they
stood are in canfuel's [`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md), this heading.
Widened 12/11 (the owner's decision) by 2 at the limiter and by what 4
gives under load.*

⚠ **"Cylinder n" in this symptom's text is 020's field n — and the
fields are cylinders 1, 3, 4, 2** (*Which cylinder a field is*,
below): **field 4, the one that has retarded since September, is
cylinder 2; field 2, the one that knocks at the top, cylinder 3;
field 3 is cylinder 4.** Read in the code 17/12 night and **taken as
it stands at the owner's word** — the code is trusted over VCDS's
label; no check on the car is planned. The text below was written by
field and is left so; what 4 gives under load, from the bus, is the
real cylinder 4. **The sound above about 6,000 rpm at full throttle**
is no longer read here (*the owner*, 17/12 evening, after `wot3`: he
can hardly tell it apart, probably the engine's general noise at those
revs; S8 closed, `refuted.md` D3).

**What is seen.** Groups 020 and 022/023: cylinder 4 retards in steps up
to 13.5–15 °CA, on tip-ins after a coast or a gearchange and on hard
pulls, **never at idle**; within VW's 0–15 while driving (15.0, VW's
limit, on 26/11 on tip-ins right after the pulls). Cylinders 1–3 read
zero in almost every sample below 5,300 rpm. **The same on both maps**
(3/11; the advance at 3,500 rpm 19.5° on both, `refuted.md` C33), on
every set of leads and with the injectors swapped (17/11).

**By speed** (full load, 014 at 80 % and over; the share of samples that
retard — each knock's decay counted several times, *By events* below):

| drive | 3,000–4,700 rpm | 4,700–5,300 rpm | above 5,300 rpm |
|---|---|---|---|
| 21/10 (`40`, the remap) | 4 31 %, to 11.2; 1 17 % | 4 40 % | 4 11 %, 1 22 % (few) |
| 3/11 (the original map, two drives) | 4 in 1 of 72 | 4 46–47 %, to 6.0 | 4 45–93 %; 2, 3 under 10 % |
| 12/11 (`49`) | **4 29 %, to 12.7** | 4 53 % | **4 84 %, 2 57 %** |
| 17/11 (`54`) | 4 19 % | 4 30 % | **4 96 %, 2 44 %**, 1 28 %, 3 16 % |
| 26/11 (`55`) | 4 24 %, to 12.0 | 4 40 % | **4 51 %, 2 51 %**, 3 22 %, 1 never |
| 1/12 night (`58`) | 4 1 of 29 | none | 4 38 % |
| 2/12 (`62`, eight pulls) | **4 28 %, to 9.0** | 4 26 % | **none in 24** |
| 10/12 (the drive home, VCDS only, thirteen pulls, all high) | 4 5 %, to 2.2 | none in 27 | 4 16 %, to 4.5 |
| **17/12 (`86`, `gate`: the corner +2.25–3° to 6,000 rpm, +1.5° above; the bus' throttle, not 014.2, sixteen pulls, all high)** | — | 4 21 %, 2 15 % (to 6.0), 1, 3 under 5 % | **5,300–6,000: 4 17 %, 2 8 %, 1 4 %; above 6,000: 2 90 % (to 6.0), 1 30 %, 4 25 %** |

- **4's retard at 3,000–4,700 rpm stays on every drive**; **the top
  band's retard on 2 and 3 comes and goes between drives** with nothing
  changed at the sensors — *reasoned*: charge, fuel and air temperature
  on the day rather than a fault, or the meter's state (below).
- **Against the meter's two states** (9/12, *the owner's question*;
  C46, *What the maxima follow*): above 5,300 rpm the four drives in the
  low or middle state (`43`, `49`, `54`, `55`) retarded 1.7–8.7 °CA
  summed (the four fields' mean retard), the four high ones (`40`, `42`,
  `58`, `62`) 0.0–1.4 — apart, but four against four (p 0.03) with the
  weather mixed in (`58` and `62` the two coldest drives; on 3/11 `42`
  high and `43` low 1.4 against 1.7). *Reasoned*: a meter reading low
  gives a lower load and the map more advance (003 at full throttle
  1–2.5° more on the low drives, H23), so more for the knock control to
  take back. The drive home of 10/12 (all pulls high): **0.60 °CA
  summed** above 5,300 rpm, inside the high range. **The low state —
  the ECU's cap on the load since 16/12** (C46, *The low state is the
  load's cap*) — **has not been logged with 020 and will not be**:
  `first3` left the plan 17/12 with the cap itself (`plan.md` Part 2 at 27bb6c3,
  *The spark at the top*). **Read from the bus instead, 18/12** (*The
  pulls 020 never rode*, below): a retard in 28 of 33 pulls on the
  cap against 6 of 40 at the true load, on the images of 12–16/12.
- **`gate` (`86`, 17/12), the first 020 on the fitted model and on the
  spark's corner** (`plan.md` Part 2 at 27bb6c3, *The spark at the top*; every 020
  sample set on the bus by its log's own offset, 768.4 and 3,810.9 s;
  151 samples; 5–10 °C outside): by share, **4,700–5,300 rpm 1.1 °CA
  summed**, **5,300–6,000 0.5**, **above 6,000 4.7** (2 in 18 of 20
  samples, 2.2–5.2 °CA, 6.0 once); no cylinder near 12. The rule's
  verdict on these shares ("2 above half the samples above 6,000 and 2
  at 6 °CA twice — back by half") was **withdrawn 17/12 night**: shares
  count each knock's decay, and both 6.0s were transients (*By events*).
  003.4's medians by band 23.3 / 24.8 / 27.8 / 33.0° against 24.0 /
  25.5 / 27.3 / 33.8 predicted (less the retard) — the corner reached
  the engine. *Felt* (*the owner*, 17/12 night): the car pulled well to
  the top, much like the earlier maps.
- **By events — `gate` read again at the owner's objection** (17/12
  night; *the owner*: up there it always retarded, on the original map
  too. `tools/knockscan.py`; the code in `ecu/README.md`, *Knock
  control*). **One detected knock is one step on its field — 3.0 °CA
  from 5,000 rpm, 4.5 at 2,520–5,000 — given back 0.75 °CA about
  every two seconds** (the logs agree: the commonest rise is 3.0 from
  5,000 rpm, 85 of them, and 4.5 below, 50), so the shares above count
  every knock four to six times. Counted instead as **rises** — a
  field's retard higher than in the sample before, at full throttle
  (003's throttle at 80° or over; the logs without 003 by the load field
  at 75 % or over) — for fields 1 2 3 4, then the seconds of full
  throttle in the band and all four fields a 10 s:

  | day | 3,000–4,700 rpm | 4,700–5,300 | 5,300–5,900 | 5,900 and over |
  |---|---|---|---|---|
  | 21/10 (the remap) | 2 0 0 6, 47 s, 1.7 | 0 0 0 2, 12 s, 1.7 | none, 4 s | none, 1 s |
  | 3/11 (the original map, two drives) | 0 0 0 1, 40 s, 0.3 | 0 0 0 8, 58 s, 1.4 | 0 0 0 2, 65 s, 0.3 | 0 1 1 1, 19 s, 1.6 |
  | 12/11 | 1 0 0 12, 173 s, 0.8 | 1 2 1 14, 68 s, 2.6 | 1 8 1 11, 49 s, 4.2 | 1 3 2 3, 20 s, 4.5 |
  | 17/11 | 2 0 1 5, 69 s, 1.2 | 3 5 1 8, 40 s, 4.3 | 1 2 2 3, 16 s, 4.9 | 1 4 0 1, 9 s, 6.7 |
  | 26/11 | 0 0 0 14, 167 s, 0.8 | 0 5 2 8, 81 s, 1.9 | 0 3 1 4, 48 s, 1.7 | 0 7 4 4, 26 s, 5.7 |
  | 1/12 | 0 0 0 1, 39 s, 0.3 | 1 1 0 1, 16 s, 1.9 | 0 0 0 1, 11 s, 0.9 | 0 0 0 4, 5 s, 7.4 |
  | 2/12 | 0 0 0 4, 22 s, 1.9 | 0 0 0 1, 17 s, 0.6 | none, 18 s | none, 5 s |
  | 10/12 | 0 0 0 2, 38 s, 0.5 | 0 0 0 1, 27 s, 0.4 | 0 0 0 1, 19 s, 0.5 | 0 1 0 0, 6 s, 1.6 |
  | **17/12 (`gate`, three logs)** | **none, 41 s** | 1 3 1 4, 53 s, 1.7 | **0 0 0 2, 64 s, 0.3** | **1 9 1 1, 25 s, 4.8** |

  **Read**: to 5,900 rpm `gate` — 2.25–3° over the original at the
  pulls' load — knocks **no more than the original map did on any
  day, and less than on most** (5,300–5,900 rpm 0.3 a 10 s against
  0–4.9; none in 41 s at 3,000–4,700 is no finding on one drive).
  **From 5,900 rpm its 4.8 a 10 s stands inside the original's 0–7.4**
  (all with the load on its cap). What is `gate`'s own: **nine of its
  twelve are field 2's and they come in five of the six pulls carried
  there**, the first at 5,980–6,220 rpm with 003.4 at 30–34.5°; on the
  original field 2 rose there 16 times in about 90 s over seven days.
  **The two readings of 6.0 °CA were no knock at the top**: one the
  first full-throttle sample after an upshift, at 5,040 rpm (a tip-in);
  the other a full-throttle launch from a standing idle, 5,760 to 6,160
  rpm inside one sample. *Reasoned*: the factory's map climbs about 7°
  between its rows at 5,600 and 6,200 rpm, and this engine meets its
  knock limit on field 2's cylinder on that climb, on the original map
  and on `gate` alike — normal for this car, as the owner said; the
  +1.5° of the rows at 6,200 and 6,520 rpm brings it about 130 rpm
  sooner and into every pull, and the ECU then takes 3–5 °CA back from
  that one cylinder, so those two rows buy nothing on it. Nothing in the
  rows to 5,600 rpm asks for less spark (`plan.md` Part 2 at 27bb6c3, *The spark at
  the top*).
- **⚠ Which cylinder a field is — read in the code 17/12 night and
  taken as it stands at the owner's word.** In the code the four
  knock slots run **in firing order** and neither group re-orders
  them, where block 202's handlers do re-order theirs: by the listing,
  and by the sensor each slot is given (fields 1 and 4 on the sensor
  whose fault is P0327, fields 2 and 3 on P0332's; G61 hears cylinders
  1–2 and G66 3–4, *general*), **fields 1 to 4 are cylinders 1, 3, 4,
  2** (`ecu/README.md`, *Knock control*). So **the cylinder that has
  retarded since September is 2**, the strongest at a warm idle — not
  odd for knock (*general*: the cylinder that fills and burns best
  knocks first); **the one that knocks on the climb past 5,950 rpm is
  3**, the idle's weak cylinder (S1, S3) — odd by that reasoning, and
  what fits it is something of 3's own: the most deposit of the four
  (the borescope's 3 > 4 > 2 > 1; H13) or a valve of 3 that runs hot
  because it does not seat cleanly (H1; *general*, weak); not shown — 3
  knocks only from about 5,900 rpm, where no other reading looks at it.
  **Cylinder 4 (field 3) and cylinder 1 almost never retard**, so 4's
  2–4 % short under load (below) stands apart from knock; **S5's high field is cylinder 2's**, on G61 with cylinder
  1, and G66 — looked into and torqued for "4" (8w) — hears fields 2
  and 3. *Against it*: VCDS's label calls 022's fields cylinders 1–2
  and 023's 3–4. An injector off would not check it (*measured*, 17/12
  night: 026's levels follow engine speed, not the charge); one knock
  sensor's plug off would (`plan.md` Part 2 at 27bb6c3, *The spark at the top*).
  **It is not checked, and the code is taken as it stands** (*the
  owner*, later the same night): which cylinder knocks changes nothing
  on the map — one spark map serves all four, and the control holds
  each cylinder by itself — and the label has misled before; no knock
  sensor test, no check of the order. **From 17/12 night the documents
  name the fields' cylinders by the code**; the fit tables and the
  ranking untouched (S4 stands outside the idle's ranking).
- **The owner's aim, and what he hears — his second word, 17/12
  night.** The ECU is to be made right for this car on this petrol;
  the original map is no yardstick: where it knocked above 6,000 rpm
  the spark comes out, under the original, until nothing knocks. **His
  third word, the same night**: no knock anywhere, and the whole range
  of engine speed made right, even where that is consumption more than
  power; which cylinder knocks does not matter to him. The sound above
  about 6,000 rpm he took that night for probably pinking; **on `87`
  the rises at the top went with the spark** — none from 5,900 rpm over
  eight pulls — so it was knock, but his ear could not tell the sound at
  speed (*`wot3` read*, below), and **17/12 evening** he can hardly tell
  a difference — probably the engine's general noise; no longer part of
  this symptom. **21/12, on release 3's drive** (*owner*): above 5,000
  rpm it pulled as before, **the sound probably cleaner** — so he now
  thinks he knows what knock sounds like at high revs; on that drive
  (`103`) full throttle at 4,800–5,900 rpm held no knock by the frame
  (*Release 3 read*, below). **The sound stays out of this symptom**
  (*the owner*, 21/12: no need; the knock is read on the frame and the
  MFD).
- **The whole map by cell — where it knocks at all** (17/12 night.
  `tools/knockscan.py --cells`: every pair of 020 samples in a cell
  of engine speed by the spark map's load `A6`, the load from 003's
  air; **a rise is a knock only when the control was awake before it
  and the next sample still holds it** — a value gone by the next
  sample is the region's stored retard put back, and a rise as the
  throttle opens is what the cylinder still held, shown again:
  `ecu/README.md`, *Knock control*). **`gate`, 110 min of 020 beside
  003 on its three logs**: 20 knocks, by field 2 / 10 / 1 / 7, one
  value put back, seven re-entries.

  | full throttle (`A6` 110 and over) | s | knocks 1 / 2 / 3 / 4 | a 10 s |
  |---|---|---|---|
  | 3,800–4,300 rpm (the map's row at 4,000) | 19 | none | 0 |
  | 4,300–4,800 (4,600) | 18 | none | 0 |
  | 4,800–5,300 (5,000) | 50 | 1 / 1 / 0 / 3 | **1.0** |
  | 5,300–5,900 (5,600) | 66 | 0 / 0 / 0 / 2 | 0.3 |
  | 5,900 and over (6,200, 6,520) | 27 | 1 / 9 / 1 / 1 | **4.4** |

  **Under 4,800 rpm, with the control awake (`A6` 50 or over): 13.1
  minutes and one knock** (field 4, 1,880 rpm, `A6` 57). So on `gate`
  the engine knocks at full throttle from about 5,000 rpm and nowhere
  else — in air of 5–10 °C, on one day. **Before the fit** (the seven
  logs that hold 003 beside 020, from 25/9 on, 163 min): 36 knocks, 5 /
  2 / 1 / 28; under 4,800 rpm above the gate 16 in 29.7 min, **5.4 a 10
  min**, eleven of them field 4's and five field 1's — the two fields of
  one sensor — and 71 re-entries on those two. *Reasoned*: under the cap
  the fit does not move `A6`, so at part load the map is read where it
  was; what differs is the season and the repairs since. The low and
  middle speeds are not short of spark against this car's knock limit —
  in the autumn they stood on it, on field 4 — and **nothing is added
  there** (`plan.md` Part 2 at 27bb6c3, *The whole map by cell*). **Under `A6` 50
  the control is deaf** (the code), so nothing on the car shows a better
  spark there.
  **`wot3`** (the same night, *the owner*: written before the drive
  home) takes the two stretches that knock: the cap at the top and
  the row at 5,000 rpm two steps back.
  **`wot3` read** (`87`, 17/12 evening; 52 min of 020 beside 003 on
  two logs, nineteen pulls by the bus' count, the intake air 9–32 °C,
  9 °C in the pulls to the top): **three knocks in all** — field 1 at
  1,500 rpm `A6` 52, field 3 at 2,940 rpm `A6` 108, field 2 at 5,860
  rpm `A6` 126 — one re-entry, nothing put back.

  | full throttle (003's throttle 80° and over) | s | pulls | knocks 1 / 2 / 3 / 4 | a 10 s | `gate` | forecast |
  |---|---|---|---|---|---|---|
  | 1,500–3,800 rpm | 58 | 14 | none | 0 | none in 38 s | none |
  | 3,800–4,300 | 17 | 9 | none | 0 | 0 | — |
  | 4,300–4,800 (the row at 4,600) | 21 | 14 | none | 0 | 0 | none |
  | 4,800–5,300 (5,000) | 38 | 12 | none | **0** | 1.0 | 1, 2, 3 silent; 4 0.4–1.0 |
  | 5,300–5,900 (5,600) | 47 | 12 | 0 / 1 / 0 / 0 | 0.2 | 0.3 | 0.5 or under |
  | 5,900 and over (6,200, 6,520) | 31 | 8 | none | **0** | 4.4 | under 1; 2 in one pull at most |

  Under 4,800 rpm with the control awake, two knocks in the drive
  (forecast two or fewer). **Every figure met or better**; field 4 on
  the row at 5,000 rpm, forecast to stay, was silent — 38 s, under
  the 40 s the rule judges. **003.4 at full throttle**: 21.2 / 24.3 /
  27.6 / 30.3° at 4,500–5,000 / –5,500 / –6,000 rpm and over (`gate`
  22.8 / 24.9 / 28.2 / 33.0; forecast 22.6 / 23.9 / 26.8 / 29 or
  under), **flat at 30.75° from 6,200 rpm** in every pull — the cap's
  shape, 1.75° over its 29.0 by `ecu/README.md`'s rule (0.75 × the map
  less 22.0°); at 5,600 rpm and `A6` 131 it reads 26.25°, 1.2° under
  the rule. **Why, by the code** (`ecu/README.md`, *What 003.4 is, by
  the code*): 003.4 is 0.75 × (the map + a curve on engine speed − 60),
  the curve `0x0B6A6` 30 / 31 / 32 / 33 at 640 / 2,000 / 4,000 / 6,000
  rpm, less the firing cylinder's knock retard, each lookup floored to
  a step — **the map's 68 plus 33 is 30.75° exactly**, and every
  full-throttle sample from 5,900 rpm on `87` reads it to the step; the
  fit's −22.0° is the average below 6,000 rpm, where the samples stand
  1–2 steps under the code's sum on `85`–`87` alike — **the load, as
  `91` settled** (19/12: read at the ECU's own `A6` from the frame,
  121 of 177 full-throttle samples with no retard stand on the sum
  and 176 within a step; `A6` reckoned from 003's air reads 6 under
  the ECU's own there and puts the same samples one or two steps
  under; `ecu/README.md`, the same section). Nothing on the car is other than written: the cap
  holds, its level is 30.75°, and the knock is gone at it. **His ear**:
  the pull cleaner, a hair less power about 5,500 rpm, the sound above
  6,000 rpm hard to tell at speed — no answer pull by pull (*owner*,
  17/12 evening). So by the rule (`plan.md` Part 2 at 27bb6c3, *`wot3` read*)
  **nothing steps; `wot3` stays**, and 020 rides once more at about
  20 °C.
  **`wot3b` read** (`88`, 18/12 night, about 1 °C outside; 62 min of
  020 beside 003 on one log, twelve pulls, all high): **by `--cells`
  ten rises in all — five knocks, one value put back, four
  re-entries** — every knock on field 4 (cylinder 2) but one, field
  3's 0.7 °CA cold.

  | full throttle (003's throttle 80° and over) | s | pulls | knocks 1 / 2 / 3 / 4 | a 10 s | `87` | forecast |
  |---|---|---|---|---|---|---|
  | 1,500–3,800 rpm | 23 | 5 | none | 0 | 0 | none |
  | 3,800–4,300 | 14 | 6 | none | 0 | 0 | — |
  | 4,300–4,800 (the row at 4,600) | 23 | 7 | none | 0 | 0 | none |
  | 4,800–5,300 (5,000) | 57 | 12 | 0 / 0 / 0 / 2 (and one put back) | **0.35** | 0 in 38 s | 1, 2, 3 silent; 4 0.4–1.0 |
  | 5,300–5,900 (5,600) | 67 | 10 | 0 / 0 / 0 / 1 | 0.15 | 0.2 | 0.5 or under |
  | 5,900 and over (6,200, 6,520) | 34 | 8 | none | **0** | 0 | under 1 |

  The two on the row at 5,000 rpm are 4.5 °CA each at 4,960–5,000 rpm
  (`A6` 136–137, 003.4 18.8–22.5°), the one at 5,600 3.0 °CA at 5,360
  rpm; each decays in the four to eight samples the code gives it.
  **Over `wot3`'s two drives the row at 5,000 rpm holds 2 knocks in 95
  s, 0.21 a 10 s**; the top silent in 65 s over sixteen pulls. 003.4 at
  full throttle 22.2 / 24.0 / 27.8 / 30.0° by band from 4,500 rpm
  (`87` 21.2 / 24.3 / 27.6 / 30.3). **Under 4,800 rpm with the control
  awake two knocks** (forecast two or fewer): field 3 0.7 °CA at 2,360
  rpm cold, and **field 4 6.0 °CA at 2,320 rpm, `A6` 54** (940.8 s of
  the log, about 1,069 s of the capture, 01:33:36) — **not at full
  throttle**: the throttle at 19.5°, 15.6 g/s, 014.2 36 %, engine speed
  climbing from 800 to 2,320 rpm in 4.5 s after a near-stall in gear
  (014 rose 12 at 800–840 rpm just before), the throttle shut the next
  second; what was left of it shows as 3.0 °CA twelve seconds on. That
  is the 6.0 *the owner* saw live and took for a slow climb uphill at
  full throttle: by 003 it was a part-throttle tip-in off a lugging
  engine (*reasoned*: two 3.0 °CA steps under 2,520 rpm, or a stored
  value put back; the next sample's lift hides which). **By the rule
  as written** (`plan.md` Part 2 at 27bb6c3, *The spark at the top*: a row's
  stretch of 40 s or more over 0.3 a 10 s gives a step) **the row at
  5,000 rpm is over it by one knock on this drive alone (0.35 in 57
  s) and under it pooled over the image's two (0.21)**; the rule did
  not say which — **decided by the owner, 18/12 night: the row stays**;
  if the 20 °C drive shows more knock, a new image then (`plan.md`
  Part 2 at 27bb6c3, *`wot3b` read*) — **replaced 19/12, after `91`'s
  holds in 5th, by `wot4`**, written that evening and read on `94`:
  0.15 a 10 s held in 5th (*The row at 5,000 rpm by gear*, below).
  **`…-tel2` read** (`91`, 19/12 night, the same maps; 30 min of 020
  beside 003, twelve pulls by `knockbus.py`, all high; **the knocks by
  the ECU's own frame**, 020's four retards every 40 ms, against 020 in
  every one of 1,927 samples): **at 4,800–5,300 rpm and full throttle
  ten knocks and one stored value put back in about 105 s, 1.0 a 10
  s** (`knockscan.py --cells`: 113 s, 3 three, 2 seven) — **nine of
  them in long holds at about 5,000 rpm in 5th**: the first pull, 82 s into the wind (*the owner*:
  not comparable), and the holds at 722, 982, 1,129 and 1,193 s (gears
  by `tipinscan.py`); **in the pulls in 3rd and 4th two** (cylinder 2
  at 5,213 rpm, 3 at 6,038). 5,300–5,900 rpm one in about 75 s (3),
  from 5,900 rpm one in about 19 s (3). Over the drive cylinder 2
  seven, 3 five, 1 and 4 none — twelve knocks — and one stored value
  of cylinder 2's put back (the frame's thirteen rises; 020 the same),
  the largest 4.5 °CA. **Against `wot3b`'s 0.35 a 10 s on the same row** — the
  holds in 5th are load the protocol's pulls in 3rd and 4th never gave
  that row for so long (*reasoned*). **By the rule** (a row's stretch
  of 40 s or more over 0.3 a 10 s) the row is over it; **the owner
  decided on 18/12 that a new image waits for the 20 °C drive** — this
  drive, at night in December, is his to weigh against that.
- **The row at 5,000 rpm by gear — where the knock stands, and what a
  step of spark does to it** (19/12, *the owner's question*: cylinder
  2's retard at 5,000–6,000 rpm comes mostly in 4th and 5th, where the
  engine stays longer, now and then in 3rd, never in 2nd — at which
  engine speed? *Measured*: `tools/ecuframe.py --knocks`, every rise
  of the frame's four retards with engine speed, `A6`, the gear and
  the seconds the plate had been open; `tools/knockbus.py --gears`,
  the same from b4 − b1 on the captures without the frame.)
  **`91`, by the frame**: twelve knocks and one stored value put back
  — cylinder 2's 4.5 °CA at 4,999 rpm (1,000.5 s), given back a step
  every half second where a knock's step comes back after 1.7–2.4 s:
  the knock map's region from 5,000 rpm entered again (`ecu/README.md`,
  *Knock control*). **Eleven of the twelve stand at 4,851–5,380 rpm
  and `A6` 138–143**, with 003.4 at 22.5–25.5° (24.0–24.8 in eight):
  cylinder 2 seven — 4.5 °CA three times at 4,851–5,045 rpm, 3.0 four
  times at 5,087–5,250 — and cylinder 3 four, 3.0 °CA at 5,074–5,380;
  the twelfth is 3's at 6,019 rpm. At full throttle, the seconds
  `knockbus.scan()` reads:

  | `91` | 2nd | 3rd | 4th | 5th |
  |---|---|---|---|---|
  | 3,000–4,300 rpm | 2 s | 4 s | — | 19 s, none |
  | 4,300–4,800 (the row at 4,600) | 1 s | 3 s | 1 s | 14 s, none |
  | 4,800–5,300 (5,000) | 1 s | 4 s, none | 13 s, one (2) | **87 s, nine (2 six, 3 three): 1.03 a 10 s** |
  | 5,300–5,900 (5,600) | 1 s | 6 s, none | 26 s, none | 41 s, one (3, at 5,380 rpm): 0.24 |
  | 5,900 and over | 1 s | 5 s, none | 13 s, one (3) | — |

  **When in a hold**: seven of the eleven with the plate open 14 s or
  more, to 58 s; the first pull, in 5th from 3,222 rpm into the wind,
  ran 38 s with none and knocked first at 5,045 rpm.
  **The drives on the fitted model, by the bus** (a floor: no cylinder,
  a retard grown in two steps counts twice, a value put back counts),
  the row's stretch, 4,800–5,300 rpm at full throttle:

  | the row at 5,000 rpm on load 130 / 140 | 5th | 4th | 3rd |
  |---|---|---|---|
  | the original's 60 / 58 (`85`) | 94 s, 3: **0.32 a 10 s** | 22 s, 1 | 10 s, 1 |
  | `wot3`'s 62 / 60 (`87`, `88`, `91`) | 113 s, 13: **1.15** | 50 s, 2: 0.40 | 24 s, none |
  | `gate`'s 64 / 62 (`86`) | 8.5 s, 3 | 22 s, 1 | 8 s, none |
  | the original's again, `wot4` (`94`) | 66 s, 1: **0.15** | 26 s, 1 | 2 s, none |

  In 2nd no knock on any of the six: `88`'s onset and step at
  5,150–5,200 rpm (1,555.7 s) is the value 020 has as put back.
  **Read** (*reasoned*): the knock is the row at 5,000 rpm's own —
  none at 4,300–4,800 rpm in 56 s over `wot3`'s three drives, three
  in 198 s on the row at 5,600's stretch (0.15 a 10 s by 020 and the
  frame, two of them under 5,400 rpm) — and it comes with the time
  held there: a pull in 3rd crosses the stretch in two seconds, a hold
  in 5th stays twenty. **So the rule's stretch read on pulls in 3rd
  and 4th alone (`87`, `88`: 0.21 a 10 s) under-read the row about
  five times.** In 5th the rate about doubles with each step of spark
  (0.32 to 1.15 over two steps, 1.9 a step; `gate`'s three in 8.5 s
  the same way), as the rule assumed (*general*). `85` is one drive,
  on its own night and on `fuel134`'s mask (cylinder 1 fed as well;
  2 as now).
  **The owner's own reading agrees** (19/12): mostly in 4th and 5th,
  seldom in 3rd, never in 2nd; the display on the drive of 19/12
  03:53 (the converter's 3.0, no capture) read DrvRetard 3.00 on
  cylinder 2 and four knocks; the drive of 20/12 02:08 (the 4.0, on
  `wot4`'s row) DrvRetard 3.00 on cylinder 2 again and one knock.
  **No term of the spark goes by gear steadily** (the code, *read in
  part* 19/12: the per-gear term `D09B` is set at `0x21209`–`0x213CB`
  from the engine speed's swing and ramped back to its neutral at
  `0x0F204`–`0x0F25F` — the driveline's shuffle damped, *reasoned*),
  so the row cannot be made right for 5th alone: what comes out of it
  comes out in every gear.
  **Taken into the plan 19/12** (*the owner*): `wot4`, the row at
  5,000 rpm back at the original's cells, written 19/12 evening with
  the second frame (`…-wot4-tel3`); its prediction [`plan.md` at
  2518fc7](https://github.com/PoJD/aqyecu/blob/2518fc7/docs/engine-health/plan.md),
  *`wot4` — why*: 0.3–0.6 a 10 s in 5th at 4,800–5,300 rpm over 40 s
  or more, a miss at 0.9.
  **`wot4` read** (`94`, 19/12 evening, December's night air; fifteen
  pulls by `knockbus.py`, all high; the frame's knocks, a stored value
  put back not counted):

  | `94` | 3rd | 4th | 5th |
  |---|---|---|---|
  | 3,000–4,300 rpm | 4 s, none | 23 s, none | 1 s |
  | 4,300–4,800 (the row at 4,600) | 2 s | 18 s, none | 34 s, one (2, at 4,417 rpm, 1.4 s into the hold) |
  | 4,800–5,300 (5,000) | 2 s | 26 s, none | **66 s, one (2, at 5,065 rpm): 0.15 a 10 s** |
  | 5,300–5,900 (5,600) | 3 s | 20 s, one (2, at 5,372 rpm) | 25 s, none |
  | 5,900 and over | — | — | — |

  **As predicted, and under it**: 0.15 against the 0.3–0.6 the doubling
  gave (`91` 1.03 on `wot3`'s row; the original's row on `85` 0.32 by
  the bus, which reads `94`'s stretch in 5th as one knock too). Three
  knocks over the drive, **every one on cylinder 2** (+3.0, +4.5, +3.0
  °CA), and two of cylinder 2's stored values put back (4,950 rpm in
  4th, 4,726 at part throttle); none on 1, 3 or 4. 003.4 at full
  throttle 21.8–22.5° at 4,950–5,050 rpm, 23.3–24.0 at 5,200, 27.0 at
  5,600 — the map's line. **By the rule** (a row's stretch of 40 s or
  more over 0.3 a 10 s gives a step) no row is over it on this drive;
  one drive on 66 s does not tell 0.15 from 0.3 (*reasoned*: a row at
  0.32 would show one knock or none in 66 s about two times in five).
  **The row stays** (Part 2's reading: 0.6 or under); the 20 °C drive
  was to be next — **before it, 21/12, the spark by the intake air**
  (*The knock by the intake air*, below).
  **`cyl2860`'s drive** (`97`, 20/12 early morning, the same night air;
  sixteen pulls, all high, b7 191): **no knock by the frame or the
  bus, no stored value put back**; full throttle 2nd 26 s, 3rd 40 s,
  4th 8 s (all below 4,800 rpm), **none in 5th**, so the row at 5,000
  rpm was read only in 2nd (5 s) and 3rd (9 s), where it never knocked.
  The fuel above 1,480 rpm is `fuel34b`'s cell for cell, a count
  apart between the cells on 3 and 4 (the audit's A012.5: 130 → 131 at
  5,000 rpm and `A6` 100, `ecu/README.md`, *A factor for each
  cylinder*): nothing predicted there. **The rates by row are the
  frame's classified knocks from `90` on, the bus's proxy before**
  (`85`–`88`, `knockbus.py`): the two are never pooled (A012.4).
  **The `…-tel6` night's four drives** (`98`–`101`, 20–21/12, 4.5 °C
  and rain, the same image at full throttle — the sets touch the idle's
  rows alone): by the frame **none on the base's ten pulls, 2 on A's
  nine (both on 2), 4 on F's nine (two on 2, two on 3), 18 on B's ten**
  (1 1, 2 10, 3 6, 4 1; three stored values put back; 17 and four by
  the rule of 22/12, *`103`'s spell read step by step*) — B's in 2nd to
  about 6,000 rpm and in long pulls in 4th (by the bus 4th 5,300–5,900
  rpm 16.8 s, 7 knocks; 4,800–5,300 rpm 10.5 s, 3; 5th 5.0 s, 1), none
  asked for by the plan. Each row under 40 s: counts, not rates. The
  row at 5,000 rpm in 4th and 5th: 15.6 s and 2 knocks on F, 15.5 s
  and 4 on B. *Reasoned*: the same maps knocking from none to 18 in
  one night says the pulls' own length and gear decide much of a
  drive's count; watched, nothing changed for it.
- **The knock by the intake air — what decided the night's counts**
  (21/12, *the owner's question*: is the knock about 5,000 rpm still
  too much, and should the new image take spark off there?
  *Measured*: `tools/ecuframe.py --knocks`, which from 21/12 prints
  0x6B1's intake air at every knock and the full-throttle seconds and
  knocks at 4,800–5,900 rpm by its band; the frame's classified
  knocks alone, the six frame captures on `wot4`'s maps pooled — `94`,
  `97`–`101`; the split by row a scratch script on the same rule.)

  | full throttle, intake air | under 12 °C | 12–20 °C | 20–30 °C | 30 °C and over |
  |---|---|---|---|---|
  | 4,300–4,800 rpm | 83.5 s, 1 | 33.9 s, none | 14.9 s, none | 4.7 s, 1 |
  | 4,800–5,100 | 82.7 s, 1 | 26.1 s, 1 | 9.9 s, 1 | 2.3 s, 1 |
  | 5,100–5,300 | 38.2 s, none | 16.6 s, 3 | 4.2 s, 1 | 1.7 s, 1 |
  | 5,300–5,900 | 66.6 s, 1 | 29.3 s, 3 | 6.5 s, 4 | 3.1 s, 5 |
  | **4,800–5,900, a 10 s** | **187.5 s, 2: 0.11** | **72.0 s, 7: 0.97** | **20.6 s, 6: 2.92** | **7.1 s, 7: 9.84** |

  **About threefold from one band to the next, on the same maps**: in
  the winter's intake air (8 °C through `94`'s fifteen pulls, 9–16 on
  `97` and `98`, no knock on either of those) both rows stand under
  the rule's 0.3 a 10 s; from 12 °C the stretch is over it, and
  heat-soaked far over. **`101`'s eighteen knocks are this**: its
  first pulls, six minutes into a capture begun after the stop before
  it, ran with the intake at 44–36 °C and hold **ten knocks in three
  pulls, about 16 s of full throttle** — 2nd to 5,832 rpm (2, 3, 2),
  3rd (2 at 4,405 rpm, 3 at 5,031, 1 at 5,193; 2 and 4 at 5,440 as
  the plate closed), 2nd again (3 at 5,456, **2 by 6.0 °CA at
  5,619**) — and the rest came at 22–14 °C in 4th and 5th;
  `100`'s four at 21–16 °C, `99`'s two on cylinder 2 at 22–21 °C. By
  the pulls, not by the gear: 2nd knocked on `101` alone, in that air.
  By cylinder over the six at 4,800–5,900 rpm: 2 thirteen, 3 eight, 1
  one, 4 none.
  **The owner's own reading agrees** (21/12, of the night's drives:
  it knocked in 3rd too, cylinder 2 again, the retard to about 9):
  **cylinder 2's retard stood at 9.0 °CA on `99`** (466.7 s, 4th: a
  knock's 4.5 at 4,919 rpm and a stored 4.5 put back at 5,014 rpm a
  second later), and in 3rd `99`
  put a stored 5.25 °CA back on 2 at 4,168 rpm, `101` knocked on 2 at
  4,405 rpm (4.5) and on 3 and 1 at 5,031 and 5,193.
  **Read** (*reasoned*; *general*: knock rises with the charge's
  temperature): the knock about 5,000 rpm is not too much in cold
  air and is too much in warm — the corner's added spark (+3° at
  5,600 rpm, the original's at 5,000) was tuned on winter drives, and
  **the original takes nothing off by the intake air from 5,000 rpm**
  (the spark's intake-air map `0x0BAAA`: its last row neutral;
  `ecu/README.md`, *The spark by the intake air* — the map is shown
  to act where it holds anything, 417 of 461 full-throttle samples at
  3,000–4,000 rpm in air of 20–40 °C on the sum with it, 30 without).
  The warm samples are small (20.6 s and 7.1 s), of one night, and
  heat-soaked — the engine bay after a 25-minute stop, not July's air
  at speed; the doubling a step was measured in 5th in cold air.
  **Taken into the plan 21/12** (*the owner*: the spark adjusted so
  that the knock stands within the rule at an intake air over 30 °C
  too — the summer, 50 °C in a queue): **`wot4-air`**, the
  intake-air map's row at 5,000 rpm at 30 / 30 / 26 / 23 / 22 / 21 /
  20 / 19 — 3 steps off at 16 °C, 5 at 25, 7 at 35, nothing under
  9.75 °C, half of it at 4,500 rpm — in the image with the front
  probe's frame (`…-wot4-air-tel7`); `plan.md`, *`…-wot4-air-tel7` —
  why*, with what it predicts.
- **Release 3 read — `…-wot4-air-tel7` on `102` and `103`** (21/12;
  *measured*: `ecuframe.py --knocks`, `knockbus.py --gears`; the spark
  by a scratch script on `sparkmap.angle()` and `air_steps()` over the
  release's image built from the original, not kept). **As predicted,
  and better**: full throttle at 4,800–5,900 rpm held **no knock in
  any band read** — 46.5 s under 12 °C, 41.5 s at 12–20 °C (the six
  before: 0.97 a 10 s), **25.5 s at 20–30 °C** (2.92) — the warm band
  from the four pulls in 2nd and 3rd straight from the short stop,
  the intake 26 → 21 °C; 30 °C and over not reached (the stop cut to
  8 minutes; `101`'s 44 °C came after a 27-minute one). Over the
  drive's 26 pulls one knock at full throttle, on cylinder 2 at 5,971
  rpm in 4th, 19 s into a pull, 10 °C (`knockbus.py` one more, 2 bits
  at 3,372 rpm in 3rd). **The spark is the map's**: 0x6B1's spark
  before the retard, 1.5 s and more into a pull at 4,800–6,200 rpm,
  stands on the main map's sum less the intake-air map's steps in 98 %
  of 1,401 samples (median 0.00°) — at 21–28.5 °C 4–6 steps off,
  3.75° under the main map alone; at 10.5–19.5 °C 1–4 steps, 0.75°.
  **What came instead — cylinder 2 at part throttle** (*the owner*
  saw it on the MFD, also at small load, and thinks
  it unrelated to this map): **29 knocks by the frame, every one on
  cylinder 2, 28 at part throttle** (*22/12: three or four of them
  knocks, the rest one stored value put back — `103`'s spell read step
  by step, below*) — in two stretches, 664–1,027 s
  after the cold-air pulls (intake 10–14 °C; 23 knocks, most in 5th at
  3,000–4,000 rpm and A6 20–55, the retard held at 9–10.5 °CA for
  minutes) and 1,582–1,675 s after the stop (22–26 °C; small, 0.75–
  5.25 °CA); 20 stored values put back besides. **Not release 3's row**
  (*reasoned*): it lowers the spark from 4,500 rpm alone (half at
  4,500, nothing under 4,000) and only lowers it; the main map is
  `wot4`'s cell for cell. **New on this drive**: part throttle knocked
  on none of `94`, `97`–`100` and `102` (release 3's first half, 15
  minutes of town and road), twice on `101`; cylinder 2
  is the knock's cylinder on every frame capture (S4, above).
  *Reasoned*: a cylinder 2 heat-soaked by thirteen pulls back to back,
  then lugged in 5th — or the knock sensor's window on 2 (H5) reading
  more in that state; one drive, not read further until a second showed
  it. **22/12: the display has knocks at part throttle again, 7 on each
  of two drives, none in a pull — the cylinder and the cells not
  shown** (*The display's two drives of 22/12*, below).
- **`103`'s spell read step by step** (22/12 evening; a scratch
  script, not kept: every rise of cylinder 2's retard on 0x6B0 with
  the five `A6` round it; `ecu/README.md`, *Knock control*: a knock is
  one step — 4 map steps under 2,520 rpm and from 5,000, 6 between —
  and the region's stored value comes back whole on entering it).
  **Three knocks, 795.9–799.4 s** — 3,925 rpm, `A6` 71–90, 5th at 128
  km/h, 6 steps each, the retard to 14 steps (10.5 °CA) — **and then
  that one stored value put back about twenty-five times in the three
  minutes after**, 0 → 14 at each return over the control's load
  (`A6` 50), falling to 11 by 981 s; one more single step at 862.6 s
  (`A6` 90), and rises of 6 at `A6` 17–24 that are a cell holding 6.
  `ecuframe.py --knocks` booked 29 knocks and 20 values put back: its
  rule knew a value put back only when a step of it is given back
  inside a second, and this one was held. **The rule changed the same
  evening** (*the owner's word*; `ecuframe.knocks()`, which `--knocks`
  and the minute table read): from nought a knock is one step, 3.0 or
  4.5 °CA — two over frames the adapter lost — with `A6` at 50 or over
  through the 0.4 s before; on a retard already held, a step or less;
  anything else is a value put back, as is a step given back inside a
  second. **By it `103` holds 7 knocks and 42 values put back** (the
  four of the spell, one at 5,971 rpm in a pull, one as the load left
  at 862.6 s, and 9.0° over 0.17 s of lost frames at 2,527 rpm in 2nd,
  664.3 s — two steps or a cell, not told apart), **`101` 17 and 4**
  (18 and 3: a single 0.75° at 5,082 rpm was a cell), **`109` 2 and 3**
  (4 and 1: two rises of 1.5°, one at `A6` 29), and `91`, `94`, `99`,
  `100` and `107` as before (12 and 1, 3 and 2, 2 and 3, 4 and 0, 0 and
  1). The counts in the dated readings above stand as they were read.
  **During the three knocks the window's reference level on cylinder 2
  read 84–100 for 32–36 on cylinder 1** (116 for 36 two seconds on, 76
  for 42 at 4,666 rpm with the pedal released), 30–50 on both for the
  rest of the stretch — S5's noise, standing for seconds, not a spike
  (*reasoned*: a knock that raised the slow mean threefold would have
  climbed to the limit). **On all eleven drives with the frame**: 2,680
  s at part throttle over the control's load, **cylinder 2 retarded
  for 48 s of them, 23 s by 6 °CA and more — 44 s on `103`**; single
  steps there 7 on cylinder 2 and 2 on cylinder 4 at most (5 on `103`,
  the cells holding 6 among them). At full throttle, 1,184 s: 26 single
  steps on 2, 14 on 3, 1 on 1, none on 4. **So part throttle is one
  spell on one drive, and what it cost was a stored 10.5° on one
  cylinder for three minutes** — no cell of the spark map stands out,
  and none is proposed (`../proposals.md` C26).
- **Warm intake air on release 6** (`107`, `109`, 21–22/12; *measured*,
  `ecuframe.py --knocks`; the spark maps release 3's). `107`: eight
  pulls in air under 12 °C, 28.7 s at 4,800–5,900 rpm, **no knock**.
  `109`: pulls begun with the intake at 66 °C after `108`'s 41 minutes
  standing, eleven of them, the meter high, 4,800–5,900 rpm by the
  intake air:

  | intake air | seconds, knocks | before release 3's row, a 10 s |
  |---|---|---|
  | under 12 °C | 3.9 s, 0 | 0.11 |
  | 12–20 °C | 25.5 s, 0 | 0.97 |
  | 20–30 °C | 25.8 s, 1 | 2.92 |
  | **30 °C and over** | **18.0 s, 0** | **9.84** |

  **The band the row was lowered most for is read for the first time and
  held**; the one knock on cylinder 3 at 5,673 rpm in 4th, 21.5 s into a
  pull. Three more at part throttle (2 twice at 1,400–1,900 rpm pulling
  away in 60 °C air, 4 once at 3,232 rpm) — **`103`'s spell on 2 in 5th
  at 3,000–4,000 rpm did not come back**. Fits *the owner's* own words at
  the car: a few knocks, far fewer than the other day. Eighteen seconds,
  one drive; he watches it on the MFD. **Not a rate held to his 0.3 a
  10 s** (the audit, 27/12): under the 40 s a row is judged by, over
  several engine speeds, and no knock in 18 s leaves up to 1.66 a 10 s
  (one-sided, 95 %).
- **The display's two drives of 22/12** (`display.csv`; the MFD in, no
  capture): **Knocks 7 on each**. The first held a full-throttle pull
  (*the owner*; Air 91.65 g/s, 164 Nm and 92 kW at most) with nothing
  retarded in it (PullRetard and DrvRetard 0.00), the second none
  (*the owner*; Air 35.31 g/s at most, DrvRetard not known) — so the
  fourteen came outside a pull, at part throttle, their engine speed,
  load and cylinder kept by nothing (`../proposals.md` C26, E12). **S4's, not a symptom of its
  own** (*the owner's decision*, 22/12). Fault 0 on both. Against the captures:
  `103` 28 at part throttle by the tool (three or four knocks and a
  stored value, *`103`'s spell read step by step*, above), `109` three, `101` two, none on `94`,
  `97`–`100`, `102` and `107`.
- **The display's drive of 23/12, on release 9** (`display.csv`; no
  capture): **DrvRetard 9.00 °CA on cylinder 2, Knocks 3** — a drive with
  a full-throttle pull in it (Air 92.90 g/s, 168 Nm and 92 kW at most),
  the last pull's retard nought. The largest the display has shown (3.00
  twice, 0.00 once), and what `99` had on the same cylinder, where half of
  the 9.0 was a stored value put back, which DrvRetard takes in and Knocks
  does not. The spark at full throttle is release 3's, untouched since;
  the engine speed, the gear and the air it came in are kept by nothing.
  One drive; watched on the next ones.
- **3rd against 4th** (23/12, *the owner's*: in 3rd it hardly knocks; *measured*
  on `91`–`101`, before release 3's row, full throttle at 4,800–5,900 rpm in
  intake air under 20 °C): **3rd 50 s and one knock, 4th 135 s and six, 5th
  225 s and twelve — 0.2, 0.45 and 0.53 a 10 s**. In 4th one knock came in the
  99 s of the pulls' first five seconds and twelve in the 196 s after; in 3rd
  a pull is over by then. So the spark is found in 4th (`plan.md`).
- **How far from the best the spark stands** (23/12, `ecu/sparkmap.py best`;
  *read in the code and the maps*, the ECU's model and not a torque measured
  here): at full throttle on release 9 and 10, in intake air of 5 °C, 4 steps
  after the ECU's best at 3,300 rpm, 7 at 4,000, 9 at 4,300, 8 at 4,600 and
  5,000, 7 at 5,400, 4 at 6,000; in air of 35 °C 12 at 4,600 and 15 at 5,000.
  Four steps earlier in cold air bring 0.4 / 1.0 / 1.4 / 1.2 / 1.2 / 1.0 /
  0.4 %. **The bus agrees**: a knock's four steps of retard cost 3 to 4 bits
  of about 187 (`97`–`101`; release 3's row not in them), which is what the
  curve gives from there; from the best itself it gives under one. So spark
  taken off for the knock does cost torque here, about 1 % for four steps in
  cold air and 2 to 3 % for as many more in warm. **At a load `A6` of 100 to
  110 nothing is left to gain** (at the best or two steps before it at
  4,000–5,400 rpm), at 120 one or two steps. **What a row can take back
  within the rule is `plan.md`'s to find.**
- **The row at 5,000 rpm before the fit** (17/12 night;
  `knockscan.py --cells` log by log, 003.4's median by a scratch
  script, not kept): at 4,800–5,300 rpm and full throttle the six
  logs with 020 and 003 before the throttle model's fit hold **95 s
  and ten knocks, every one on field 4 (cylinder 2) — 1.0 a 10 s**,
  at a spark of 22.5° on four of them (`step2c` 7 s 1, `step2-home`
  23 s 1, `step4` 3 s none, `step5a` 43 s 5) and 23.3–24.8° on two
  (`step6b` 9 s 1, `step5b` 10 s 2). `gate`, at 24.8°, **49 s and
  five: one on field 1, one on field 2, three on field 4**. So the
  knock on this row is **older than the corner and is cylinder 2's**
  — about one a 10 s of full throttle at the original map's spark;
  what the corner's +2.3° added there is the knock on cylinders 1
  and 3, one each (*reasoned*: two events). Cylinder 2's own rate is
  not shown to have moved (3 in 49 s against 10 in 95 s).
- **The pulls 020 never rode, read from the bus** (18/12, *the owner's*
  request; `tools/knockbus.py`: 0x280's b4 − b1 frame by frame, one
  cylinder's retard a frame that stands over both its neighbours, in
  **bits** of the ECU's torque byte — about °CA at 4,700–5,900 rpm on
  the images of 17/12, more bits a degree the further the spark stands
  from the ECU's optimum; a retard that grows by two bits counts as
  another knock; no cylinder named; `ecu/README.md`, *The torque bytes
  of 0x280*. Beside 020 on `86`–`88` it has a knock in 12 of the 13
  pulls 020 shows 1.4 °CA or more in and in none of the 33 clean ones;
  on the original's spark it is blind from about 5,900 rpm. **The
  converter shows the same from its version 3.0** — `PullRetard`,
  `DrvRetard`, `DrvKnocks`, flashed 19/12; canfuel's
  [`frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md), *The knock control's retard through a pull*.)
  Every pull of `42`–`88`, 442 of them, each read from a second of
  full throttle on; a pull's state — the load on its cap or not — by
  `changecheck.py`'s rule on b7 wherever it holds two seconds in 3rd
  or 4th at 3,500–5,300 rpm (a scratch scan over `knockbus.scan()`,
  not kept):
  - **The low state knocked: the cap's extra spark was taken back.**
    On the images of 12–16/12 (`67`–`84`: the original's spark at
    full throttle, five days' weather) **a retard in 28 of the 33
    pulls on the cap and in 6 of the 40 at the true load** — 1.55
    against 0.34 knocks a 10 s; at 4,800–5,300 rpm 2.2 against none
    in 79 s, at 5,300–5,900 1.9 against 0.8. On the original itself
    (`42`–`66`) 45 of 66 against 19 of 38. **`81`, every classed pull
    on the cap** and the spark 3.5–5° earlier than the map at the
    true load (C46, *The pulls after the fit*): **a retard in 14 of
    its 16 pulls, 40 knocks in 211 s**, 2 to 6 bits; `83` and `84`,
    the same image at the true load: none in 7 pulls, one pull in 7.
    So what was left open there — whether the knock control allowed
    the low state's spark — is answered: **it did not**; and what the
    two states' 020 showed on four drives against four (*Against the
    meter's two states*, above) stands on 73 pulls of one week.
  - **The fitted model, drive by drive** (every classed pull at the
    true load). **`85`** — the fit alone, the original's spark, 020
    not logged — **a retard in 10 of 26 pulls, 14 knocks in 335 s**:
    5 at 4,800–5,300 rpm (0.4 a 10 s), 2 at 5,300–5,900, **7 from
    5,900 rpm in 36 s**, the largest 8 bits at 5,350 rpm — the top
    knocked before the corner was put there. `86` (`gate`) 8 of 16
    pulls, 14 knocks in 164 s (at the top a floor: 4 from 5,900 rpm
    where 020 has twelve). **`wot3`'s two drives (`87`, `88`) 4 of 31
    pulls, 8 knocks in 401 s: none from 5,900 rpm in 72 s, none under
    4,800 in 122 s**, five on the row at 5,000 rpm in 84 s, all on
    `88` — three retards, two of them grown in two steps, where 020
    has two knocks and a value put back.
  - **The large retard as the plate opens has faded since 17/11.**
    Ten bits and more, to 26 — a stored retard put back as the
    full-load region is entered (*reasoned*: `ecu/README.md`, *Knock
    control*, *It remembers by region*; 14 of the 18 stand in the
    first half second read, one more as the engine crosses 5,000 rpm,
    a region's edge; all at 4,200–5,500 rpm): **16 of 88 pulls on
    eight of the nine drives of 3–17/11** (`42`–`54`; `54` alone
    seven), **2 of 62 on 26/11–2/12** (`55`–`62`), **one of 219 on
    8–16/12** (`80`, 10 bits at 4,760 rpm), **none of 73 on the fitted
    model**; at the true load alone 8 of 31 pulls to 2/12 and none of
    88 since, so not the load's state. 020 has the same (the table
    above: field 4 to 9.0–12.7 °CA at 3,000–4,700 rpm on the drives to
    2/12, to 2.2 on 10/12; under 4,800 rpm one knock in 13 minutes on
    `gate` against 5.4 a 10 minutes on the logs before). **What it
    went with is not known**: the frost (daily means of 2–7 °C on the
    drives to 17/11, under zero from 24/11 to 2/12 — but `86`, at
    5–10 °C again, holds none in 16 pulls); the repairs in between
    (the probes' sockets, the earth point C on 4/12, Step 1 on 8/12);
    the battery off, the ECU unplugged or written every day or two
    from 4/12, each emptying what the control keeps by region — which
    on 3/11 did not stop `42`, the first drive after the write,
    holding two within the hour; and from `85` the fit. **Whether it
    is back once an image has stayed for weeks, the display's
    `DrvRetard` would show with no VCDS.**
- **Not the rev limiter** (12/11): the retard starts at 5,300–5,500 rpm
  while the engine still climbs freely, comes cylinder by cylinder in
  0.75° steps, and the limiter sits at about 6,300 rpm.

**What cylinder 4 gives under load, from the bus** (12/11 night;
`tools/drivescan.py`): **4 gives 2–4 % of a stroke less than 1** — the
two cylinders the crank wheel reads alike — from 1,600 rpm up, at every
load from part to full, on every drive since 24/9; at part load too,
where 020 reads no retard. At idle 1 less 4 about +3 to +5 % since the
VW leads (+10 before; S1, *The long view of 1 and 4*).
**The ECU's own roughness says the same** (*owner*, 19/12: on the
converter's 3.0 "4 is the weakest in Rough at part throttle"; *measured*
on the frame 0x6B0, `ecuframe.evaluations()` by engine speed and `A6`):
202's mean by cylinder, higher rougher, on `91` — at a standing idle 1
+0.11, 2 −0.60, 3 +0.21, 4 +0.20; at 1,000–2,000 rpm under load 60 1
+0.38, 2 −0.72, 3 −0.29, **4 +0.52**; at 2,000–3,000 rpm 1 +0.37, 2
−0.87, 3 −0.42, **4 +0.89**, and at load 60–100 **4 +1.17**; at load 100
and over 1 −1.97, 2 −1.28, 3 +1.39, 4 +1.66. `90` the same at part load
(4 +0.90 to +1.50, 2 −1.1 to −1.5). The ECU reads its segments through
its own learnt wheel adaptation, so this is a second instrument, not
the same arithmetic as `drivescan.py`'s; it names 4 the roughest off
idle and 2 the calmest, as the bus has had it since 24/9. *Not a new
symptom* (the cloud's view, put to the owner 19/12).

**The whole range on the frame — eleven drives, and the overrun** (22/12;
*the owner*: on the MFD 4 reads the roughest under load on today's
drives — `display.csv`, 13:47, driving: 1 +0.17, 2 −1.38, 3 +0.42, 4
+0.86, 2 not once over nought on the drive to then — and the whole
engine is to be read, not the idle alone. *Measured*: one evaluation a
batch from 0x6B0 on `91`, `94`, `97`–`103`, `107` and `109`, warm, by
engine speed and `A6`, by a scratch script on `ecuframe.read_both()`,
not kept; **`tools/enginemap.py` since 28/12**, run with every capture, which
gives `109`'s part of the tables below to the figure). **As a series** (28/12;
`changecheck.py`'s `map_d14` and `map_d32`, the two contrasts of *What the wheel
cannot make* at `A6` 40–90 and 2,000–3,500 rpm, every capture with the frame): 1 less
4 −0.81 to −1.03 and 3 less 2 +0.39 to +0.81 on the sixteen captures to `122`, **−1.30
to −1.89 and +0.84 to +1.11 on the fourteen from `121` and `123` to `146`** — the step
is the night of 23–24/12, the fuel by cylinder found by driving and in the maps since
(*Release 11 read*, below: 4's roughness follows the fuel it is given), no drift
before it or after. **With the fuel cut — nothing burning — the ECU's roughness
reads the same four figures on every drive**, 1 and 4 over nought, 2
and 3 under, growing with engine speed (the median of 9 to 11 drives,
each within 0.3 of it to 4,000 rpm, 0.5 above):

| overrun, `A6` under 20 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1,600–2,000 rpm | +0.47 | −0.58 | −0.54 | +0.53 |
| 2,000–2,500 | +0.63 | −0.75 | −0.67 | +0.74 |
| 2,500–3,000 | +0.84 | −0.99 | −0.88 | +1.01 |
| 3,000–3,500 | +1.14 | −1.27 | −1.10 | +1.25 |
| 3,500–4,000 | +1.27 | −1.48 | −1.25 | +1.42 |
| 4,000–4,500 | +1.24 | −1.56 | −1.31 | +1.58 |
| 4,500–5,000 | +1.07 | −1.41 | −1.14 | +1.47 |

**So part of what the display's Rough shows off the idle — 4 high, 2
never over nought — is the pair 1 and 4 against the pair 2 and 3, and
it is there with no combustion at all**: the two halves of the crank's
wheel, which band 1 learnt (`Learn 11`) does not take out of the words
0x6B0 carries (*reasoned*: where the learnt correction enters `CBF0`–
`CBF6`, and whether the bands above 2,520 rpm are learnt, is not read —
the frame carries band 1's bit alone; `../proposals.md` C25). **The
pair's term is no constant to take off**: half of (1 + 4) − (2 + 3) is
+1.4 on the overrun at 2,000–2,500 rpm and +0.6 to +0.8 at `A6` 40–90,
+2.7 at 3,500–4,000 rpm on the overrun and −0.8 to −1.2 at part load
there — so one cylinder against the other pair is not read off it at
all, on the display or here.

**The pair's term with the fuel counter standing, and at the idle**
(22/12, *the owner's* question whether nought is the trim's right
target when 202 reads 1 and 4 over nought with nothing burning; a
scratch script, not kept: the evaluations with 0x480's fuel counter
still for a second round them, warm, the car moving; the same eleven
drives). (1 + 4 − 2 − 3) / 4, the drives' median:

| engine speed, rpm | 1,400–1,600 | 1,600–1,800 | 1,800–2,000 | 2,000–2,250 | 2,250–2,500 | 2,500–2,750 | 2,750–3,000 | 3,000–3,500 | 3,500–4,000 | 4,000–4,500 |
|---|---|---|---|---|---|---|---|---|---|---|
| the pair's term | +0.49 | +0.63 | +0.61 | +0.71 | +0.88 | +1.06 | +1.15 | +1.32 | +1.47 | +1.52 |
| drives | 4 | 8 | 11 | 11 | 11 | 11 | 10 | 10 | 10 | 10 |

**One figure on every drive** — each within 0.03 to 0.05 of the median
to 3,000 rpm, 0.1 to 0.25 above — **and nothing inside the pairs** (1
less 4 −0.04 to −0.11, 3 less 2 0 to +0.07 to 3,000 rpm): the crank
wheel's two halves, the alternation the bus's engine speed carries at
0.217 % (`cylscan.py --wheel`; *What `IdleHealth` is made of*: about 8
of a grade). It stands through band 1 (1,520–2,520 rpm) with the band
learnt: the learning does not take it out of these words.
**At the idle it is not read**: there is no fuel cut under about 1,400
rpm. Three ways to it: the law through the bands to 3,500 rpm, the
engine speed to the power 1.28, gives **+0.22 at 790 rpm** (a straight
line through nought from the lowest band +0.26, the square +0.14); and
the ECU's roughness against the mark's level, which has the wheel taken
out — at equal roughness 1 and 4 stand 1.2 points of level over the
four's mean and 2 and 3 as much under on the 26 pieces of `97`–`103`
(S1, *The ECU's roughness is each cylinder's level*), 1.4 to 1.6 on
`108`'s trimmed stop: **+0.12 to +0.16** of the ECU's unit. **So at the idle 202 reads 1 and 4 about
0.15 too rough and 2 and 3 as much too smooth** (0.12–0.22) — a
quarter to a third of what the bus's speed carries there (5.0 points of
level). What that does to the trim: S1, *The target, were it the
wheel's*.

**By the code** (22/12 evening; `../../ecu/README.md`, *Misfire
detection*, *Where the wheel's correction enters*): **on the fuel cut
the ECU stores each segment's time as measured** (`0x0DDE3`), because
the cut is where it learns the wheel; with the fuel on it stores the
time corrected. So the table above is the wheel uncorrected, as the
code means it — which is why it stands through a learnt band — and it
is no measure of what the trim or a count works on. **With the fuel
on** (eight drives, a steady light load, the pedal held within three
counts for a second, `A6` 35–70; a scratch script, not kept) the same
term reads **+0.36 at 1,520–2,000 rpm, +0.33 at 2,000–2,520, +0.25 at
2,520–3,000, −0.13 at 3,000–3,520, −0.63 at 3,520–4,000** (the cut's
beside them +0.62, +0.81, +1.09, +1.35, +1.48): a half to three
quarters taken out at the speeds a count is made at, and past 3,000 rpm
the sign turned — the correction's or the engine's, not told apart.
Of the three ways to the idle above, the law through the bands rests
on the cut's figures and falls; **the 0.12 to 0.16 from the mark's
level, read with the fuel on, stands alone**. *Not on the bus*: which
of the bands above 2,520 rpm are learnt (the frame carries band 1's
bit; a band not learnt runs on band 1's correction).

**What the wheel cannot make** — 1 less 4 and 3 less 2, each pair on the
same teeth (within 0.2 of nought on the overrun to 4,000 rpm, 0.4
above); units of roughness, the median of the drives, each drive within
0.2–0.4 of it:

| engine speed | 1 less 4, `A6` 40–90 | 90–130 | 130 and over | 3 less 2, `A6` 40–90 | 90–130 | 130 and over |
|---|---|---|---|---|---|---|
| 1,600–2,000 rpm | −0.4 to −0.9 | | | +0.3 to +0.8 | | |
| 2,000–2,500 | −1.0 | −1.5 to −2.0 | | +0.6 to +0.8 | +1.3 to +1.9 | |
| 2,500–3,000 | −0.8 to −1.1 | −1.4 to −2.1 | −2.6 | +0.5 to +0.7 | +1.3 to +2.1 | +2.4 |
| 3,000–3,500 | −0.8 to −1.2 | −1.8 to −2.6 | −2.8 | +0.5 to +0.9 | +1.6 to +2.5 | +2.5 |
| 3,500–4,000 | | | −2.9 | | | +3.3 |
| 4,000–4,500 | | | −3.8 | | | +3.7 |
| 4,500–5,000 | | | −4.3 | | | +2.9 |
| 5,000–5,600 | | | −4.7 | | | +2.7 |

**4 is rougher than 1 and 3 rougher than 2 under load on every one of
the eleven drives, more with more load** — the two contrasts and the
signs `drivescan.py` had in November from the bus's engine speed.
**The fuel split has not moved them** (*measured*, `drivescan.py`
again, per cent of a stroke at b7 45–90 and at 140 and over, the median
of the cells — a stroke's work, so the signs are the other way round
from the roughness): on the factory's rows from 1,480 rpm, which fed 1 and 4
(`66`, `75`), 1 less 4 +2.9 and +1.8 %, 3 less 2 −3.4 and −3.3 %; on
`fuel34b`'s, which feed 3 and 4 (`91`, `107`, `109`), **+1.9 and +1.4
%, −2.6 and −3.9 %** — 2.3 % of fuel taken from 1 and given to 3 moved
each contrast under one point at part load, inside what the cells
differ by (0.5–1.5), and at full load not at all. *Reasoned*: under
load a cylinder's work is its charge of air; near lambda 1 fuel moves
it little, so **no fuel cell makes up 4's or 3's two to four per
cent** — the maps from 1,480 rpm are for each cylinder's mixture, not
its work (the fuel at part throttle, `plan.md`). **Read with care at the top**
(*general*): 3 and 4 are neighbours on the crank and fire one after
the other, and a figure that grows with load and engine speed on two
neighbours is also what the crankshaft's twist gives a wheel read at
one place, with the four cylinders' work the same; at part load and
1,600–3,000 rpm, where the twist is small, the contrasts are a half to
one unit. What the crank cannot say, the knock control says in part (2
the cylinder that knocks, 4's field almost never moving: the best
filled against the least), and the front probe by cylinder off the
idle says for the mixture (*The mixture by cylinder off the idle*,
below). **Not a new
symptom** (*the owner's decision*, 22/12): the same observation as
19/12's, S4's own third part.

**The mixture by cylinder off the idle** (23/12, for *the owner's*
question whether `../proposals.md`'s F8 could serve C23; `102`, `103`,
`107`, `109`, `115` and `116`, 38 minutes steady on the lambda loop at
1,500–3,600 rpm; `tools/probedrive.py`). The front probe at every
conversion (0x6B3) read against the engine's cycle as at the idle (S1,
*The mixture by cylinder, from the front probe*), the phase kept through
the drive by the ECU's own cylinder counter. The first try, 22/12, took
the size of two-second pieces and found the noise; added up with its
sign over minutes **the ripple is there on every drive** (*measured*):

| mV, error 0.4–2.4 | `A6` 30–40 | 40–50 | 50–60 | 60–75 | 75–95 | 95–130 |
|---|---|---|---|---|---|---|
| 1,500–1,900 rpm | 6.7 | 12.3 | 13.1 | 14.1 | 12.9 | |
| 1,900–2,200 | 5.7 | 9.6 | 10.5 | 11.8 | 10.1 | 8.7 |
| 2,200–2,600 | 3.4 | 5.8 | 8.5 | 9.7 | 7.8 | 5.6 |
| 2,600–3,000 | 1.6 | 3.6 | 5.6 | 6.0 | 6.2 | 4.4 |
| 3,000–3,600 | 0.3 | 2.4 | 4.9 | 4.5 | 5.4 | |

(46 to 80 at the warm idle; 0.1 to 3.8 at 0.8 of the frequency beside
it.) Its angle turns with the load and the speed as a volume of gas on
its way to the probe makes it, one law on every drive.
- **It is the maps' own** (*measured*, by that law): 3 and 4 are fed 0
  to 4 steps of 1/128 over 1 and 2 there, and the ripple follows those
  steps. ~~**What the engine adds is about a step**: 1 less 4 −0.4 to
  −0.8 (±0.3), 2 less 3 +0.6 to +0.7 (±0.2), whichever lag the probe is
  given; `116` alone −1.2 to −1.8 and +0.8 to +1.1 (±0.5 to 1.2).~~
  *Corrected by the search of 23–24/12, next: these captures moved both
  contrasts together, and one gain was taken for the two.*
- **The check**: a step's angle carried back to the idle by the law
  stands 7 to 23° from the one fitted on the idle's bytes, which this
  reading does not use. The cylinders are named right.
- **At the idle 4 reads 4 to 5 steps richer than 1 at equal bytes; off
  it** ~~about one~~ **three to four** (next).
- **3 is not lean of 2 by more than a step off the idle either.** What
  it gives short under load (3 less 2, below nought on every drive) is
  no want of fuel.
- **Not read**: the pair 1 and 4 against 2 and 3; full throttle, open
  loop; the two contrasts' gains apart, since the maps moved both
  together.

**Found by driving, and what it corrects** (the night of 23–24/12, `120`–`130`,
release 10; the `part` cells of each cylinder's factor moved over CAN, held in
5th at 65–85 km/h; 2,000–2,700 rpm at `A6` 40–75; `tools/tunestep.py`, the
sizes by scratch scripts). *Measured*, the front probe's ripple once a cycle
as it stands at 2,350 rpm and `A6` 57, on 1 / 2 / 3 / 4:

| steps added over the maps | capture | s | ripple, mV | level by it, 1 less 4 / 2 less 3 |
|---|---|---|---|---|
| nought | `120` before its pulls | 243 | 9.98 ± 0.60 | −6.7 / −3.0 |
| +1 / +2 / −1 / −2 | `121` | 253 | 5.83 ± 1.00 | −3.7 / +0.1 |
| nought, after pulls | `122` | 184 | 9.81 ± 0.82 | −6.5 / −2.8 |
| +1 / +2 / −1 / −2 | `123` | 300 | 5.67 ± 0.44 | −3.6 / +0.1 |
| +3 / +4 / −3 / −4 | `124` | 262 | 8.04 ± 0.96 | +0.4 / +4.1 |
| +3 / +1 / −1 / −4 | `125` | 290 | 2.12 ± 0.48 | +0.4 / −0.9 |
| **+3 / +2 / −1 / −4, kept** | `130` | 202 | **0.50 ± 0.44** | **+0.3 / +0.1** |

- **The four burn alike there now**: a twentieth of the ripple is left, and
  that needs no law of the probe to be said.
- **The two contrasts do not make the same ripple** (*measured*, by the sizes
  alone, which no age of the probe's sample changes): a step of 1 less 4 1.55
  mV (1.28–1.62), a step of 2 less 3 2.01 (1.78–2.18), 20° off the quarter turn
  between them. With one gain for both the seven sizes do not fit (χ² 8.6 for
  0.1). The tool's law had one, a quarter too large for 1 less 4: it said −3.8
  where the cylinders stood 6.7 steps apart, asked for too little and stopped
  as it was meant to. **Put right the same day**; by it the captures before
  read −5.5 to −6.0 (`103`, `107`, `109`, `116`), the same story from drives
  the new gains were not made of.
- **What the engine itself adds**: **1 less 4 −3.65 steps (−4.15 to −3.50), 2
  less 3 +0.06 (−0.26 to +0.22)** — 4 burns some 2.9 % richer than 1 at part
  throttle for the same fuel, 2 and 3 alike. At the idle it is 4 to 5 steps.
  So the difference is there **at every speed read**, and the argument of 23/12
  against injector 4 (H7) falls with the figure it stood on.
- *Reasoned*, **less air into 4 fits best**: the same fuel on less air burns
  richer **and** gives less work, and 4 gives 1.4 to 2.9 % less work than 1
  under load on every drive (above); an injector that flows 3 % more
  would make 4 richer and, near lambda 1, no weaker. Not told apart by
  anything read. For the engine's evenness it is all one: the fuel is level.
- **Not explained**: the ripple's angle turned by 21 to 38° on `121`–`123`
  against `120`, `124` and `125`. The probe's sample is some milliseconds old by
  the A/D scan's place — 3 ms after every key-on on `102`–`116`, slipping once
  the engine has passed about 5,000 rpm (`109`: 3 to 6 or 7) — and at the most
  that makes 21° of it; the frames of `-tel9` do not send the place. The purge
  valve is not it. Release 11 sends the place again (0x6B6's page 9; on `132` the sample 2 ms old in 52 %
  of the passes, 8 ms in 27 %).

**Release 11 read** (`132`, 24/12 night: the correction's fuel now in the maps,
nothing added over CAN). *Measured*:
- **The mixture is level**: 1 less 4 +0.1 ± 0.3, 2 less 3 −0.2 ± 0.3 of a step
  over 354 s in 5th; the engine's own part −3.4 ± 0.3 and −0.3 ± 0.3
  (`probedrive.py`), as the search gave it.
- **Cylinder 4 pays for it at a light load** (moving, `A6` 22–48, 2,000 rpm and
  over; the ECU's roughness and its counts, scratch scripts). 4's mean roughness
  by the fuel it was given there:

  | steps on 4 | captures | 4's mean roughness | evaluations of 4 at 4 units and over, a 1,000 | counts on 4 | on 1 | min |
  |---|---|---|---|---|---|---|
  | nought | `97`–`122`, seven read (not `103`) | 0.50 to 0.71 | 1 to 10 | 29 | 14 | 35 |
  | −2 | `121`, `123` | 0.92, 0.83 | 3, 6 | 1 | 0 | 5 |
  | −4 | `124`, `128`, `130` | 1.05, 0.75, 1.09 | 5, 12, 9 | 9 | 1 | 9 |
  | **−4, in the maps** | **`132`** | **1.15** | **20** | **14** | 1 | 4.4 |

  (`121` is not in the first line, `122` is; `103` read the four in another
  pattern, 4 at −0.10. The minutes and counts are of every drive on that fuel,
  `101`, `103`, `125` and `129` with them.) **The mean is
  the firm part: it follows the fuel step by step.** The counts are not — six of
  the 14 fell within 5.3 s at 45 km/h and 2,240 rpm — and `132` was driven
  mostly with the A/C on, though 4 read 1.32 before it came on too.
- *Reasoned*: 4 on the same mixture as the others gives less work, which is what
  *less air into 4* says and an injector that flows too much says less well: that
  one would be put right by less fuel. **It supports that reading (H2), and
  no rank moves on one drive.** Under load (`A6` over 48) one misfire was
  counted in 12.4 minutes. Whether 4 should get a step or two back at a light
  load was `../proposals.md` C41; a little went back in release 13 (`plan.md`,
  *Release 13*, 5; *Release 13's drive*, below).
- **Most of `132`'s counts on 4 are the closed throttle's flag's, not the
  cruise's** (24/12; *measured*): of its sixteen off the idle twelve came within
  0.4 s of a closing, five of them in five seconds of the flag's chatter at about
  2,235 rpm and `A6` 32–35; two at a steady pedal. And over ten drives 4's mean
  roughness follows the fuel it is given (r −0.83, about 0.1 of a unit a step)
  but its counts do not: 1.1 a minute before, 1.0 on four steps less *(ten drives; on 45 the weak strokes do follow it:
  *Cylinder 4 at a light pedal, by the fuel it is given*, below)*.
- **The spark** at the pull in 2nd within a step of the map less the intake
  air's from 4,200 to 6,100 rpm, no knock (4.7 s, 14 °C). **Two knocks on 1**, 4.5
  °CA each, 0.3 and 0.5 s into a pull in 3rd (4,077 and 4,105 rpm, `A6` 148 and
  146, 14 °C), at 18.75 °BTDC: at most one step more than release 10 gave there.
  1 knocked once in the four captures of the search, 2 ten times. Half a second
  judges no row.

**Release 12's first pulls** (`134`, 25/12 night; release 11's maps, the intake at
10–12 °C; `ecuframe.py --knocks`, `knockbus.py`, `tipinscan.py`). *Measured*: five
pulls at full throttle, 2nd to 5th, to 6,160–6,375 rpm, 35 s in all; **one knock, on
2, +3.0 °CA at 5,040 rpm in 5th, 5.4 s into the pull** (`A6` 142), and two stored
values put back. Full throttle at 4,800–5,300 rpm in 5th 8.0 s; at 4,800–5,900 rpm
under 12 °C 25.6 s with the one knock. With the search's 63 s at that row's one step
(*The spark over CAN*, below) one knock in some 71 s, 0.14 a 10 s, inside his limit
of 0.3 — too few seconds to say more. b7 at full throttle 191 at 4,500 rpm: the air
mass meter's state high. Five reopenings, none slow (the longest 0.15 s). **The knock
in warm air, the plan's question, was again not driven**; it was on `136`, next.

**Release 12's drive** (`136`, 25/12 late night; release 11's maps; `ecuframe.py
--knocks`, `tunestep.py`, `tipinscan.py`, scratch scripts). Eighteen pulls. *Measured*:

| full throttle at 4,800–5,900 rpm, the intake air | s | knocks | a 10 s |
|---|---|---|---|
| under 12 °C | 174.5 | 17 | **0.97** |
| 12–20 °C | 57.9 | 1 | 0.17 |
| 20–30 °C | 18.1 | 0 | 0 |
| 30 °C and over | 7.1 | 0 | 0 |

- **All of them on 2 and 3**, twelve and seven with the one at part throttle (2, 2,576 rpm,
  `A6` 68); 1 and 4 none. 3 to 4.5 °CA at a time, one cylinder, put back within seconds.
  At 4,300–4,800 rpm none in 96 s.
- **Warm air is answered**: no knock over 20 °C, 25 s of it at the row and the pulls after
  the quarter of an hour's idle — the prediction of release 11 borne out as far as so few
  seconds say.
- **The row at 5,000 rpm is over his limit of 0.3 on this drive** (0.62 a 10 s at
  4,800–5,300, `tunestep.py`: go back a step), **on the spark that had not been**: 22.5°
  there as on `94`, `97`, `98`, `107` and `134`, and at 5,300–5,900 rpm 24.0° for the 25.5 to 27
  of those. Under 12 °C at 4,800–5,900 rpm: 2 knocks in 188 s on `94`–`101`, none in 82 s on
  `102`–`116`, 3 in 88 s on `120`–`130`, 1 in 27 s on `134`.
- **Not the mixture**: the front probe 0.88 V at full throttle, the injection for the air as
  on every drive before (388.6 for 387 to 390), and the maps feed all four alike there from
  4,000 rpm. Fuel is no answer.
- **What was different**: the largest charge on file, 529 mg a stroke for some 500 (`A6` 144
  for 140), and the hottest oil, 112 °C behind the last pulls (`81` had
  111, three more 110; 107.4 was the warm stop's highest, itself the highest of its kind); one pull of 93 s in 5th — but the rate is 0.7 to
  0.8 in a pull's first twenty seconds already, 1.3 after forty. `120` had such a charge
  and 2 in 73 s. The tank was
  filled between `132` and `134`, the same OMV MaxxMotion 100plus as always (*owner*), so the
  petrol is no suspect. *The owner*: the pulls were rather long that night. *Not known* which
  of the first it is; one drive.
- **The spark's step** (*by the ECU's own maps*): one back in the row at 5,000 rpm costs 0.3
  to 0.5 % of torque there. The knock control holds it meanwhile. **The step back is in
  release 13** (*the owner*, 26/12; *Release 13's drive*, below).
- **The mixture level in 5th**: 1 less 4 +0.1 ± 0.3, 2 less 3 0.0 ± 0.3 of a step, 422 s.
- **Cylinder 4 at a light load, the A/C off: the fuel's doing.** Its mean roughness 1.03
  units (`137` 1.01) where 1.0 to 1.3 was predicted for the fuel and under 0.8 for the A/C. At
  a steady open pedal, `A6` 22–48, 1,800 rpm and over, the closed throttle's flag clear a
  second and more (`closedflag.py`, which keeps the selection since 27/12): **five counts on 4
  in 1,282 s on the twelve drives before its four steps went (`97`–`120`), 24 in 898 s on the
  seven since (`128`–`137`)**; 16 of them `136`'s, in 469 s, mostly at 2,050–2,450 rpm and `A6`
  34–42; on the others one in all of it (cylinder 1, `101`). *(Until 27/12 this stood as 5 in
  838 s on six drives and 22 in 836 s on five, 15 of them `136`'s: a scratch script's that
  waited two seconds after the flag and whose drives cannot be named again — the audit's A020
  K03.2; the picture is the same.)* A little went back to 4 in release 13 (*the owner*, 26/12:
  +2 at a load of 36 and +1 at 43 from 2,000 rpm, taken from 1; `plan.md`, *Release 13*, 5; read next).
- **Twelve reopenings, none slow from 4,000 rpm; one slow lower down**: 2,031 s, 3rd, 0.93 s
  from 3,090 rpm, 8 % missing, the cap clear — the kind known from 2nd (`refuted.md` D20).
- b7 190 at full throttle: the air mass meter's state high. The air a stroke the highest of
  60 captures.

**Release 13's drive** (`140`, 26/12 evening; the row at 5,000 rpm a step back, cylinder
4 two steps and one richer at a light load; `ecuframe.py --knocks`, `knockbus.py`,
`tunestep.py`, `probedrive.py`, `tipinscan.py`, `closedflag.py`, scratch scripts). Six
pulls, four of them in 4th and 5th, two of 73 and 76 s in 5th, the intake air 24
falling to 10 °C. *Measured*, full throttle by the spark map's row:

| | s | knocks | a 10 s | of it under 12 °C |
|---|---|---|---|---|
| 4,300–4,800 rpm | 36.5 | 0 | 0 | |
| 4,800–5,300 rpm | 55.5 | 1 | 0.18 | **0 s** |
| 5,300–5,900 rpm | 94.0 | 3 | 0.32 | 26.4 s, 2 knocks |

- **Five knocks, two on 2 and three on 3**, 1 and 4 none: 3 at 5,403 rpm (15 °C), 3 at
  5,260 (12 °C), 3 at 5,818 and 2 at 5,862 (10 °C), all in 5th; and 2 once at part
  throttle (2,314 rpm, `A6` 71, 2nd). Three stored values put back.
- **The step back is in force and not judged**: the spark at 4,800–5,300 rpm 21.0° at
  the median for `136`'s 21.75, one knock in 55 s — but what was predicted is that row
  in air under 12 °C, and the drive has no second of it there: the first pulls came at
  24 to 13 °C. `136` had 11 knocks in 119 s there.
- **The row at 5,600 rpm, which release 13 left**: over `136` and `140` together 8
  knocks in 81.6 s at 5,300–5,900 rpm in air under 12 °C, about one a 10 s (0.42 to
  1.93 at 95 %), his limit 0.3. **They are three pulls' in all** (the audit's A020
  K04.1): `140`'s 26.4 s under 12 °C are the last seconds of one pull of 76 s in 5th,
  its two knocks 1.9 s apart at 73 and 75 s into it (3 at 5,818 rpm, 2 at 5,862);
  `136`'s six are two pulls', two at 26 and 34 s and four at 64 to 91 s of the pull of
  93 s, with two more pulls there clean. **`140` alone says nothing either way**: 2 in
  26.4 s is 0.09 to 2.74 a 10 s. The plan had said that row stays "unless a drive
  before then shows it needs one too"; two drives leaned that way, on a minute and a
  half. **No step is taken** (*the owner*, 27/12, after the night's pulls, next but
  one: the knock as it is is acceptable and watched); `../proposals.md` C59, closed.
- **The mixture level in 5th**: 1 less 4 −0.4 ± 0.3, 2 less 3 −0.4 ± 0.3 of a step, 376 s
  (`tunestep.py`: DONE).
- **Cylinder 4 at a light load** (a steady open pedal, `A6` 22–48, 1,800 rpm and over,
  239 s): **one count on 4, 0.25 a minute, for `136`'s sixteen in 469 s**, none on the
  others; **its mean roughness 1.00 units for 1.02** (the four −0.40 / −0.80 / +0.20 /
  +1.00), where 0.8 to 0.9 was predicted. At `A6` 48–110, 443 s: 1.25 for 1.14, no
  count. The counts as predicted on four minutes, the roughness not: two steps of fuel
  did not move it, where ten drives had it at 0.1 of a unit a step.
- **The pair by the front probe there** (`probedrive.py`; the ripple once a cycle, 1 and
  4): at 1,900–2,200 rpm 3.6 mV at `A6` 30–40 (0.7 on `136`), 2.2 at 40–50, 1.1 at 50–60
  (1.2); at 2,200–2,600 rpm 0.6, 2.8 and 1.3 mV. The mixture stands apart where the
  cells were moved and is level from `A6` 50, as built.
- **Six reopenings, none slow in 3rd and up** (the longest 0.13 s); **one slow in 2nd**:
  2,054 s, 1.05 s from 3,082 rpm, 9 % missing — the known kind (`refuted.md` D20).
- **The closed throttle's flag**: 14.8 flips a minute of driving, 0.88 episodes of
  chatter, the spark's step at a flip +0.75° over the cells moved; 32 fuel cuts, none
  at a held pedal; eight of the ECU's misfires with the car moving, six within 0.6 s
  of a flip.
- b7 189 at full throttle at 4,500 rpm: the air mass meter's state high, both pulls
  that read it.

**Release 14's drive** (`144`, 27/12 night; the spark 6° earlier at a light load and
given back in warm intake air, the trim's centre moved; no pulls asked, five driven;
`ecuframe.py --knocks`, `knockbus.py --gears`, `tipinscan.py`, `closedflag.py`;
*measured*). The intake air 12 °C and under through the pulls.
- **No knock at full throttle**: five pulls to 6,362 rpm, 27.8 s at 4,800–5,900 rpm
  in air under 12 °C and 9.5 s at 12 to 20 °C, none counted and no stored value put
  back.
- **One event on cylinder 2 at part throttle**, half a minute after the warm stop,
  the intake air 33 °C, 2nd gear, the pedal let go from a load of 63 to 80: +3.00° at
  2,480 rpm and `A6` 75 (the tool: a stored value put back), **+0.75° 1.8 s later at
  3,001 rpm and `A6` 52, the tool's one knock**, +1.50° 0.8 s after it (put back).
  After a write no cell holds a stored value, so the first rise may itself be a
  knock: not settled. It began at a load where the spark is release 13's; **in the
  cells release 14 moved, the load's column of 30, none.** The known kind (`103`,
  `140`: 2 at part throttle in 2nd).
- **The spark at a light pedal**: 31.5° for `140`'s 27.0 and 28.5 for 24.0 at 1,550
  to 2,700 rpm, 4.5° earlier, as built.
- **The closed throttle's flag** (D28, D19): 28.8 flips a minute of driving (`140`:
  14.8), 0.94 episodes of chatter; **the spark's step at a flip 0.0° over the cells
  moved** (692 flips, none of 6° and over), −0.75° at `A6` 26 to 30, +4.5° at 22 to
  26, the column left alone, +15° under 22; over 4,000 rpm no flip at `A6` 26 to 40;
  57 fuel cuts, none at a held pedal. At a steady light pedal, 578 s: the ECU's
  counts 0 / 0 / 0 / 2 on cylinders 1 / 2 / 3 / 4, cylinder 4's 0.21 a minute (`140`:
  0.25).
- **Five reopenings, none slow.**
- b7 188 at full throttle at 4,500 rpm: the air mass meter's state high.

**Release 15's drive** (`146`, 28/12 night; the trim's target alone changed, nothing off
the idle; no pulls asked, seven driven, 2nd to 5th, to 6,416 rpm; `ecuframe.py
--knocks`, `knockbus.py --gears`, `tipinscan.py`, `closedflag.py`; *measured*).
- **Three knocks, all on cylinder 2, each one step of 3°**: at full throttle in 4th at
  5,410 rpm, 9.3 s into the pull, the intake air 30 °C (straight after the first warm
  stop); in 5th at 5,419 rpm, 17.8 s into a pull of a minute, 14 °C; and in 2nd at
  2,364 rpm and `A6` 127 with the plate not yet wide open, 16 °C — the known kind
  (`103`, `140`, `144`). None on 1, 3 or 4, none at the idle, no stored value put
  back. At 4,800 to 5,900 rpm at full throttle: 54.8 s at 12 to 20 °C with one knock
  (0.18 a 10 s), 37.6 s at 20 to 30 °C with none, 16.2 s at 30 °C and over with one;
  57.6 s in 5th at 4,800 to 5,300 rpm with none. **Inside what was accepted** (two at
  full throttle in 96 s there; `136`'s was 17 in 175 s).
- **The closed throttle's flag** (D28, D19): 25.6 flips a minute of driving, 1.50
  episodes of chatter; the spark's step at a flip 0.0° over the cells moved (207
  flips, none of 6° and over); 25 fuel cuts, none at a held pedal; at a steady light
  pedal, 59 s, no count on any cylinder.
- **Seven reopenings, none slow in 3rd and up; two LEAN** — the lambda controller
  carried into the pull, one of them the hesitation the owner felt at 4th to 5th
  (D20).
- b7 184 at full throttle: the air mass meter's state high, on every pull read.

**The roughness by cylinder in a pull is the crank wheel's, not the burn's** (27/12
night, *the owner's* question off the live page: cylinder 2, and maybe 3, at some +3
units of the ECU's roughness in a pull — was that ever read, and would fuel for them
there let the spark come back, to the original's above 5,500 rpm at least; the ECU's
evaluations by engine speed with the pedal floored, released with the fuel on, and on
the fuel cut, `140` and `144` derived twice, the sums over 22 captures' pulls once;
scratch scripts; cylinders 1 / 2 / 3 / 4; *measured*, the reading *reasoned*).
- **With the pedal released, the fuel on and next to no load, the four's mean
  roughness is a pure pattern of the pairs, growing as the square of the engine
  speed** — `144`: −3.6 / +3.7 / +3.3 / −3.1 at 4,400–4,800 rpm, −4.9 / +3.9 / +4.2 /
  −3.8 at 5,200–5,600, −6.1 / +5.1 / +6.1 / −5.7 at 5,600–6,000; `140` alike — **and
  on the fuel cut it is turned round and small** (+1.7 / −1.8 / −1.5 / +1.5 at
  4,400–4,800 rpm). No burn does that: it is the wheel's learnt correction for its two
  halves, too large above the band it is learnt in.
- **At full throttle** on `144`: −2.5 / −1.6 / +1.6 / +2.6 at 5,200–5,600 rpm, −4.8 /
  +0.8 / +4.0 / +0.2 at 5,600–6,000, −7.7 / +4.1 / +6.7 / −3.2 at 6,000–6,400 — the
  pairs' pattern with the burn's on top. **Of the four only 1 less 4 and 3 less 2 can
  be read there**; "2 at +3" on the page is mostly the wheel's.
- **Nothing is counted**: the ECU's misfire counts at full throttle 0 / 0 / 0 / 0 in
  2,575 s over 22 captures.
- **Fuel for 2 and 3 at full throttle** (*the owner's* idea): the four stand on 132
  from 4,000 rpm already (release 9 on), and who knocks did not change with it — 2
  had 62 % of the knocks before and 57 % after, the sum 5 / 44 / 27 / 0; the main
  spark map is at or over the original's to about 5,900 rpm and under it only in its
  rows of 6,200 and 6,520 rpm (capped 17/12 for 3's knock); the fuel cell's whole
  reach over CAN, 7 steps or 5.5 %, is worth about one step of spark, 0.1 to 0.3 % of
  torque (*reasoned*); a test over CAN (`ecutune.py --cell "fuel 2 high=N"`) wants 370
  to 740 s of full throttle an arm. **Not worth an image by this reading**, and the
  idle's twin cannot answer a pull. He took it up all the same, 28/12 (it was C69),
  had the pulls asked as a model the same day (below) and **closed it on their
  answer: the fuel at full throttle is not changed** (`../proposals.md`, *Declined,
  settled or tried*). The page's four rows say nothing of a cylinder in a pull, and stay as they are (E12, closed 30/12).

**A pull's roughness read again 28/12, at his question** whether a pull's roughness is counted at all, and
whether it is more than the cylinders' unevenness (*measured*, scratch scripts;
cylinders 1 / 2 / 3 / 4):
- **It is counted.** Detection was counting in 92 to 100 % of `146`'s 711 evaluations
  with the plate open, by band of engine speed; the threshold there is some 33 to 34
  units where the idle's is 4 to 5, and the nearest any cylinder came, to 5,200 rpm, was 33 % of it.
- **The short stretches that stand out are the pedal's opening.** Over `136`, `140`,
  `144` and `146`, 17 of 17,944 cylinder readings from 3,600 rpm stood 6 units and more
  over the cylinder's own mean: 5 / 4 / 1 / 7, **15 of them within a second of the
  plate opening**. Those listed there were read with detection held back, as its gates
  on a change of load and speed do.
- **Beside the wheel's pattern a steady difference stays**: at 4,000 to 5,200 rpm 1
  less 4 at −3.9 to −4.9 and 3 less 2 at +3.1 to +4.1 on twelve captures from `94` to
  `146`, across the images' changes. So **by this 4 and 3 are the rough ones of their
  pairs, not 2 and 3**. *Not known* whether that is the burn or the crank's twist under
  load, which would look the same.

**The knock as a rate, by cylinder — every pull on file asked at once** (28/12, *the
owner*: what is watched in a pull is the knock control's retard by cylinder, seen
mostly on 2 and 3; whether a cylinder's own fuel would bring the four to their limit
together and let the spark forward; `lab/pulls.py`, `lab/knock.py`, `lab/held.py
drive`, `lab/README.md`, *Step 7*; cylinders 1 / 2 / 3 / 4; *measured*, the readings
*reasoned*). Every capture from `90` as rows of half a second in gear: **2,635 s of
pulls at full throttle in 23 captures**, 2,335 s of them from 3,800 rpm, under which
none knocks.
- **Who knocks**: 3 / 36 / 21 / 0 over the captures with the spark and the intake air
  on the bus (2,078 s). By a line fitted to the knocks' counts (the logarithm of the
  rate by engine speed, spark and intake air, a level a cylinder; `91` to `134`, 35
  knocks; the doubt by the captures drawn anew): **3's limit lies 1.6° of spark behind
  2's (0.5 to 6.2 in nine of ten fits), 1's 4.6° (2.8 to 11), 4 never knocked.** The
  ECU's own thresholds do not make that order (from 5,120 rpm 1's is the lowest, 4's
  the highest, a fifth apart).
- **The retard that is**: cylinder 2's mean 0.05 / 0.23 / 0.38 / 0.33 / 0.12° at
  3,800–4,300 / –4,800 / –5,300 / –5,900 / over, with any retard in 1 / 7 / 16 / 15 /
  4 % of the time; 3's 0 / 0 / 0.17 / 0.28 / 0.15°; 1's and 4's nought.
- **The slopes**: a degree of spark × 1.49 knocks (1.15 to 1.65); 10 °C of intake air
  × 2.42 (1.22 to 2.92), what 2.2° of spark are; the engine speed's own part not told
  (× 0.21 to × 1.37 a 1,000 rpm).
- **Held to `136`, `137`, `140`, `144` and `146`**, on rules written before their
  score was read: the line counts right (25 knocks for 13.6 foretold, 7.9 to 29.6 by
  the fits; 0 / 15 / 10 / 0 for 1.3 / 7.9 / 4.1 / 0.3) and **its conditions foretell
  a new drive no better than one rate a cylinder** — `136` had 18 knocks where 5.1
  were foretold, on `140`'s spark and in its air, which had 4 for 3.3. **A drive moves
  the limit by a factor of three, some three degrees of spark.**
- **What `136` had, as a slope** (read after that score): the charge. With the load
  `A6` beside the three, 5 of it — 3.5 % of charge — are × 2.8 knocks, what 1.8° of
  spark are (0.8 to 2.7), and `136` is 18 for 9.6. At the top, where the load falls
  with the engine's breath, that line under-reads the logs of before 17/12 (0.2 to 0.5
  a 10 s for the original's 1.8); the plain line has 1.2 to 1.4. Neither is held there.
- **The fuel's one step** (1 and 2 from 128 to 132 at full throttle with release 9;
  1,016 s before, 494 s after): knocks 2 → 1, 20 → 8, 13 → 3, 0 → 0, the rate × 1.24
  (0.23 to 6.8), **× 0.85 (0.44 to 1.67) on 2**, × 0.53 (0.20 to 1.43) on 3, which got
  none. **The knocks do not hold a part of the fuel.**
- **The knock sensor's level by cylinder** (026 on the frames; the burns' own noise):
  7.0 / 11.2 / 8.3 / 7.8 at 4,800–5,300 rpm, **2's the highest of the four at every
  speed to 5,900 rpm**; it rises 3.4 / 3.4 / 4.5 / 3.1 % a degree of spark within a
  capture and 300 rpm, and not with the intake air. After the fuel's step, against 3
  and 4's, each capture one voice: **1 by −3.9 ± 1.9 %, 2 by −1.8 ± 2.6 %**, what 1.2
  ± 0.6° and 0.5 ± 0.7° of spark later would do. *Reasoned*: at its face the fuel
  cell's reach of 5.5 % is one to two steps of spark on its cylinder.
- **The retard on the crank** (the ECU's roughness by the retard, within a capture and
  300 rpm, all four at once): a degree on 2 has 2 read +0.10 ± 0.02 of a unit weaker,
  1, which fires after it, −0.13 ± 0.02; a degree on 3 +0.08 ± 0.06 on 3 and −0.12 ±
  0.04 on 2. **Some 0.1 % of a cylinder's torque a degree: flat**, flatter than the
  ECU's own curve (0.3 % a step there). The 3 to 5 units between the cylinders of a
  pair are thirty times a knock's retard and none of the control's.
- **On the maps in the car** (`140`, `144`, `146`; 394 s): no knock in 90 s at 3,800
  to 4,800 rpm, 1 in 146 s at 4,800 to 5,300 (0.07 a 10 s), 5 in 145 s at 5,300 to
  5,900 (0.34), none in 12 s above.
- **The torque at full throttle off the road** (`lab/pull.py`), on the same held
  drives: a network of the engine speed and the intake air +0.6 Nm in the captures'
  mean and 4.0 apart, step 4's law +0.4 and 4.6, the ECU's own figure +21.0; from
  5,000–5,600 rpm to over 6,000 inside one pull the road has the torque fall 33.5 Nm,
  the learnt models with it, **the ECU's figure and the law 11 to 15 Nm short of that
  fall**.
- **So**: the four cannot be levelled by fuel within the cell's reach — 2 to 3 at the
  most; the spark stands on his limit from 4,800 rpm and under it at 3,800 to 4,800
  — two to three steps by the line in mild air, **one step in cold air by 23/12's
  search** (the next paragraph); what the gaps would be worth is a spark of 1's and
  4's own.
  **He closed the fuel on it and took that spark into release 16** (28/12: `plan.md`,
  *Release 16*, C72 — the ECU has the term for it, `ecu/README.md`, *A spark of each
  cylinder's own*).

**The room at 3,800 to 4,800 rpm, held to the search of 23–24/12** (28/12, before the
common spark's step entered `plan.md`, *Release 16*: two steps had been put to *the
owner* on the pulls of `140`, `144` and `146`, none knocking there in 90 s;
`lab/pulls.py`'s rows at full throttle, the common spark in °BTDC; *measured*):

| | 3,800–4,300 rpm | 4,300–4,800 rpm |
|---|---|---|
| the maps in the car (from `132`), intake under 12 °C | 19.5°: none in 22 s | 21.65°: none in 53 s |
| the same, 12 to 20 °C | 18.4°: none in 42 s | 20.35°: none in 60 s |
| the same, 20 °C and over | 17.8°: none in 18 s | 18.9°: 1 in 55 s (`137`, 40 °C) |
| before release 10 (`91`–`116`) | 18.8°: 1 in 88 s | 21.05°: none in 187 s |
| 23/12, two steps over the maps of then | 19.9°: 1 in 58 s | 21.3°: 1 in 72 s |
| 23/12, three steps | 20.6°: none in 28 s | 22.7°: none in 7 s |
| 23/12, four steps | — | **22.97°: 3 in 30 s, all on cylinder 2** |

- **The seconds without a knock on the maps in the car are mostly in air of 12 °C and
  over**, where the intake-air map (release 11) holds the spark one to four steps
  back. **In cold air the map stands 1.3° earlier already** — release 11 took
  23/12's steps into it —, and has 75 s there in all without a knock.
- **Two steps more at the row of 4,600 rpm are 23.15° in cold air: what knocked three
  times in 30 s on `129`** (13 °C; the line has 0.3 a 10 s there, the count 1.0).
  One step is 22.4°. At the row of 4,000 rpm two steps are 21°, past the 20.6° that
  ran 28 s clean.
- **So the recordings hold one step at both rows, and a second is the search's to
  find.** *Reasoned*: by the line one step has the four at 0.15 a 10 s at 4,500 rpm
  for 0.11.
- **The top, beside it**: 18 s over 6,100 rpm in all the captures from `90`, none
  knocking, at 29.2 to 30.8°; 47 s at 5,900 to 6,100 rpm, none, at 28.4 to 28.9° in
  air under 20 °C. Against the 16 knocks in 90 s of the logs before 17/12 on the
  original's rows, four to five steps earlier at the pulls' load, no step back
  towards them is held.

**The spark by cylinder, found over CAN** (28–29/12 night, release 16, *the owner* at the
car; `147` its first drive with every cell at nought, `148`–`153` the rounds, `154` the
drive with the four kept; `tools/tunestep.py --spark --release 16`, `ecuframe.py
--knocks`, `lab/knock.py weigh`; the intake air 12 to 19 °C for the most of it;
cylinders 1 / 2 / 3 / 4, a step 0.75 °CA; *measured*).

*Release 16's pulls with the cells at nought* (`147`, the common spark a step earlier in
its maps at 4,000 and 4,600 rpm): **five knocks at
full throttle, 0 / 4 / 1 / 0**, three of 4.5° and two of 3°; at 4,300 to 4,800 rpm, the
stretch the map moved, one in 39 s of 4th and 5th, on 3; cylinder 2's four just over
4,800 and at 5,400 rpm, 52 s at 4,800 to 5,900 rpm for them (0.77 a 10 s at 12 to 20 °C;
`140` had two in 96 s) — few seconds, and the round that began the search.

*What the rounds gave*, 4,300 to 5,900 rpm in 4th and 5th, the seconds each cylinder
stood on a step and its own knocks there:

| cylinder | the steps driven: seconds, knocks | kept |
|---|---|---|
| 1 | nought 110 s, 0; +2 59 s, 0; +3 65 s, 0; **+4 114 s, 3; +5 101 s, 5** | **+3** |
| 2 | nought (`147`) 86 s, 4; −1 170 s, 3; −2 281 s, 3 | **−2** |
| 3 | nought 110 s, 2; −1 340 s, 1 | **−1** |
| 4 | nought 110 s, 0; +2 100 s, 0; **+3 175 s, 2; +4 65 s, 3** | **+2** |

*And the common spark on top*, by its stretch of engine speed:

| | nought | +1 | kept |
|---|---|---|---|
| 3,000–4,300 rpm (`full 4000`) | — | 154 s, 1 / 2 / 0 / 0, 0.20 a 10 s | **+1** |
| 4,300–4,800 rpm (`full 4600`) | 170 s, 5 / 3 / 2 / 4, 0.82 | 47 s, 0 / 1 / 2 / 0 | **0** |
| 4,800–5,300 rpm (`full 5000`) | 62 s, 0 / 1 / 0 / 0 | 195 s, 2 / 2 / 0 / 1, 0.26 | **+1** |
| 5,300–5,900 rpm (`full 5000`) | 16 s, none | 85 s, 0 / 1 / 1 / 0, 0.24 | |

- **The order foretold holds, the distance does not.** Cylinder 2 knocks first and 3
  next, as `lab/knock.py`'s limits had it; **but 4, given "none within the seven steps
  there are", knocked at +4 and at +3**, and 1 at +5 and +4, inside the +2 to +5
  written for it. In all the seconds from 3,800 rpm the four counted 8 / 13 / 5 / 5 for
  the 1.2 / 7.7 / 4.0 / 0.3 foretold: **the model learnt on recordings in which 1 and 4
  hardly ever knocked, and could not know where they begin.** It is not taught on these
  captures before `held.py`'s rules for the next round say so.
- **The rate over the whole night was over his 0.3 a 10 s** — 31 knocks in 766 s from
  3,800 rpm, 0.40 —, because a search goes past the limit to find it; most of it at
  4,300 to 4,800 rpm (18 in 252 s, 0.72), on steps since taken back. On the kept four's
  own seconds in that stretch, pieced from the rounds: 1 at +3 none in 23 s, 2 at −2
  none in 112 s, 3 at −1 one in 128 s, 4 at +2 none in 34 s.
- **The kept four were not driven together that night**: `154` ran 1 at +4 for the drive
  and was put to +3 behind it. Release 17's first pulls were the first of them (below,
  *The four driven together*).
- **The guard never fell**, the largest retard 4.5°; no knock at the idle; **none of 41
  reopenings LEAN** (S32).
- **Not to be had from that night**: warm air. 35 s at 20 °C and over at 3,000 to 4,300
  rpm with one knock, 4 s at 4,800 to 5,300.
- **The torque**: no step of it shows on the road, the slope and the wind taken out
  (`lab/README.md`, *The road's slope from a phone*) — under half a per cent, as
  foretold.

**The four driven together** (29/12 night, release 17: `156` at the image's own +3 / −2 /
−1 / +2, `157` with cylinder 1 a step back over CAN; `tunestep.py --spark --release 17`,
`ecuframe.py --knocks`, `lab/knock.py weigh`; 4th and 5th; *measured*). **Together they
were one step too many on cylinder 1**; at +2 it did not knock.

| full throttle | `156`: 1 at +3 | `157`: 1 at +2 |
|---|---|---|
| 4,300–5,900 rpm, seconds; knocks on 1 / 2 / 3 / 4 | 160 s; 3 / 1 / 3 / 1, 0.50 a 10 s | 124 s; 0 / 0 / 1 / 1, 0.16 |
| 3,000–4,300 rpm | 62 s; 2 / 0 / 0 / 0, 0.32 | 57 s; none |
| the largest retard | 4.5° | 4.5° |

- **Cylinder 1's five at +3** lay at 4,087, 5,822, 4,221, 4,452 and 4,762 rpm, the first
  two in the drive's first pull and warmest air (26 and 22 °C), the other three at 10 °C.
  From 3,000 rpm that is five in 222 s, and none in `157`'s 181 s: chance alone would do
  so one time in twenty.
  `151` had none in 65 s at the same +3 with 4 at +4: too few seconds, as was written.
- **Three of `156`'s ten came within three seconds**, on 1, 3 and 4 eight to ten seconds
  into the last pull, 17 s behind one of 52 s: a hot chamber as much as a step. `157`'s
  pauses between the pulls were partly longer (the laptop's session), so not all of the
  difference is the step's.
- **What is left to watch is 4,300 to 4,800 rpm**: on the four that now stand 2, 3 and 4
  knocked once each in the 89 s of both drives there (0.34 a 10 s), where the night before
  knocked most. No step back on it: it stands on three knocks, and `157`'s own seconds
  there are 39 with one. `tunestep.py` given both captures at once does ask for `full
  4600=-1` — it counts cylinder 1's two at +3 in the stretch as well; **`157`, and
  release 18's pulls, are read by themselves.**
- **In warm air**: 39 s at 20 °C and over on `156`, two knocks, both on 1 at +3; 23 s on
  `157`, none. Still few.
- **The guard never fell**; none of the 13 reopenings LEAN, none slow (S32), the traction
  control in none. **Cylinder 2 at part throttle**: a knock at 2,787 and one at 2,743 rpm,
  `A6` 54, 5th, inside eleven seconds, one at 2,563 (2nd) on `156`, one at 4,014 (`A6` 85)
  on `157` — four in a night for the one a drive of before, more of the road driven at that
  load. No map of 17 differs there from 16's.
- **The model** (`lab/knock.py weigh 156 157`, 334 s from 3,800 rpm): 5 / 1 / 4 / 2 counted
  for 0.6 / 3.6 / 1.9 / 0.2 foretold, twelve for 6.2 — 1 and 4 too few again, 2 too many.
- **A pass in time again**: the ECU's burst at 5,200 to 7,000 rpm stands 1.21 and 1.25 ms
  over its idle's on `156` and `157`, 1.25 on `147` (the cells at nought) and 1.63 on
  `154` (the four kept in release 16) (`tools/bursttime.py`; the difference, because the
  two filtered captures lose no frames and read some 0.6 ms shorter throughout).

**What the spark of each cylinder's own bought** (29/12, *the owner's* order behind release
18's first pulls: go through all the data for a mistake in a map or the code that knocks
more; `lab/pulls.py`'s rows at full throttle, 3,800 to 5,900 rpm, a second and more into
the pull, 26 captures from `94` to `160`, 3,160 s and 111 knocks; a scratch script;
*measured*). **No mistake: the knocks that are new are cylinder 1's and 4's, and they are
the price of the spark those two were given.**

| | the spark | seconds | its own knocks | in 100 s |
|---|---|---|---|---|
| cylinder 1 | the map's | 2,217 | 1 | 0.05 |
| | +1 to +5 steps | 940 | 20 | 2.1 |
| cylinder 4 | the map's | 2,217 | 0 | 0 |
| | +2 to +4 steps | 936 | 11 | 1.2 |
| cylinder 2 | the map's | 1,950 | 35 | 1.8 |
| | −1 and −2 steps | 1,208 | 12 | 1.0 |
| cylinder 3 | the map's | 2,217 | 25 | 1.1 |
| | −1 step | 941 | 7 | 0.7 |

- **The images are what their recipes say** (`14` to `18` built again from the original,
  every SHA-256 as at the write; compared byte for byte). From release 15 to 18, 3,487
  bytes: 24 cells of the main spark map, all of them the four steps at full load at 4,000,
  4,600 and 5,000 rpm; the hold of the lambda controller and the switch for the cylinders'
  own spark, eighteen; the tuning's own set, thirteen; the learnt idle air's reset, in the
  start-up; the checksum's balance; the rest our own code. **No fuel map, no injection, no
  cell of the idle's, of the intake air's or of the load's cap.**
- **The car fires what the maps say**: every half second of full throttle on releases 13
  to 18 against its own image's maps, the intake air's part in it: −0.02 to −0.18° in the
  mean, a scatter of 0.24 to 0.41°, under a step. Each cylinder's own step stands on the
  bus as asked for (`157`, `159`, `160`).
- **By release**, knocks a 10 s: to release 9 0.27 ± 0.07, 10 to 15 0.29 ± 0.05, the search
  on 16 0.42 ± 0.07, 17 0.36 ± 0.10, 18 0.69 ± 0.18. `157` and `159` on the same four,
  the same maps and the same air: 2 in 152 s and 9 in 154 s; one drive says little.
- **What else could have done it, in one fit beside it** (the rate by engine speed, the
  common spark, the cylinder's own, the intake air, 032's part-load cell, the seconds into
  the pull, the full throttle of the five minutes before): a degree of common spark is
  1.7 times the knocks, a degree of a cylinder's own 3 times, ten degrees of intake air
  2.3 times. **032 not yet learnt behind a write: nothing** (0.96 a per cent, z −0.7), and
  the front probe reads as rich at full throttle on every image. The heat of a long pull:
  the way expected and small (1.12 for ten seconds more, z 1.6; 0.46 a 10 s past the
  twentieth second for 0.30 before it). The tank filled on 28/12: 0.45 for 0.44 before it.
- **Release 18's prediction** (under 0.3 a 10 s at 4,300 to 5,900 rpm, no cylinder at three
  in 100 s) **is missed**: `159` 5 / 2 / 1 / 1 at full throttle, 8 of the nine there, 0.63;
  `160` with cylinder 1 at +1 3 / 3 / 3 / 5 with the pedal nearly down counted in. `157`'s two
  knocks in 181 s were a lucky drive, not the four's rate: over 4,300 to 5,900 rpm `157`
  and `159` together make 10 in 248 s.
- **The first pulls of an evening are cleaner, as *the owner* said** ("the first pulls are mostly
  cleaner, and today there was really a lot of pulling", 29/12). By the full throttle over 3,000 rpm already
  made that evening (a gap of four hours ends one; the 23 captures with a clock of their own;
  3,800 to 5,900 rpm): **to release 15 0.14 a 10 s in the first 90 s (8 in 568 s), 0.41 past them (50 in
  1,230 s)**, at the same intake air and spark. Past 90 s with the spark, the air and the speed in one fit:
  ×1.95, z 2.1 (2.5 by evening); the 90 s were chosen on these data. By the order of a pull
  within one capture nothing shows. **The night of 28–29/12 had 1,474 s of it, two and a half times the
  next evening's 588, and 94 % of releases 16 to 18's seconds lie past the first 90.** So the
  four's total is no higher than before at the same point of an evening (0.44 for 0.41), and the rise by
  release above is the evening's, not the images'; **what is the images' is whose knocks they are**: past the first
  90 s 1 / 2 / 3 / 4 had 2 / 29 / 19 / 0 to release 15, and 20 / 13 / 11 / 11 since. **On that night no
  step earlier of 1 or 4 stood in the first 90 s** (the first at 426 s; A029.2): how the new spark does on the
  first pulls of a cold evening is not on file. The heat the engine
  has taken up is the plain reason (*reasoned*; the coolant and the intake air do not show it).
- **Why 1 and 4 seemed to take more on the first pulls of the search** (*the owner's* question, the same
  day; put right on the audit's A029.1: the first answer took `lab/pulls.py`'s `own1` to `own4`, crank
  degrees, for steps of 0.75°, and called the +4 of `154` +3). Full throttle at 4,300 to 5,900 rpm, seconds
  and the cylinder's own knocks at each step, in the order driven:

  | | `150` | `151` | `152` | `153` | `154` | `156` | `157` | `159` | `160` | `161` |
  |---|---|---|---|---|---|---|---|---|---|---|
  | cylinder 1 | +2: 57 s, 0 | +3: 65, 0 | +5: 93, 4 | +4: 68, 0 | +4: 40, **3** | +3: 153, 2 | +2: 121, 0 | +2: 127, **4** | +1: 52, 2 | +2: 27, 0 |
  | cylinder 4 | +2: 57 s, 0 | +4: 65, 3 | +3: 96, 1 | +3: 69, 1 | +2: 43, 0 | +2: 156, 1 | +2: 121, 1 | +2: 127, 1 | +2: 52, 3 | +2: 27, 2 |

  Seconds at a step between two are left out (under 19 s, one knock of 1's). **Cylinder 1 had none at +2 and +3 in 125 s on `150` to
  `153`, and 7 at +1 and +2 in 305 s on `156` to `160`; at +4 none in 68 s and then 3 in 40 s, both on release
  16.** That is the way a warming engine would go, and it is also what chance gives about one time in ten (0.09
  and 0.05, were every knock on its own; they come in clusters, so oftener). **So: not shown**, nor that
  it began before release 17's write. In one fit with the step, the common spark, the air and the speed the night
  itself reads ×5 for 500 s more of full throttle, z 2.8, on one night in which the settings changed with the hours. **Cylinder 4
  shows no turn.** **What the search was blind to** stands: a step was judged on 40 s and more, and at 2 knocks
  in 100 s forty seconds pass in silence 45 times in 100.
- **The step stands under the pull's floor too** (A029.2, A030.1): it goes by the engine speed and the load together,
  not by the pedal, and no line of either alone bounds it. Cylinder 1's first step on release 18's four, by `m59tune.cyl_step`:

  | rpm | 3,240 | 3,280 | 3,360 | 3,400 | 3,600 | 3,760 | 3,800 | 4,000 |
  |---|---|---|---|---|---|---|---|---|
  | +1 from `A6` | none | 135 | 130 | 128 | 122 | 120 | 119 | 117 |
  | +2 from `A6` | none | none | none | none | none | 138 | 137 | 131 |

  On `156` to `161` a step stood on some cylinder for 792 s, on cylinder 1 for 784.5 (A031.2; half-second rows in gear): 9.5 s of the 792 under 3,400 rpm, 3 s
  under `A6` 120, 136.5 s with 0x280's throttle at some moment of the row under the pull's floor, 15.5 s with it under 150; the knocks of the first two and of the last: none. On `161` cylinder 1 knocked at 4,498 rpm, `A6`
  147, 0x280's throttle at 192 to 204 for the seconds round it, the four's steps standing whole; on `160` six more such,
  1 / 1 / 2 / 2, in 91 s. The tables here count the pedal at 205 and over.
- **`161`, the way home on the image's four**, came after this table: 0 / 1 / 0 / 2 in 28 s at
  4,300 to 5,300 rpm. With it `tunestep.py --spark --release 18` reads cylinder 1 at +2 with 6
  knocks of its own in 157 s and 4 at +2 with 8 in 210 s, and names both to go back; 2 and 3
  stand, 3 and 2 in 210 s.
- **The torque does not show it**: under half a per cent foretold, and not to be told from
  nought on the road (*What the spark found is worth in torque*, below).
- **So 1 and 4 gave up the calm they had for a gain nobody can weigh, while 2 and 3 are
  better for theirs.** With 1 and 4 at the map's spark and 2 and 3 where they stand, the
  table above foretells about 0.15 a 10 s, the calmest set on file: requests over
  CAN, no image. **Decided 29/12** (*the owner*): release 18 stays as flashed for a few days, read off
  the display on his own driving, then the decision; taken the same night (*Release 15's spark with 2 and 3 later, driven*).
- **It meets this symptom's own revival** (above: "a knock … on 1 or 4"): said to him 29/12;
  reopened only by him; not reopened on the drive that decided it, `162` and `164`.

**What the spark found is worth in torque** (29/12, *the owner's* question: "slightly
livelier, above all the power does not fall so much over 4,500"; `lab/pulls.py`'s rows in
4th and 5th from `91` on, the road's torque by `lab/slope.py`, 0x280's b7; a scratch
script; *measured*). **Not to be told from nought, and the fall over 4,500 rpm is no
smaller.**

| full throttle, 4th and 5th | releases 11 to 15 (`132`–`146`) | release 16's search (`148`–`154`) |
|---|---|---|
| the spark the cylinders were given, their mean, at 4,000 / 4,500 / 5,000 / 5,500 rpm and up | 19.3 / 20.4 / 21.6 / 25.3° | 21.0 / 21.8 / 22.0 / 25.1° |
| b7, the ECU's own torque, there | 168 / 161 / 155 / 148 Nm | 166 / 161 / 154 / 147 Nm |
| the air a stroke | 528 / 515 / 503 / 483 mg | 518 / 511 / 497 / 481 mg |
| inside one pull, from 4,000–4,600 to 5,000–5,700 rpm: b7 | −12.1 ± 0.6 Nm | −12.8 ± 0.3 Nm |
| the same by the road, taken as level | −13.5 ± 4.8 Nm | −20.6 ± 2.1 Nm (−19.8 ± 1.0 with the slope and the wind) |

- **On the night itself**, the slope and the wind in it: −1.9 ± 1.3 Nm a degree of the
  cylinders' mean spark over steps of 0 to 1.7° — no gain in sight, and one of more
  than about a newton metre a degree does not fit.
- **By the ECU's own curve** the kept steps bring 0.5 to 0.8 % at 4,000 to 5,400 rpm on
  release 15's maps, about 1 Nm of 150 (`../../ecu/README.md`, *How far the spark stands
  from the ECU's own best*). One pull stands 6.6 Nm from the next: some 350 pulls each
  way would show it. **No drive is asked for it.**
- **b7 cannot decide it**: it carries the driver's wish from the air and the maps' spark,
  none of the cylinders' own steps, and its fall is the air's.
- **Where the feeling can come from** (*reasoned*): the spark's gain lies at 3,500 to
  4,800 rpm, 1.4 to 1.7° there for 0.4° at 5,000 and none at 5,500; and the lambda
  controller is no longer carried lean into a pull (D29) — a quarter of the
  fuel short for up to a second is far more than these steps give, though it came in one
  reopening of fourteen.

**The heat of a long drive, and what a rule in the ECU that took the spark back by itself
would buy** (29/12 evening. *The owner*: two motorway drives on release 18 as flashed, the MFD
in, some 60 km and about ten minutes of full throttle each — "the first pulls fine; 2 begins,
sometimes 3, then 1 and sometimes 4; on the way back 2 once at a retard of 6"; the display:
**Knocks 13 and 18, DrvRetard 4.5° on cylinder 1 and 6.0° on 2**, the oil to 108 °C
(`display.csv`). His questions: is the warming seen on the bus, and would code that takes the
added spark back once a drive has knocked too much, with a limit for the cooling, gain anything
real. `lab/pulls.py`'s rows at full throttle, 3,800 to 5,900 rpm, `91` to `161`, 3,410 s and
122 knocks, each with the full throttle over 3,000 rpm its evening had made before it, the
oil (0x420) and the ECU's modelled converter temperature; a scratch script; cylinders 1 / 2 /
3 / 4; *measured*, the second table *foretold*.)

- **The warming is on the bus.** With no cylinder's own step standing (to `147`), on one spark (21.3 to 22.1°) and in one
  intake air (12 to 20 °C), by the full throttle an evening had already made:

  | made before | seconds | knocks | a 10 s | the oil |
  |---|---|---|---|---|
  | under 45 s | 405 | 1 / 4 / 0 / 0 | 0.12 | 94 °C |
  | 45 to 90 s | 374 | 0 / 5 / 3 / 0 | 0.21 | 100 |
  | 90 to 180 s | 672 | 1 / 12 / 8 / 0 | 0.31 | 102 |
  | 180 to 360 s | 462 | 0 / 11 / 10 / 0 | 0.45 | 104 |
  | 360 to 720 s (two evenings) | 256 | 1 / 8 / 1 / 0 | 0.39 | 104 |

  In one fit with the engine speed, the common spark, each cylinder's own and the intake
  air: **×1.57 for 5 °C of oil** (z 3.7), ×1.64 for each e-fold of 1 + the seconds made / 30
  (z 4.2); with an evening left out in turn the oil foretells it and the two hold together
  (×1.34, z 2.1; ×1.48, z 3.0). **It levels off past some three minutes.** The coolant stands
  at 95 to 99 °C and says little; the seconds into one pull ×1.2 a 10 s (z 3.5), on 2 and 3.
  **On 2 and 3 it is plain (z 4); on 1 and 4 it cannot be told from their steps**, which stood
  on one night alone, from its 426th second.
- **Nothing the ECU reads says it beforehand.** The oil's temperature is the cluster's. The
  knock sensor's level does not rise with it (−2 to +2 % for 5 °C of oil, by cylinder, for 2
  to 3 % a degree of spark). The converter's modelled temperature (0x6B6's page 10, 1,354 s
  on releases 16 to 18) follows the last two minutes' full throttle and says nothing of the
  knocks (×0.95 for 50 °C, z −0.5). A rule in the ECU would have a count of its own full
  throttle to go by, or its knocks.
- **What each way would give**: a drive with 600 s of full throttle in 4th and 5th from a
  cold evening, its rows drawn from releases 11 to 16's (15 °C of intake air), the knocks by
  the fit (a degree of a cylinder's own spark ×3.5 on 2 and 3, ×2.4 on 1 and 4; one slope for
  the heat — in brackets the heat apart for 1 and 4 and one slope for the spark); the spark
  as it reaches the cylinders, the knock control's retard taken off, against the map's; the
  torque at 0.13 to 0.4 % a degree (the crank's own reading of a retard, and the ECU's
  curve):

  | the cylinders' own steps | knocks in 600 s | the four's mean spark | the torque |
  |---|---|---|---|
  | the map alone, release 15's | 20 (17) | 0 | 0 |
  | release 18 as flashed, +2 / −2 / −1 / +2 | 9 (9) | +0.3° | +0.05 to +0.14 % |
  | 1 and 4 back on the map, 0 / −2 / −1 / 0 | 5 (7) | −0.4° | −0.05 to −0.17 % |
  | and 2 and 3 a step later, 0 / −3 / −2 / 0 | 3 (4) | −0.7° | −0.1 to −0.3 % |
  | release 18, each knock its cylinder a step back for the drive | 5 (6) | −0.1° | −0.01 to −0.06 % |
  | release 18 for the first 90 s of full throttle, then 0 / −3 / −2 / 0 | 3 (4) | −0.6° | −0.07 to −0.24 % |

  In a drive's first 60 s every row has under one knock (0.1 to 0.9).
- **So a rule in the ECU gains nothing.** The six lie within 0.4 % of torque, half a newton
  metre of 150, where one pull stands 6.6 Nm from the next. A rule that steps back on its
  knocks ends where a fixed four a step or two later begins, and has to knock to get there;
  **what parts the rows is the knocks alone, and the fixed fours have the fewest.** Nor is
  there room for it (`../proposals.md` C75: 9 bytes left in bank 8, the pass at the gate's
  limit). **Declined as C80, on his own condition** ("if the gain is practically nought we
  drop it and go for a more conservative setting").
- **Held to the two drives**: release 18's row foretells 9 knocks in 600 s (5 to 13 in eight
  drives of ten); the display counted 13 and 18 — on his estimate of the minutes, and on the
  converter's count, which names no cylinder. The fit does not overstate the knock. That the first pulls are clean and 2
  or 3 begin is its order as well: the first knock's median second 180 to 220 on 2 and 3, 300
  to 340 on 1 and 4 (the heat apart).
- **Not held**: 2 at −3 and 3 at −2 were never driven; 1 and 4 at their steps in an
  evening's first 90 s; a fit on 122 knocks. **One such motorway drive captured** — twenty
  minutes of full throttle on one setting, a third again of all the seconds on file — would
  part the heat from the settings.
- **Offered for that night's decision**: 0 / −3 / −2 / 0 over CAN and kept, no image
  (he chose release 15's rows with 0 / −2 / −1 / 0 the same night: *Release 15's knock*, below).

**Where each cylinder knocks, by the engine speed — a row of the common spark against a
cylinder's own cell** (29/12 late evening, *the owner*: "1 and 4, I think, knocked somewhere
round 4,600, 2 and 3 round 5,000; perhaps it need not come down over the whole range — how to
combine the common spark and each cylinder's own"; the same rows, the night of 28–29/12 for
the cylinders' steps, the two motorway drives having no capture; *measured*, the last table
*foretold*). **He is right of both.**

| rpm | no cylinder's own step (`91`–`147`): s, knocks, a 10 s | a step standing (`148`–`161`): s, knocks, a 10 s |
|---|---|---|
| 3,800–4,100 | 177, none | 99, 1 / 0 / 0 / 0, 0.10 |
| 4,100–4,400 | 222, 0 / 2 / 0 / 0, 0.09 | 150, 3 / 1 / 0 / 0, 0.27 |
| 4,400–4,700 | 328, 1 / 4 / 0 / 0, 0.15 | 236, 9 / 4 / 3 / 7, **0.98** |
| 4,700–5,000 | 520, 0 / 8 / 4 / 0, 0.23 | 335, 5 / 3 / 3 / 3, 0.42 |
| 5,000–5,300 | 544, 1 / 18 / 8 / 0, 0.50 | 233, 1 / 4 / 3 / 3, 0.47 |
| 5,300–5,600 | 408, 0 / 13 / 8 / 0, 0.51 | 135, 0 / 1 / 1 / 0, 0.15 |
| 5,600–5,900 | 181, 1 / 2 / 6 / 0, 0.50 | 55, 1 / 0 / 1 / 0, 0.36 |

- **1 and 4 on their steps**: half of cylinder 1's twenty at 4,470 to 4,770 rpm (the median
  4,600), half of 4's thirteen at 4,650 to 4,820 (4,700). Cylinder 4 has none under 4,300 rpm
  in 157 s (its lowest at 4,485) nor from 5,300 in 155 s; cylinder 1 four at 4,050 to 4,290 as
  well, one from 5,300 in 160 s.
- **2 and 3 on the map's spark**: half of 2's forty-seven at 4,950 to 5,380 rpm, of 3's
  twenty-seven at 5,150 to 5,600; nothing under 4,100. With 2 at −1 and −2 and 3 at −1 theirs
  fell at 4,500 to 5,150 on that night as well.
- **So 4,400 to 4,700 rpm is the place**, six times what it was: release 16's step of the
  common spark at the row of 4,600, 1 and 4's own steps and a long night's heat all meet there.
- **What can be moved**: a cylinder's own cell is one step from 4,000 rpm up, the same at
  every speed; a cell of the common spark is a row (4,000, 4,600, 5,000, 5,600 rpm) fading to
  nought at the rows beside it, for all four. The row says where, the cylinder's cell who.
- **Foretold** — 600 s of full throttle in 4th and 5th drawn from releases 17 and 18's own
  rows, from a cold evening; a level for each cylinder in each of four stretches of engine
  speed, one slope for a cylinder's whole spark (×1.78 a degree; in brackets the common and
  the own apart, ×1.63 and ×2.47); the torque at 0.13 to 0.4 % a degree:

  | 1 / 2 / 3 / 4, and the common spark's rows | knocks in 600 s | of them at 4,300–4,800 rpm | the torque against release 18 |
  |---|---|---|---|
  | release 18 as flashed | 17 (14) | 8 (6) | 0 |
  | the same four, `full 4600` −2 | 13 (11) | 4 (4) | −0.06 to −0.19 % |
  | +1 / −2 / −1 / +1, `full 4600` −2 | 11 (8) | 3 (2) | −0.11 to −0.34 % |
  | +1 / −2 / −1 / +1, `full 4600` −2, `full 5000` −1 | 10 (7) | 3 (2) | −0.14 to −0.44 % |
  | 0 / −2 / −1 / 0, `full 4600` −1 | 11 (8) | 3 (2) | −0.13 to −0.40 % |
  | 0 / −3 / −2 / 0, no row | 10 (5) | 4 (2) | −0.15 to −0.45 % |

  **Release 18's row is the display's**: 14 to 17 for the 13 and 18 counted — this fit, with the
  place in it, reads the two drives where the one above read them low.
- **Read**: a step taken at the row of 4,600 saves some one and a half times the knocks of a
  step taken from the cylinders over the whole range, for the spark given up; **in torque
  nothing parts the rows** (all within half a per cent). What the row keeps is 1 and 4's spark
  from 5,300 rpm, where it has cost one knock between them in 315 s. **Fewest knocks: both
  together.** *Not held*: no drive has `full 4600` under nought with the four standing; the
  levels by stretch rest on 13 to 20 knocks a cylinder.

**The row of 4,600 a step back first — his word, and what the row stands at** (29/12 night,
*the owner*: "4,600 is a step over the original now? two steps back with 1 and 4 a step back is
three at 4,600 for them — too much; I would begin with the common part at 4,600 a step back,
2 and 3 as they are, and see whether it helps 1 and 4; on the original 1 and 4 did not knock at
all, if memory serves"; *measured* from the recipes and the same rows, the last bullet *foretold*).
- **The row is a step over release 15's, not over the factory's.** At full throttle there the
  load is 143 to 147: between the map's columns of 140 and 150, which stand at 62 and 59 for
  the factory's 57 and 56 — 3.75 and 2.25° over it in cold air (`wot`, 17/12, 1.5° on the
  columns to 140; release 11, 1.5°, the search over CAN folded in; release 16, 0.75°), less
  what the intake-air map takes off in warm air. A step back is release 15's row.
- **His memory holds round 4,600 rpm, not above it.** On the factory's map (3/11 to 10/12, VCDS
  020, the rises of the table by day under *By events*, its fields put on cylinders 1 / 2 / 3 / 4):
  3 / 39 / 0 / 1 in 548 s at 3,000 to 4,700 rpm, 5 / 41 / 13 / 4 in 307 s at 4,700 to 5,300,
  2 / 22 / 13 / 4 in 226 s at 5,300 to 5,900. The load stood on its cap on most of those days, so
  the spark the engine had was the map's two columns to the left, some 2° over what the
  factory's cells would give it now. **On the captures with the frame to `147`**, over the
  factory's row already, cylinder 4 did not knock once at 3,800 to 5,900 rpm at full throttle
  in 2,380 s, cylinder 1 three times. And on release 16's row with their own cells at
  nought (`148`, `149`) neither knocked in 267 s, 87 of them at 4,300 to 4,800 rpm. **1 and 4
  knock for their own steps**; the row alone has not made them.
- **His step, `full 4600` −1 with +2 / −2 / −1 / +2 standing — foretold**: 15 (12) knocks in
  600 s for release 18's 17 (14), of 1 and 4 at 4,300 to 4,800 rpm 3.5 (3.1) for 4.9 (4.1); the
  torque −0.03 to −0.10 %. For 1 and 4 at that speed it is the spark of their cells at +1 on
  today's row: cylinder 1 has 29 s there, with two knocks, late in the night.
- **What a drive can say of it** (he: "100 s will not do; 200 s at the least, in two long
  pulls"): he is right of the 100, and 200 s do not part one step from none either — the two
  are under a knock apart there. A count holds a setting to the limit, no more: six knocks or
  fewer in 200 s come of a true 0.5 a 10 s one time in eight, nine or fewer in 300 s one time
  in fourteen. And the first three minutes of an evening's full throttle knock least.

**The knock by gear** (29/12, full throttle from 3,000 rpm, `94` to `160`, 1 / 2 / 3 / 4, *measured*;
*the owner*: in 3rd and below it almost never knocks, and most of his drives have no pulls or those):
2nd 1 / 3 / 2 / 0 in 122 s, 3rd 2 / 1 / 2 / 0 in 360 s (0.14 a 10 s), 4th 4 / 15 / 7 / 2 in 1,356 s
(0.21), 5th 16 / 40 / 27 / 9 in 2,224 s (0.41). He is right of 3rd; on releases 16 to 18 2nd and
3rd have six seconds each on file, one knock.

**Release 15's knock, and its spark with 2 and 3 later** (29/12 night, *the owner*: "how did
release 15 knock? if we went back to it, 1 and 4 at nought and 2 and 3 left at −2 / −1, that is a
golden mean, isn't it? 15 did not knock, I think, that is why we added"; the same rows, full
throttle, *measured*; the last bullet *foretold*). Its full-throttle spark is release 13's and
14's as well: `139` to `146`, 384 s, `146` alone 128 s on release 15.

| rpm | release 13–15's rows: s, knocks 1 / 2 / 3 / 4, a 10 s | release 15 alone (`146`) |
|---|---|---|
| 3,800–4,300 | 35, none | 4 s, none |
| 4,300–4,800 | 56, none | 18 s, none |
| 4,800–5,300 | 148, 0 / 0 / 1 / 0, 0.07 | 74 s, none |
| 5,300–5,900 | 145, 0 / 3 / 2 / 0, 0.34 | 32 s, 0 / 2 / 0 / 0, 0.62 |
| all | 384, 0 / 3 / 3 / 0, **0.16** | 128 s, 0.16 |

- **He is nearly right**: none under 4,800 rpm and none ever of 1 or 4, six of 2 and 3, five of
  them from 5,300 rpm. That is what release 16's step at 4,000 and 4,600 rpm was put on.
- **But it was not driven hot**: 220 s of full throttle at the most on any evening, where the
  two motorway drives had some 600 s each. Releases 11 and 12, a step more at 5,000 rpm and the
  evenings to 587 s, knocked 0.34 a 10 s — again 2 and 3, one of 1.
- **Release 15's rows with 0 / −2 / −1 / 0 — foretold**: 9 (7) knocks in 600 s for release 18's
  17 (14), release 15 whole 16 (17); 1 / 2 / 3 / 4 at 1.3 / 3.7 / 3.1 / 0.9. The four's mean
  spark 1.5° under release 18's, −0.2 to −0.6 % of torque. **Not the mean of the settings but the
  latest of them**, half a degree under release 15; it knocks as little as 0 / −3 / −2 / 0 and
  keeps nothing that has knocked on 1 or 4. **Chosen by *the owner*, 29/12 night, and driven** (below).

**Release 15's spark with 2 and 3 later, driven** (29/12 night, *the owner's* choice over CAN and kept: `162` at
0 / −2 / −1 / 0, `164` with cylinder 3 a step later still, 0 / −2 / −2 / 0, one evening, nearly all in 5th, the
intake 10 to 17 °C; `ecuframe.py --knocks`, `lab/knock.py weigh`, `lab/pulls.py`'s rows at 3,800 to 5,900 rpm;
cylinders 1 / 2 / 3 / 4; *measured*). **Cylinders 1 and 4 did not knock once, and the four together knock a quarter
as often as on their steps of before.**

| rpm | `162`: s, knocks | `164`: s, knocks | both, a 10 s | a step of the cylinders' own standing before (`148`–`161`): s, knocks, a 10 s |
|---|---|---|---|---|
| 3,800–4,300 | 110, none | 64, none | 0 | 193, 4 / 1 / 0 / 0, 0.26 |
| 4,300–4,800 | 171, 0 / 0 / 1 / 0 | 114, 0 / 1 / 0 / 0 | 0.07 | 399, 11 / 6 / 6 / 9, **0.80** |
| 4,800–5,300 | 203, 0 / 1 / 1 / 0 | 166, 0 / 2 / 0 / 0 | 0.11 | 460, 4 / 5 / 3 / 4, 0.35 |
| 5,300–5,900 | 89, 0 / 0 / 3 / 0 | 60, 0 / 1 / 1 / 0 | **0.34** | 190, 1 / 1 / 2 / 0, 0.21 |
| all | 573, 0 / 1 / 5 / 0 | 404, 0 / 4 / 1 / 0 | **0.11** | 1,243, 20 / 13 / 11 / 13, **0.46** |

- **Both predictions met**: 0.10 a 10 s on `162` for no more than 0.2, none of 1 and 4 for no more than one;
  cylinder 3 at one on `164` for the two or three in 600 s said before it.
- **What is shown and what is not.** 1 and 4: none in 977 s for 33 in 1,243 — not chance. The four: 11 for the
  45 the rate of before would give — not chance, though driven on different nights and in air 2.7 °C cooler, which
  makes about a fifth fewer by itself (×2.3 for 10 °C). **The gain is 1's and 4's**: 2 and 3 have 11 for the 19 their rate of before would give, one time in
  six or so by chance, and from 5,300 rpm none of it. **Cylinder 3's
  last step: not shown** — five in 573 s against one in 404 is chance two times in five; 2, not touched, went from
  one to four the same way (one in six). The two captures together knock alike, 0.10 and 0.12.
- **It holds hot.** The evening made 1,084 s of full throttle over 3,000 rpm, more than any but the search's night;
  past its first 360 s 6 knocks in 656 s, 0.09 a 10 s, for 0.39 on the two evenings of before that went so far (*The
  heat of a long drive*). That was the question the drive was for.
- **What is left is 2 and 3 from 5,300 rpm**: five of the eleven in a seventh of the time, at his 0.3 and no more told
  from it (five knocks are 0.11 to 0.8 a 10 s). `tunestep.py` names a step back there, `full 5000=-2`; the
  row that acts at 5,300 and over is 5,600's as much. **Not asked for: he is content with it as it stands.**
- **The largest retard 7.5° on cylinder 2** (`164`, 181 s): two knocks within a second in the first long
  pull, the intake at 16 °C; the guard never fell. At part throttle one more on 3 (`162`, 5,206 rpm) and one on
  2 (`164`, 4,640 rpm, `A6` 92). The live page's nine of cylinder 2's on `164` counted stored values put back.
- **The oil** (*the owner*: it held its temperature through many pulls; the knock may heat it, and the oil
  bring more knock): at most 108 °C on `156`, 106 on `159`, 108 on `162`, 109 on `164` — with 10, 9, 6 and
  5 knocks at full throttle. **The drives with the fewest knocks ran as hot, on two to four times the full throttle of
  the others**, so nothing here says the knock heats it; the pulls do (*reasoned*).
- **Not known**: warm intake air on this spark (no pull over 20 °C but its first seconds), 2nd and 3rd, and a drive on another day.
- **D21 stays closed**: what would have reopened it, 1 and 4 knocking, is gone; *the owner*, at the end of `164`: "I drive
  no further, I am OK with it like this." **Release 19, written 30/12/2026, has it as its own** (below).

**Release 19's drive** (30/12 evening, `166`, 85 minutes, the intake 11 to 13 °C in the pulls; `ecuframe.py
--knocks`, `lab/knock.py weigh 166`; cylinders 1 / 2 / 3 / 4; *measured*). **As predicted to 5,900 rpm; over it
cylinder 3 alone.**

| rpm | s of pulls | knocks | a 10 s |
|---|---|---|---|
| 3,800–4,800 | 198 | none | 0 |
| 4,800–5,300 | 206 | 0 / 2 / 0 / 0 | 0.10 |
| 5,300–5,900 | 156 | 0 / 0 / 1 / 0 | 0.06 |
| over 5,900, 4th | 54 | 0 / 0 / 5 / 0 | **0.92** |

- **3,800 to 5,900 rpm: 3 in 560 s, 0.05 a 10 s** for the 0.25 allowed, none of 1 and 4. The map's fold, a step
  either way between its cells, shows nothing.
- **Cylinder 3 at 5,980 to 6,357 rpm**: five in 46 s, `A6` 120 to 127. Its two steps later are given there as
  one: the cylinders' own steps fade in from a load of 110 to 138, and so high up the engine draws no more. **He held it there on purpose**, up to 21 s in one pull; before it no
  capture held it over 5 s, 68 s in all and no knock. The five came 2 to 10.5 s behind 5,900 rpm and 20 to 30 s into
  a pull, so the engine speed and the heat of the hold are not told apart (`../../lab/README.md`). **Release 20 gives it two steps more from 5,880 rpm** (`plan.md`).
- **Cylinder 2 at part throttle: ten**, all in 2nd and 3rd at 2,350 to 2,640 rpm, `A6` 88 to 127. **Twice the
  retard went to 12.75°**, at 2,651 and 4,538 s, by four decisions each time, within 0.24 and 0.12 s, some five and three cycles, the spark falling from some 24° to
  12° and the last decided all the same. A knock would have ended (*reasoned*); a sound the sensor
  hears at that engine speed would not. *The owner* the same evening: not in a pull, pulling away; perhaps the
  exhaust's resonance, which lies in that range (S17; D22's window of cylinder 2, its loudest by a fifth to two
  thirds from 2,500 rpm). **D22's own word of what would revive it — knocks booked to 2 alone again and again —
  is met by it but for the cruise**; *the owner*, 30/12: not reopened, the likely link with the resonance written into D22. Left out of the knocks from release 21 (`plan.md`).
- One of 1's at 1,702 rpm, `A6` 68, in a light pull; 4 none anywhere.
- The ECU's own count 1 / 15 / 6 / 0 beside the retard's rises 1 / 12 / 6 / 0; stored retards put back 3 / 51 / 3 / 0
  beside 3 / 40 / 3 / 0; none by the level outright.

**Release 20's drive** (31/12 night, `167`, 89 minutes, the intake 10 to 15 °C in the pulls, and `168`, 30 minutes, two short pulls;
`ecuframe.py --knocks`, page 13; cylinders 1 / 2 / 3 / 4; *measured*). **Clean to 6,300 rpm; what is left of 3's lies at
the rev limiter.**

| rpm | s of pulls | knocks | a 10 s |
|---|---|---|---|
| 3,800–5,900 (`167`) | 192 | none | 0 |
| 3,800–5,900 (`168`) | 7 | 0 / 1 / 0 / 0 (4,465 rpm, 3rd) | |
| 5,900–6,300 | 60 | none (`166`: four of 3's in 38 s) | 0 |
| over 6,300 | 29 | 0 / 0 / 5 / 0 | **1.7** |

- **Cylinder 3's two more steps do what they were for** where they act alone: none from 5,900 to 6,300 rpm.
- **Its five, at 6,349 to 6,384 rpm in three bursts, are the limiter's but for one**: over some 6,410 rpm the front probe
  falls from 0.87 to 0.04 V at full throttle, for 0.7 to 3 s at a time — injections left out (*reasoned*) —, and four of the
  five fall within or a fraction of a second before such a stretch. The fifth, at 6,349 rpm in a rich mixture, was one count over the line.
  With the mixture rich, one in 64 s over 5,900 rpm for `166`'s five in 41. The plan's "twice at the most" is missed by
  the letter for it, and no step more is asked of the ECU: **the top is not held on the limiter**.
- **A knock or a sound up there is not settled**: its level 1.05 to 1.26 times what it was held to, 8 decisions within 1.25 s and
  14 within 1.25 s by the count, 4.5 to 5.25° less spark not ending them; the level fell a second later in one burst, with the lift in the other.
- **1 and 4 none, on the fifth capture running**: with `162`, `164`, `166` and `168` 15 knocks in 1,736 s at 3,800 to 5,900 rpm, 0.09 a 10 s.
- **Cylinder 2 at part throttle: fifteen, at 1,574 to 3,620 rpm, most at 2,000 to 2,500 in 1st to 3rd, the retard to 10.5° — most likely a sound (*reasoned*).**
  Page 13 gives each decision's level: 33 / 32 / 33, 31 / 32 / 31 / 34, 29 / 31, over some 30 allowed, each run within a fifth. **When is known of the second alone, four decisions with a rise of the retard each: as loud while the spark
  goes 9° later**, some one to three cycles apart (an estimate: the retard is read every 40 ms, a cycle is 51); a knock would have died (*reasoned*). Of the first run's
  three no rise is known for its own. It is what was foretold; the exhaust's resonance is the first
  suspect (S17). Ten times pulling away in 2nd on purpose, 01:11–01:21, had none.
- **The first drive on the display behind it** (31/12, 04:56, no capture, 68.6 km, the converter's 10.0): 6 knocks in its
  pulls, 1 / 4 / 1 / 0, by *the owner* 2's at some 5,000 to 5,500 rpm, 3's near 5,800, **1's near 5,000 with the
  drive's largest retard, 4.5°**, the others 3.0°. Some ten minutes
  of full throttle in 4th and 5th by his estimate, no longer held on the limiter: **about 0.10 a 10 s**, under his limit of 0.3.
  One knock of 1's, its first at this spark. Not again and again: D21 stays as it is, the next drives' Knock1 is looked at.
- The ECU's own count 0 / 16 / 23 / 0, 3's bursts in it whole, beside the retard's rises 0 / 15 / 5 / 0; none by the level outright.

**Release 21's drive** (1/1/2027 night, `169`, `170`, `171`, the intake 10 to 22 °C, 3 °C and rain outside; `ecuframe.py --knocks`, page 13; cylinders 1 / 2 / 3 / 4; *measured*).

- **Full throttle: no knock in some 70 s**, all of it on `169`; too few to weigh, and nothing against release 20's.
- **Cylinder 2's sound: none booked at 2,000 to 3,000 rpm**, as foretold. Two single decisions under it, at 1,714 rpm out of gear (`169`) and at 1,588 rpm, `A6` 71, in 1st (`171`); 3.0° put back once.
- **Cylinder 1, its first at part throttle**: on `171` at 92 s, pulling away in 1st at 2,616 rpm and `A6` 60, three decisions in half a second, 1.27, 1.10 and 1.12 of what the sensor is held to, **as loud while the spark went 4.5° later**: most likely
  a sound, as 2's is (*reasoned*). One rise of the retard, and **the stored value put back seven times by 121 s, at 2.25° and then 1.5°** — what the session at the car counted as eight rises. Alone it is nothing to change; `ecuframe.py --knocks` is looked at for more of them.
- 3 and 4 none anywhere.

**Cylinder 4 at a light pedal, by the fuel it is given** (31/12, *the owner* asked it after `168`'s six
misfires there; `lab/light.py` on the captures `97` to `168`, `closedflag.py`, `enginemap.py`, `probedrive.py`;
a steady open pedal, 1,800–2,700 rpm, `A6` 28–48; cylinders 1 / 2 / 3 / 4). *Measured*:

| 4's fuel there, steps of 0.78 % | min | 4's roughness | its evaluations at 4 units and over, a 1,000 | the ECU's counts on 4, a minute | on the pedal's release, every 10 min of driving | the lambda controller there, less the next load's (`A6` 52–75) |
|---|---|---|---|---|---|---|
| +3, releases 1–10 | 18.4 | 0.68 | 1.6 | 0.27 (5) | 1.9 (39) | 0.00 ± 0.39 % |
| 0, the search over CAN | 12.5 | 1.00 | 3.8 | 0.24 (3) | 1.6 (10) | −0.09 ± 0.06 |
| −1, releases 11–12 | 11.0 | 1.08 | 8.2 | **2.00 (22)** | 3.5 (30) | −0.38 ± 0.24 |
| +1 at 36 falling to −1 at 50, release 13 on | 30.7 | 0.85 | 4.2 | 0.46 (14) | 0.9 (40) | −0.25 ± 0.14 |

- **The lambda did not move with what 4 was given back**, and was not to: the steps were taken from 1, the four's mean
  fuel stands at 1.4 to 1.5 steps on every image. −0.25 for −0.38 % is inside the errors. The front probe's mean is 0.44 to
  0.45 V throughout. **What moved is the four against each other**, as built: the ripple between 1 and 4 at 1,900–2,200 rpm and `A6`
  30–40 is 3.6, 2.9 and 2.1 mV on `140`, `167` and `168` for `136`'s 0.7.
- **1 and 4 against each other, by the front probe** (the ripple read by `tunestep.py`'s law at 1,800–2,700 rpm, a scratch
  script, 69 captures; 1 less 4 in steps, minus: 4 the richer; the error from drive to drive). *Measured*:

  | | `A6` 30–48 | in fuel, 4 over 1 | `A6` 50–75 | 2 less 3 at 30–48 |
  |---|---|---|---|---|
  | releases 1–10 | −6.1 ± 0.4 | 4.7 % | −5.9 ± 0.2 | −2.6 ± 0.2 |
  | releases 11–12, the search's fuel | **−0.1 ± 0.1** | 0.1 % | −0.7 ± 0.1 | −0.2 ± 0.6 |
  | release 13 on, 4 given some back | **−3.1 ± 0.2** | 2.4 % | −0.3 ± 0.4 | −1.1 ± 0.2 |

  **So the return undid half of the levelling at a light load, as built (the maps' own 1 less 4 went from +3.6 to +0.6 there), and
  nothing of it from `A6` 50 up.** The same on every drive from `140` to `168`. More to 4 alone takes a step
  each: +1 some 3.2 %, +2 4.0, +3 4.7 — releases 1 to 10's again (*modelled*). 2 less 3's −1.1 was not asked for; the
  maps' own there did not move, and a contrast far from level lends the other some (`tunestep.py`): not settled.
- **What 4 got back did calm it, by about half of what the taking had cost**: 0.85 of a unit between 1.08 and 0.68.
  `140` alone read 1.03 and was taken for no answer; it was the roughest of its kind. Every figure of a cylinder's roughness follows its
  own fuel by −0.10 ± 0.01 of a unit a step, the four alike.
- **4 was the roughest before any fuel was taken**, and most of a bare figure is the wheel: with the fuel
  cut, nothing burning, 1 and 4 read +0.6 to +0.8 at these speeds and 2 and 3 as much under nought. What the wheel cannot
  make is 1 less 4: −0.07 with the fuel cut, −0.8 on releases 1–10, −1.5 on 11 and 12, −1.1 since.
  **4 gave less work from the start; the fuel nearly doubled it, and half of that is back.** At a tenth of a unit a step no fuel levels it.
- **The weak strokes follow it more steeply than the mean**: 4's evaluations at 4 units and over fall by a third a step of its fuel
  less the four's mean (−0.46 in the logarithm). This replaces *its counts do not follow the fuel* of 24/12: ten drives
  with a few counts each could not show it.
- **`168`'s six are more than its kind** (1.8 expected at the others' rate, one chance in some ninety), five of
  them in 80 s at 2,070–2,120 rpm and `A6` 34–37, where 4 already has its step back. The counts come in
  bunches on every image: one drive's say little.
- **Where 4 misfires while driving, release 13 on**: 40 within 1.2 s of the pedal's release, 15 at a light pedal, nothing at a
  steady pedal from `A6` 50 up (35 min). The releases are at 2,000–2,500 rpm and `A6` 30–45, the same cells of its map; their fall from 3.5 to 0.9 goes with the fuel (the row of releases 1–10
  is not set beside it: 7 to 9 changed the closed pedal's spark and fuel cut).
  Of 31 with the engine at some 800 rpm, 22 are `167`'s, rolling out of gear at its idle, the coast-downs among them.

**4 alone given more, asked of a small network** (`light.py ask`; four networks of ten neurons on 5,300 s of 45
captures; a capture it never saw missed by 0.07 of a unit for the 0.17 of 4's own mean, a line's 0.075; release 13 on told from the
images before it as 0.88, the car 0.84). *Modelled*:

| steps more on 4 alone | 4's roughness | at 4 units and over, a 1,000 | counts, a minute | the lambda controller there |
|---|---|---|---|---|
| none | 0.85 | 4.2 | 0.46 | — |
| +1 | −0.07 | 3.0 (2.7–3.3) | 0.26 (0.20–0.39) | −0.2 % |
| +2 | −0.13 | 2.1 (1.7–2.6) | 0.15 (0.08–0.33) | −0.4 % |
| **+3** | **−0.17** | **1.5 (1.1–2.0)** | **0.09 (0.04–0.28)** | **−0.6 %** |
| +4, more than it was ever fed there | −0.21 | 1.1 (0.7–1.5) | 0.05 (0.02–0.23) | −0.8 % |

- **+3 is back at releases 1 to 10's fuel**, and there the car itself counted 0.27 a minute, five in 18 minutes: that, and
  not 0.09, is the safe thing to expect. **None at all is not to be had by fuel.**
- **The lambda's shift is arithmetic**: the loop holds the four's mean, so three quarters of a step reach 4 and a
  quarter is taken from each. Under what one drive shows, and the exhaust's mean stays at one. By the level found over CAN
  (+3 / +2 / +2 / −1) 4 would burn some 3 % rich and 1 some 2 % lean at `A6` 36, as on every image to release 10.
- **1 is not to pay again**: it had 29 counts at the pedal's release in 201 min on nought and 20 in 447 since release 13.
- *Not known*: the 3 % beyond what was driven; and whether 4 or 1 did it where the releases moved both at once — each
  cylinder's own fuel with one law for the four is what the network was shown, and the four were moved differently.
- **In release 21, on his word of 1/1/2027**: +3 on 4 alone at the loads 36 and 43, +1 at 50 (`plan.md`). No symptom.

**Read on the car** (release 21, +3 at 4 alone under `A6` 50; `169`–`171`, `light.py dose` and `lam`, `tunestep.py`'s law; *measured*):

| | min | 4's roughness | at 4 units and over, a 1,000 | counts on 4 | the controller there, less the next load's | 1 less 4 by the probe, steps, `A6` 30–48 | from `A6` 50 up |
|---|---|---|---|---|---|---|---|
| foretold | | 0.68 | 1.5 | 0.09 a minute | −0.6 % | | |
| **release 21** | 3.9 | **0.71** | **2.3** | **none** | −0.77 ± 0.30 % | −4.8 ± 0.6, −5.9 ± 1.3, −6.5 ± 1.3 | +0.2, +0.2, −0.3 |

- **As foretold**, on four minutes: at release 20's rate some two counts were due, so none is a sign and no proof.
- **At a light pedal 1 and 4 stand again where they stood before the tuning** (−6.1 on releases 1 to 10), 4 some 4 % the richer; from `A6` 50 up they stay level. That is what was bought, and nothing else moved: the four's mean by the loop is at one.
- **What is left of 4's misfires is behind the pedal's release**: of 55 counts on the three drives with the car moving (6 / 15 / 9 / 25), 52 within 1.2 s of it, two with the engine drawn down under 950 rpm, and one of 4's at 2,052 rpm in 5th, `A6` 47, as the pedal went down — at the edge of the stretch and outside the table.

**Cylinder 2 at part throttle, a knock or so a drive** (28/12 night, *asked before
release 17*: two of the night's knocks on 2 fell at a standing touch of the accelerator —
`147` at 1,452 s, 1,714 rpm, `A6` 45, 3°; `154` at 180 s, 2,284 rpm, `A6` 56, cylinder 2
at −2 besides; `ecuframe.py --knocks`, *measured*).
- **It is as old as the frames**: `120` two (2,896 rpm at `A6` 49 in 3rd, 1,398 at 60 in
  1st), `132` none, `136` one (2,576 at 68, 2nd), `140` one (2,314 at 71, 2nd), `144` one
  (3,001 at 52, 2nd), `146` one (2,364 at 127, 2nd), `147` one — **always cylinder 2,
  always one event, 1,400 to 3,000 rpm as the pedal goes down**, on releases 10 to 16.
  New is only that the car stood; the touches of the stand after a write and of the
  twin's list are why there were any.
- **No image moved the spark there**: release 16's rows are 4,000 and 4,600 rpm at full
  load, release 14's earlier spark ends at a load of 40, and the cylinders' own cells act
  from 4,000 rpm and a load of 138 — cylinder 2's −2 was not in force at the second.
- *Not known*: whether it is the burn or the sensor's window catching a valve or the
  rods as the load turns over. One step of 3°, put back in seconds. **No symptom** (*the
  owner*, 29/12); watched with the rest.

**The night's pulls on the display** (27/12, about an hour to 01:45, 46 km, the MFD in,
no capture; release 13; *the owner*, and page 5 as photographed). *Owner*: many pulls,
long ones in 5th nearly to the limiter; the first two wholly without a knock, then
cylinder 3 knocked once in each. *Measured* (the display): **Knocks 4** over the drive
— every step of the ECU's on any cylinder's retard, a stored value put back none; by
the same rule `140` counts 6 and `136` 29 — **DrvRetard 3.00 °CA, on cylinder 3**, the
pull's 1.50 at the photograph (3.00 at most; on 2 then, 3 at most); 169 Nm and 94 kW
at most, the air 118 g/s, the oil 97 °C at the stop.
- **It is `140`'s picture, not `136`'s**: one step of 3 °CA late in a long pull in 5th,
  on 3 (and on 2), put back within seconds; nothing early in a pull, nothing on 1 or 4.
  *Not known* from a display: the seconds at full throttle, the intake air at each
  knock, the engine speed — so no rate against his 0.3 a 10 s can be made of it; one
  knock in a pull of 75 s would be 0.13.
- **The owner's word, 27/12: the knock as it is is acceptable to him, and he goes on
  watching it** on the display, drive by drive. No step back at 5,600 rpm, no drive
  made to read the row at 5,000 rpm in cold air; captured pulls are read as they come
  (`knockbus.py`, `ecuframe.py --knocks`), and one that reads like `136` is said to
  him at once. **Closed the same day at his word** (above).

**The spark over CAN** (the same night, `120`, `128`–`130`; `tools/tunestep.py`;
full throttle in 4th and 5th where the step acts; a step 0.75 °CA earlier).
*Measured*:

| engine speed | steps added | s | knocks | a 10 s |
|---|---|---|---|---|
| 3,000–4,300 rpm | +2 | 90 | 1 | 0.11 |
| | +3 | 47 | 0 | |
| 4,300–4,800 | +2 | 71 | 1, in warm air | 0.14 |
| | +4 | 41 | 3 | **over** |
| 4,800–5,300 | +1 | 63 | 0 | 0 |
| | +2 | 40 | 3 | **over** |

- **+2 / +2 / +1 at 4,000 / 4,600 / 5,000 rpm is within his limit in cold
  air**, by some 65 to 90 s a stretch — provisional, as so few seconds are.
  *By the ECU's own maps* it brings 0.6 to 1 % of torque at the first two and
  0.3 to 0.5 % at the third.
- **In warm air it is not clean**: from 20 °C one knock in 18 s at 4,300–4,800
  rpm — `130` at 1,027.7 s, cylinder 1 by 4.5 °CA at 4,572 rpm, `A6` 141, 5th, the
  intake at 30 °C, the pull after sixteen minutes at the idle. **So nothing was
  kept.** The intake-air map takes nothing off at 4,000 rpm under 40 °C and
  about half of the row at 5,000's there (`../../ecu/README.md`, *The spark by
  the intake air*).
- **Who knocks**: over the four captures 14 knocks, **cylinder 2 ten, 3 three,
  1 one, 4 none**; seven of them on `129`'s +3 / +4 / +2, six on 2. At nought
  (`120`, nineteen pulls) two at full throttle, 2 at 5,216 rpm and 3 at 5,879,
  and two on 2 at part throttle.
- **What became of it**, on his word (24/12): into release 11's main map, the
  warm air answered by the intake-air map (written 24/12, 03:38; *Release 11
  read*).

**The whole range gone through** (24/12, *the owner*: anything else in the
engine's running that is worth going through or mending; the drives of
`94`–`132`, some sixty figures; *measured* unless marked, scratch scripts).
**Nothing is broken in it.**
- **Full throttle**: λ 0.91 to 0.93 from 2,500 rpm to the top, after 032's
  part-load cell (0.95 to 0.97 just after a write); the injectors open 67 to 76 %
  of the time at the top; the load's cap never bites; the air a stroke at its
  most 514 mg, at 4,375 rpm. The knock goes with the intake air (0.9 / 1.4 /
  2.8 % of the half seconds by its thirds) and with the spark (0.4 / 1.5 / 3.7),
  not with λ.
- **Part throttle**: a step of the throttle has its fuel within half a per cent
  (404 steps; two to three per cent rich for half a second after a large lift);
  a pedal taken up from shut has no hole, the ECU's torque at its wish in 0.4 to
  0.6 s; over 512 upshifts the engine falls more slowly than he shifts and does
  not hang. At a load under `A6` 40 the spark stands 5 to 12° under the ECU's
  own best (release 14 raises the column at a load of 30 by 6° to 3,000 rpm, less to nothing at
  4,000: `plan.md`, *Release 14*).
- **The rest**: the supply 13.16 / 13.53 / 13.77 V at the idle (1, 50 and 99 %
  of the time), the coolant 92 to 99 °C, the altitude factor 0.98 to 0.99, the
  front probe 0.00 to 0.73–0.79 V with no ageing, the knock sensors' levels 20 /
  28 / 10 / 8 and steady, no fault on any capture; the ECU's burst takes 10.6 ms
  as on the factory's code, so the code added costs it nothing; the warm idle
  burns 0.98 ± 0.03 l/h.
- **The secondary air's readiness seldom completes, and it is no fault**
  (`C51D`, VCDS 100: its bit alone still open at the end of every capture from `94`
  to `135`). *Read in the code, the asking run at the desk*: its test is asked for at
  a start with the coolant some 10 °C and more under where it last stood. **It has
  completed three times since** (`evidence.md`, *Other*, 28/12): on `136` — a start at
  16 °C with no write between, the bit closed at 50 °C, at the first idle, as reasoned
  here — and at the first starts after the writes of releases 14 and 15 (`143`, from
  16 °C; `146`, from 62 °C after a stop at 97 °C, the bit closed 19 s after the
  start). So **a write does not always set that memory to nought**, as this line had
  it until 28/12 (*not explained*: the starts after the earlier writes did not ask for
  it). **The pump runs for some four seconds at the idle and the ECU ramps the lambda
  controller rich off the loop meanwhile, to +18 to +30 %**: its own test, not a
  mixture fault. **Which tests are left is said in words** (`tools/readiness.py`, 28/12:
  on the fault page, in `ecuclear.py`'s listening and in the live page's header).

**The stroke's scatter by load** (the same script; the four cylinders'
standard deviation of an evaluation, the median of the drives): 0.9 at
a standing idle; **1.0–1.2 at `A6` 20–30 from 1,200 to 3,500 rpm and
at 30–40 to 2,500**, 0.6–0.8 at `A6` 40–110 from 1,600 rpm, 0.8–1.1 from
110, 1.2–1.8 at full throttle over 4,000 rpm (0.6–0.8 on the overrun to
3,500). The light cruise is the least even running the engine has off
the idle, against the lowest threshold; the lambda controller's mean
there is its largest too, +1 to +2 % (`lambda-adaptation.md`, *The loop
by engine speed and load*).
**The spark there is two different ones** (0x6B1 on `101` and `109`, at
1,200–2,500 rpm and `A6` 24–40): 20–26° with the pedal on, **8–13.5°
with it released** — the cells the lift's counts fall in (S3, *Off the
idle on the frame*; `refuted.md` D19, *The closed throttle's flag at a held pedal*;
release 7 brought the released pedal's to the main map's from 1,800
rpm, 22/12 night).
**`tel8r7` read** (`115`, 22/12 night, release 7; `ecuframe.py
--knocks`): one full-throttle stretch, in 2nd to 6,458 rpm with the
intake at 12 °C — **one knock on cylinder 1, 3 °CA, at 5,969 rpm**; five
more at part throttle about 1,280–1,560 rpm at `A6` 57–68 in 1st and
2nd, sixteen stored values put back; 1 / 2 / 3 / 4 3 / 2 / 0 / 1, the
largest retard 6 / 3 / 0 / 3 °CA. The spark's table that release 7 moved
lies under the control's load.

**Why 4, and why the other way round from 3** (*reasoned*; the real
cylinder 4, from the bus; **24/12: 4 burns richer than 1 on the same fuel at
part throttle as at the idle, above — what "fills less" says**): **it is not the other way round** — 4 is a
share short at every load, 3 an amount short only at a small charge;
two things, not one cause with two signs. **Since 17/12 night the
retard is no part of it**: the field that retards is cylinder 2's, and
cylinder 4's own (field 3) almost never moves. What is left for 4: **it
fills or burns a few per cent less** (the crust round its inlet seat,
runner 4's gasket edge, less lift) — which also makes it the least
likely to knock, as 020 has it. **What would tell**: the stethoscope
above each cylinder hot and VW's tappet check, on 4 as well as 3 (*Kept
for later*, 9).

**In the hypotheses** (12/11; no fit-table symbol changed): H5 stays,
weakened at the top; H13 stays; H14 closed
2/12 (`refuted.md` C33; the middle band is not the remap's); H6 fits
that S4 changes between logs; the shared sender earth is against
(`refuted.md` C26). **The idle's ranking is untouched**: S4 is outside
it (*owner's decision*, 9/10).

**In the hypotheses, 17/12 night — the fields by the code** (*the
owner*: yes, bring the hypotheses to it; no fit-table symbol
changed): **H5 is now cylinder 2's window, on G61** — the sensor 1
and 2 share — not 4's on G66; it keeps S4, S5 and S17, and loses
what tied it to cylinder 4: the 2019 P0304, lead 4's loose end
(`refuted.md` C24), the 2–4 % 4 is short, the tick (S22). **H13
gains the top's knock on 3**, the cylinder with the most deposit,
and loses "knock on 4": 4, the second dirtiest, does not retard, and
2, which retards most, is third — so the deposit's order gives the
top's knock and not September's retard. **H1**: a valve of 3 that
does not seat runs hot and can set the charge off at full load
(*general*, weak) — a possible for, where it had nothing. **H20**:
water in a cylinder holds knock down (*general*) — weakly against
on 3. **H6** as before. **The idle's ranking is untouched in its
order** (S4 is outside it); **what is new is a link**: the idle's
weak cylinder is the one that knocks at the top (*How the symptoms
relate*).

### D22. S5 — 026's field 4 (cylinder 2 by the code) reads high (knock sensor voltage) — closed 27/12/2026

**Closed at the owner's word, 27/12, as answered: the engine's own noise.** The
knock sensor on cylinders 1 and 2 (G61) hears more in cylinder 2's window than in
1's, by a fifth to two thirds at 2,500–4,500 rpm, **and as much with the fuel cut
as at full throttle** (22/12, below) — with nothing burning, so no knock. The knock
control judges a window against its own running level, so a steady excess costs
nothing (*reasoned*). Which part makes the noise was not found. The one real knock
is D21's. **What would revive it**: knocks booked to cylinder 2 at a cruise, again
and again, with none on the others.

**A likely link with the exhaust's resonance** (*the owner*, 30/12/2026: not reopened, the link written
down): `166` booked cylinder 2 ten knocks at part throttle in 2nd and 3rd at 2,350 to 2,640 rpm, twice to a
retard of 12.75°, by four decisions within a quarter of a second that 12° less spark did not end (*measured*; D21,
*Release 19's drive*). The exhaust resonates in that range (S17, *owner*), and cylinder 2's window is
the one this sensor hears more in anyway. *Reasoned*: a sound of the body or the exhaust in that window, not a
burn; **spoken for by `167`** (31/12, release 20's page 13): four decisions, some one to three cycles apart (an estimate, from the retard and the engine speed), at a loudness within a tenth
while the spark went 9° later (D21, *Release 20's drive*). **The resonance is
put right first** (*the owner*, 30/12); **its source not found, the ECU leaves it out from release 21** (*the owner*, 1/1/2027;
`plan.md`, *Release 21*): 2 alone, at 2,000 to 3,000 rpm, not at full throttle, a knock only a quarter over the limit.

**S5 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

With no load at all, standing in neutral, cylinder 4 reads 20–70 % above
cylinder 1 from about 1,400–2,700 rpm; above about 3,350 rpm the excess
moves to cylinder 1. So **not knock** — knock needs cylinder pressure.
At idle all four sit on the floor. 1 and 4 reading twice 2 and 3 is
explained without a fault (`refuted.md` B2). ⚠ 026 includes the ECU's
amplifier factor. **Fields 1 and 4 are on the same sensor** (the code's
table, 17/12), and by the code — taken as it stands, *the owner*, 17/12
night — they are cylinders 1 and 2, field 4 being 2's (`refuted.md` D21, *Which
cylinder a field is*): the excess is 2 over 1 on G61.
**26/11** (`55`, two warm sweeps): as before — 4 over 1 by 53 % at
2,000–2,700 rpm, so neither the probes' sockets nor the brushed earth is
in S5. **2/12** (`62`, one sweep): **not as before** — 1 over 4 by about a
fifth at 1,400–2,600 rpm and 4 over 1 by 43–46 % at 2,600–3,200; 020 at
zero throughout. *Reasoned*: a band that moves between two warm sweeps a
week apart with nothing done at the sensors points at a source that
depends on the day — a part resonating with temperature, or the engine's
own noise at the speeds held — more than at a sensor's contact. One
sweep: watched; the garage at Step 1 (8/12) found nothing else
(*the owner*: "jinak nic"; `idle-log.md`).
**22/12, on the frame, driving** (0x6B1's four levels, 026's own cells,
by engine speed and `A6`, a scratch script, not kept; `101`, `103`,
`107`, `109`): **cylinder 2's window reads over cylinder 1's by a fifth
to two thirds from 2,500 to 4,500 rpm on every drive, and the same with
the fuel cut as at full throttle** — at 3,500–4,000 rpm on the overrun
1 / 2 / 3 / 4 34 / **58** / 24 / 23 (`103`) and 37 / **56** / 29 / 24
(`107`), at full throttle there 39 / 50 / 28 / 37 and 45 / 56 / 30 /
36; level with 1 under 2,500 rpm. So what G61 hears in 2's window is
there with nothing burning: the engine's own noise, not knock, as in
neutral — and in `103`'s part-throttle spell on 2 (`refuted.md` D21) the window read
88 against 38 at `A6` 55–90, its highest. *Reasoned*: the knock control
judges a window against its own running level, so a steady excess
costs nothing; one that comes and goes at a cruise is what it would
book as knock (H5; `../proposals.md` C26).

**Its links and its places in the rankings, as they stood in `open.md`:**

- S5 ↔ the knock, S4 (closed 27/12, `refuted.md` D21) — **very likely one thing** — same window — field 4's, cylinder 2's by the code (17/12), on G61 — same speeds; S5 needs no combustion
- S5 and the knock (S4, closed) ↔ S1/S3 — **possible through cylinder 3** (17/12, *reasoned*) — by the code the knock from about 5,900 rpm is cylinder 3's (020's field 2), the cylinder of the idle's deficit and of 014's misfires; both fit the most deposit of the four (H13) or a valve of 3 (H1), neither shown. Still no retard and no 026 signal at idle, and the field that has retarded since September is cylinder 2's, the strongest at idle.
- S17 ↔ S5 — **possible** (27/11, *reasoned*; with S14, the owner's guess) — on 26/11 4's excess over 1 in 026 stood out most at 2,000–2,700 rpm, S17's band of 15/10; one log, and S17's band is wide (*owner*, 27/11)

**The test kept for later, as it stood:**

- **8w, field 4's knock window — cylinder 2's by the code** (S5, H5;
  *the owner*, 15/11): **G61's** connector looked into and its bolt
  torqued to VW's figure (by the code field 4 is on G61 with cylinder 1).
  *Its second part, 020 with 014 through a warm stop, left 17/12: 020
  reads nothing under the load gate, and the field is not cylinder 4's.*
  Its exhaust part (S17) was asked of the garage at Step 1, which found
  nothing else (8/12).

### D23. S11 — A hiss at the back of the engine at a warm idle — closed 27/12/2026

**Closed at the owner's word, 27/12, as accepted**, in his own reading the
throttle's air past the nearly shut plate. **It was never tested**: a leak ahead of
the probe (`open.md` H2) is not excluded by it. **What would revive it**: the hiss
grown, or heard anywhere but at the throttle and its hoses.

**S11 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

*Owner*, from 26/9; outlived the new breather and cover gasket. Heard
**on the right side, near the throttle or the hose from the MAF**, only
with his head by the hoses (14/10); moving and covering the hose by hand
changed nothing. On 16/11 heard clearer **a head's height lower**, to his
ear a fault; **17/11 still there on the new lower gasket** — **not the
lower joint** (`refuted.md` C28). Left: the throttle's own air past the
nearly shut plate (*general*) or a leak ahead of the probe (H2). No test
planned.

**Its links and its places in the rankings, as they stood in `open.md`:**

- S11 ↔ S1 — **untested** — if the hiss is a leak, H3 or H2; the owner reads it as the throttle's own air

### D24. S19 — P0172 stored, too rich — with one start that died at once — closed 27/12/2026

**Closed at the owner's word, 27/12**: the code came once, 24/10, and has not come
back; **what caused it was not found**. On the ECU's own frames since 19/12 the two
cells of 032 all but cancel at the warm idle, +1.0 % together
(`lambda-adaptation.md`, *At the warm idle the two cells cancel*), so no standing
excess of fuel is left there to explain. **032 goes on being read and ranked in
`lambda-adaptation.md`**, the part-load cell's own +5 to +8.6 % with it. **What
would revive it**: P0172 or P0171 stored again, or another start that dies at
once.

**S19 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

**032's idle cell — every reading, what the data say and its causes
ranked — is `lambda-adaptation.md` since 28/11**; this entry keeps P0172
(*condensed 2/12/2026; the full text and the reading table as they
stood in canfuel's [`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md)*).

**16556 / P0172, bank 1 too rich, 35-00**, found on the night of 24/10,
**the first since 5/2019**, in the same window as **the one bad start**
of that afternoon (caught and died at once after 4 hours parked nose
uphill); **suspected to be one event** (*owner's decision*, 24/10): one
cause that puts in too much fuel, once at the start and once later in
closed loop (*reasoned*). It cannot be dated more closely: VCDS's
reading carries no freeze frame (the ECU's own, for a generic reader, was not
read then — `vcds.md`). **What sets it, read in the code on
22/12** (`ecu/README.md`, *The adaptations — learnt, applied, limited,
reset*): **the idle cell at −17.2 %** (P0171 at +17.2; the part-load
cell files P1128 / P1127 at ±22.7) — not the −10 % of VW's table, as
25/10's −12.5 % for 40 s with the memory empty had shown ("not known"
here until then). **Not back since**; the lowest reading since is
12/11's −14.8.

**What stands** (`lambda-adaptation.md`): **the idle cell −4 to −9 % on
every settled reading since 25/10, the part-load cell +2 to +9 %** — the
second one error of gain, alike from 4 to 50 g/s of air (24/12) —
a standing cause below the code's threshold; **on the frames since
19/12 the idle cell only takes back the part-load cell, which is
applied at the idle too** — the two together at the warm idle +1.0 %
(`lambda-adaptation.md`, *At the warm idle the two cells cancel*). **No repair moved the idle
cell towards zero past its noise**: both MAFs, both sets of injectors,
both pairs of probes, both maps, the fuel, the regulator's reference
(C20), the purge (C30), the meter's plug and the ECU's earth cleaned
(C27), the probes' sockets (C31), the new rear probe (C32) — **but the
first drive after the earth was brushed, 25/11, −1.6 %**, back at −6.3
by the next day (C27, not revived on one drive). The −6 % is the
engine's own, learnt with the purge valve shut. The misfires make it
richer, not leaner (an unburnt charge reads lean); a meaningful intake
leak would push the other way (`refuted.md` A7). **Left**: fuel from the
oil through the breather (M1, ranked first, *agreed with the owner*;
8ag), a leaking injector or high fuel pressure (8u), the ECU's supply
(H22) and its earth — **renewed 10/12** (`plan.md` Step 2), read on
this cell over the drives after it: from zero to −3.1 on the first
(`66`), then −6.3 and −5.5 (10/12) — back in the band, so not the
earth (`refuted.md` C27).

**Its links and its places in the rankings, as they stood in `open.md`:**

- S19 ↔ the bad start of 24/10 — **suspected one event** (*owner*) — same window, both what a cylinder flooded while standing gives (S19)

### D25. S26 — A loud squeal from the engine bay now and then — reopened 11/12; the radiator fan first — closed 27/12/2026 (reopened the same evening)

**Reopened 27/12, 22:22, at the owner's word**: heard again at a warm stop, at about the
end of the radiator fan's run (`evidence.md` S26). The entry below is as it stood at its
closing.

**Closed at the owner's word, 27/12, the second time** (the first: D17), **its cause
not found**: very rare, the last on record 11/12. The radiator fan's motor is the
first suspect, by its falling pitch, and was not looked at. **What would revive
it**: heard again; then its time against the fan's cycle.

**S26 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

*Added 28/11 at the owner's request; closed 10/12 at his decision
(`refuted.md` D17); **reopened 11/12 at his decision**: "the sound we
suspected the pulley of has come back, right now"* — at a warm idle of
about 15 minutes after a short gentle drive (*owner*, 11/12, about
09:00–09:12; no capture; the coolant 95 °C at 09:12). **Before** (*owner*,
28/11): from time to time a loud squeal, "as if something with dragging
bearings had started turning", often after the A/C was switched on but
not only then. **Recorded once from the cabin, 1/12** (3.8 s, warm idle,
787–806 rpm): **a pure tone at about 600 Hz** with its harmonics, **its
pitch not following the engine**, stopping within a quarter of a
second. **Step 1** (8/12) renewed the ribbed belt, the alternator, the
water pump and the timing belt's tensioner and idler; not heard on four
drives after it, so closed.

**What the owner rules out** (11/12): **the A/C** (off), **the steering
pump** (the wheel untouched at idle), **the ribbed belt** (looks all
right). **Where**: from the middle or the right of the bay. **How it
goes** (*owner*, 11/12): **a higher pitch first, then a little lower,
fading, and from a certain pitch it stops; about 10 s as a rule** — and
**every time at idle**.
*Reasoned*: a pitch that falls steadily while the engine holds its idle
is **something slowing down that the crank does not drive** — every part
on the ribbed belt (the A/C compressor's pulley bearing included, which
turns whenever the engine does, the clutch in or out, *general*), the
tensioner, the steering pump, the new belt, cannot fall in pitch at a
steady idle. **The radiator fan's motor fits**: switched off or down a
stage at the end of each cycle, it coasts down over seconds, and a dry
bearing squeals by stick-slip in a band of speeds; it runs **at a warm
standing idle** on the coolant's cycle (92–100.5 °C every 74–90 s, S1,
*The radiator fan's cycle*) and **with the A/C on** (*general*); it sits
at the front, across the middle. 1/12's 3.8 s are not against it (a
2.4 % span of engine speed settles nothing; it may hold only the end of
a run-down). **The secondary air pump** runs only after a cold start, so
not at a warm idle. Driving, the fan seldom runs in winter, which fits a
squeal at idle only. *Not known*: whether the fan was running or had
just stopped on 11/12.

**It bears on the idle not at all** (*reasoned*: the squeal of
28/11–8/12 went with no change in the grade), so it stands outside the fit
tables. *That is the squeal*: the ribbed belt's drive as such is suspected in
the scatter of all four since 24/12, and the fan's electrical load, not its
bearing, moves the grade (S1, *The electrical load*). **How often** (*owner*,
11/12): **very rarely and at random — this time after about four hours
of driving since the last**; his reading: a bearing that sticks now and
then. **Not pursued until it comes more often** (*the owner's
decision*, 11/12). **Tests** (kept for when it does): **engine off and
cold, the fan's blade turned by hand and let go** — rough, noisy, with
play, or stopping short is a worn bearing; the compressor's pulley, the
tensioner and each pulley the same way; a phone recording of the next
squeal from the engine bay against 1/12's 600 Hz. On a captured drive
its clock time is set against the fan's cycle (the coolant on 0x288
and the load step in 0x280 b7).

### D26. S29 — The rear probe swings with the front at a warm standing idle — closed 27/12/2026

**Closed at the owner's word, 27/12, as accepted**: the converter's store of oxygen,
shrinking as it cools at the idle's small flow, is the likeliest cause (*reasoned*;
on the smaller swing the rear stands steady for the first seven or eight minutes of
a hot stop and only then swings), and it bears on the idle not at all. **Air drawn
in between the probes is not excluded**; the exhaust's knock, `open.md` S17, stays
open for that flex. **What would revive it**: a catalyst fault, or the rear
swinging from the first minute of a hot stop, or while driving.

**S29 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

*Added 1/12 at the owner's decision*, once the dips proved not to go
with cylinder 3. **What is seen** (*owner*, 1/12, VCDS 036 at `56`'s warm
stop): the new rear probe mostly at 0.5–0.6 V, dipping to 0.1–0.3 V.
**Measured** (`56`): from the third minute of the stop **the rear
switches 0.09–0.72 V in step with the front probe, about 0.3 s behind
it**; the first two minutes steady at 0.44–0.51; at short stops from
the first minute; driving at 2,000 rpm and more 0.5–0.7 V. **Not
cylinder 3's**: its low samples go the other way to 3's deficit and
with neither its weak strokes nor 014. **Seen before on other probes**
(10/11 the first new rear probe; `53` the old one), so it is the
exhaust's, not this probe's. **What can give it** (*reasoned*): the
converter's store too small at idle's flow (new since 10/9, with a
universal front pipe); air drawn in between the front probe and the
converter at idle (H2's second zone, S17's flex). **It bears on the idle
not at all**, except through the ECU's rear trim. **The idle or the
belt?** (*the owner's question*, 2/12; *reasoned*): the rear swings
with the front because the front loop's lean and rich halves pass the
converter's store, not because of how the gas was burnt — measured not
to go with 3's part (above), and a tooth of cam timing changes the
burnt gas kept on all four, not the oxygen the loop swings about its
set point, so H24 (settled 8/12, `refuted.md` C34) had no path to it. "A rear probe
that follows the front means a worn converter" is the road rule
(*general*), but this converter passed the ECU's own test, 046, on
24/9 and 10/11 (`refuted.md` C5, D13), and the swing begins only in
the third minute of a stop, steady while driving and for the first two
minutes — what a store that shrinks as the converter cools at idle's
small flow gives (*general*: the store is the washcoat's and falls
with its temperature); a universal converter may carry less of it
(*general*, not measured). **Tests** (proposed, not planned): the
owner's catalyst check, 046, with the new rear probe (his, never
Claude's); 036 beside 033 at a captured warm stop with a minute at
2,000 rpm in neutral. S17's flex was asked of the garage at Step 1,
which found nothing else (8/12).
**From the frame** (the audit's A014.4, read again from 0x6B0's
`rear`): the rear's first fall to 0.45 V after the first minute at
**7:59 on `94` and 7:50 on `97`** (`91` 7:20), its sd 0.019 and 0.024
V in minutes 1–7 against 0.252 and 0.256 V in 15–20 — the late swing
following the front by about 0.52–0.56 s; on both stops with no swell
of 3, the heaters on and the loop's states steady. It repeats, at
about the eighth minute; it names no cylinder.
**`wot3b`** (`88`, 18/12 night, 033 036 037 as measuring blocks for
three minutes, 37 minutes into the warm stop): the rear **0.085–0.745
V, median 0.535 V, over 0.63 V in 39 % of the samples** and jumping by
more than 0.3 V between half of them — the same swing as `56`, and the
highest-lying of the six warm-idle logs of 036 on file (medians
0.14–0.59 V, at most 13 % over 0.63 V). 037.3, the rear loop's
integrator, **0.0 throughout**. What it says of the rear trim:
`refuted.md` C39 (the richer bias, dropped 18/12 night).
**19/12: steady for the first minutes of a hot stop** (*owner*, on the
converter's 3.0: the rear holds 0.63–0.65 V "as it should" and then
swings, much slower than the front; a video at 03:41 in the display's
album, the rear 0.16–0.69 V changing every few seconds, the front every
second). **Measured** (`91`, the frame 0x6B0 every 40 ms, the
nine-minute warm stop straight after twelve pulls): **minutes 1–7 the
rear 0.52–0.70 V, median 0.61–0.67, not one crossing of 0.45 V**, the
front crossing it 98–238 times a minute; **from minute 8 it swings**,
16–38 crossings a minute — taken every 0.9 s as VCDS does, 8–9 jumps of
over 0.3 V a minute. Before: the logs of 036 at warm stops of
12–15/11 (the earlier rear probes) 7–26 such jumps a minute from their
first minute, `56` (1/12, this probe) from the third minute, `88`
(18/12, 37 minutes into the stop, already on the smaller swing) 28–37.
**Why** (*reasoned*, one stop): the lambda controller's smaller swing
(6 / 20, since `image`, `85`, 17/12) sends less oxygen past the
converter in each half cycle, so a hot store takes all of it and the
rear sits at a working converter's 0.6–0.7 V; as the converter cools at
idle's small flow its store shrinks (*general*) and the rear follows
only what several half cycles add up to — slower than the front. It
bears on S29's first cause (the store too small at idle) and not on air
drawn in ahead of the converter, which would not wait seven minutes.
**What would settle it**: a second long hot stop with the frame, and a
stop after a gentle drive, where the converter starts
cooler.
**The cylinders' ripple behind the converter** (21/12, `probecyl.py`;
S1, *The mixture by cylinder, from the front probe*): the front probe
carries a ripple once an engine cycle, 20 to 70 mV, and **the rear
shows 0.02–0.4 mV of it through the first ten minutes of the six long
stops of `94` and `97`–`101`, then 0.9–3.1 mV** (standard error
0.5–0.7), 2 to 6 % of the front's — on every one of the six from the
piece that starts at the tenth minute. The same clock as the slow swing's start
(the eighth minute, above): the hot store takes the whole of a ripple
150 ms long, and from about the tenth minute a few per cent of it comes
through. For the store that shrinks as the converter cools; no cylinder
named by it.
**The rear loop answers it, by the front loop's hold** (21/12, `103`'s
warm stop on 0x6B3, the front probe at every conversion; `ecuframe.py
--lambda`; `ecu/README.md`, *The rear loop and the bias*): the time the
lambda controller waits on the lean side before it jumps up, read half
a minute at a time against the rear probe — **none with the rear at
0.535 V** (the stop's first half minute, the jump up a pass after the
lean reading), **2 updates at 0.555 V, 7 at 0.575, 9 to 12 at
0.59–0.65 V**, 037.3 at −1 throughout. So the rear loop's proportional
part works at a warm idle — it was *not read* in the code — and leans
the front loop a little as the rear probe climbs to its 0.63 V. **In
mixture under 0.1 %**; it moves nothing of the idle and is not 032's
(`lambda-adaptation.md`). One stop of eight minutes, before the slow
swing's start.
**The ripple behind the converter, C14's evening** (22/12): 0.02 and 0.3
mV in the first ten minutes of `107`'s and `109`'s stops, **1.4 to 2.6
mV through `110`–`114`**, which stood on after `109`'s stop with no
drive between — the same clock again, the standing and not the set.
**At the cruise the rear stands higher since 22/12** (24/12, *measured*):
0.35 to 0.56 V on the captures to 21/12, 0.56 to 0.61 since; *not known* why.

**Its links and its places in the rankings, as they stood in `open.md`:**

- S29 ↔ S1/S3 — **none** (1/12, measured) — the rear's dips go the other way to 3's deficit and its weak strokes, and nothing with 014 (S29)
- S29 ↔ S17 — **possible** (*reasoned*) — a flex cracked through between the front probe and the converter would draw air at idle (H2's second zone)

### D27. S30 — The driveline's play — a jerk at a crawl and on moving off — closed 27/12/2026

**Closed at the owner's word, 27/12, as accepted**: the driveline's play, known and
not pursued since 17/12. **What would revive it**: the jerk grown harder or more
frequent, or a knock with it.

**S30 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

*Added 2/12 at the owner's decision* (*the owner*: "the car still
jerks, but that really is the driveline's play"), out of S12, whose
first part it was. **No hypothesis**: the cause is named in the
symptom, so H12 (driveline play) became this symptom the same day; its
entry as it stood is in
canfuel's [`0150ac1:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/0150ac1/docs/engine-health/open.md), the heading *H12*.
**17/12** (*owner*, `85`; `refuted.md` D18): the tip-in cleaner and the
hesitation after an upshift gone on the fitted throttle model; **17/12
evening** (*the owner*): the jerk and the driveline still there — **not
pursued**; S12 closed beside it, and reopened 18/12 as the
hesitation after an upshift alone (S32 from 23/12, closed 24/12: D20).

**The jerk** (*owner*, reopened 10/11; its earlier forms, play and a
sticking pedal, closed in `refuted.md` D6): now and then, creeping
gently or moving off, **one hard jerk, as if the throttle were let go**;
not every time; not the pedal. **The car's speed on 0x1A0 cannot show a
jerk at a crawl** (it steps below 10 km/h; until 24/12 this said the bus);
**0x4A0 can**, each wheel to 0.01 km/h 105 times a second, from 2 km/h up,
in the unfiltered captures. On `47` 014 counted seven single misfires
on the road, **each in a window holding a moving-off**, and at a crawl
014's rises are two thirds 3's (*Off idle*, C). **The owner's reading,
2/12**: the jerk is **the driveline's play**. **Measured in part**:
after an overrun into a pull 3 is no weaker than in steady driving, and
the strokes half a stroke short are four times as many there **on all
four alike** — a load reversal through the driveline, not a cylinder.
**The traction control** (*a note to S12 once, now S30's*, *the owner's
decision*, 16/11): its torque request twice since September, both at a
full-throttle 1→2 change with real wheelspin; a misfire cannot fool it
(it takes torque away). **Counted 18/12** (*the owner*: the hesitation
after an upshift came in 4th and 5th too, where the car never spins a
wheel and it cannot be the traction control — right): its request
stands in **3 of the 413 full-throttle reopenings** on file (`40` at
3,575.6 s, `67` at 1,608.5 s, `82` at 2,446.4 s), **each in 2nd gear
after a 1→2 change — none of the 148 in 3rd, none of the 142 in 4th
and 5th**;
the hesitation itself is in `refuted.md` D18, *The hesitation after an
upshift, read on the bus*.

**The closed throttle's flag** (22/12): the ECU's flag for a released
pedal chatters at a light held pedal and steps the spark 11–13° with
each turn — read in `refuted.md` D19, *The closed throttle's flag at a held pedal*,
which the owner reopened on it; a jerk "as if the throttle were let
go" at a crawl is what one closing of the flag would be too, or the
play, as he reads it — not told apart, and not asked of this symptom.

**How much play there is** (24/12, *a model fitted to the recordings*): 36 / 33 /
28 / 27° of crank in 2nd / 3rd / 4th / 5th (D28, *What the recordings show of
it*).

**Not the idle's timed spark coming on** (24/12, *measured* on the wheels' own
speed, 32 captures, 10.4 h of rolling; scratch scripts). With the pedal up, the
ECU goes over from firing by the crank's angle to firing by time at the engine's
first dip under its idle speed, and back at the pedal (`../../ecu/README.md`, *The
idle's spark stabiliser and its air regulator, as they are*). With the clutch, the
brake and the road quiet that came five times; the spark did not step at it (−5 to
+6°) and the car did what it does without it (−0.01 ± 0.11 m/s²; an ordinary
release is −0.67). **Of the 101 hard jerks back** — 0.8 m/s² and more, in gear, the
pedal up and still, 2.5 to 25 km/h — **none had it in the half second before.** What
did stand at them: a bump of the road at 73 % (at random 27 %), and of the 57
without one 25 **where the clutch meets**, the engine's speed and the wheels' coming
together (44 % for 9 %). *Reasoned*: that is the one thing found that fits the
owner's words, but no "teď" for this symptom stands on any capture, so none of the
101 is shown to be what he feels. **No change of the ECU follows from it.**

**What H12 held** (kept here): **not the idle's dips** — the MAF swap
halved the dips; play repeats every 360°, the pairs 1+4 and 2+3, while
the dips sit on 3 and 4, 180° apart; play makes no unburnt charge. **The
clutch minutes** (12/10): pedal up no rougher than down — not the
gearbox side (`refuted.md` D15). The crank pulley's damper fine by eye.
**Tests**: none planned; "teď" at a jerk on a captured drive.

**Its links and its places in the rankings, as they stood in `open.md`:**

- S30 ↔ S3 — **possible, weak** (*reasoned*) — 014 counted seven single misfires on `47`, each in a window holding a moving-off; the owner reads the jerk as the driveline's play (S30)

### D28. S31 — A jerk as the pedal is released — closed 27/12/2026

**Closed at the owner's word, 27/12, with S30 (D27), as accepted**: by the recordings
the same play taken up from the other side as the net torque goes through nought
(*reasoned*), not the fuel's cut and not the spark's table. It is still felt; no
change of the ECU is planned for it (the ECU's own part is in release 21 since 1/1/2027, at his
question: `plan.md`; *Read again 1/1/2027*, below). **What would revive it**: the
jerk grown. **The ECU's part of it, how hard the play is met, is a symptom of its own
since 1/1/2027, S33 (D30, closed 2/1/2027), at his word**; this one is the play and stays closed.

**S31 as it stood** (moved here whole; a symptom or a hypothesis named below
without a file is `open.md`'s unless it has been settled since, in *Hypotheses
settled* and *Symptoms closed* of `open.md`'s *Where it stands*).

*Added 22/12/2026 at the owner's decision* (*the owner*, the same
evening: "the other direction is a problem too, though I never made it
a symptom: when I let go of the throttle the car always jerks a lot";
then: "yes, make it a symptom of its own"). **Every time, by his word**
— not now and then, as S30's. Since when is not said.

What is known beside it:
- **By the code and the frames** (`../../ecu/README.md`, *The closed
  throttle's flag, and the spark it switches*; `refuted.md` D19, *The closed
  throttle's flag at a held pedal*): at a release the ECU's flag for a
  closed throttle turns and the spark goes from the main map to the
  idle's table in one step — 23–28° to 12–15° at 1,500–3,500 rpm, 11
  to 13° — with the fuel still on; the overrun's fuel cut follows.
  *Reasoned*: the engine's work is taken away in two steps a moment
  apart, the first a step of spark at the instant the pedal comes up.
  The factory's table (its rows from 1,800 rpm), in every image so far.
- **The driveline's play** (S30) reverses at every release whatever
  the engine does (*general*).
- **Which of the two he feels is not known.** Release 7, which took the
  spark's step out of the idle's table for S12, lets the spark fall
  with the load after a release instead of at once: if the jerk at a release was
  smaller on it, it was the spark's step; if the same, the play
  or the fuel cut (*the owner*, 22/12: "it may help here too").

- **On release 7** (`115`, 22/12 night). *The owner*: on the drive "now
  and then it still jerks when lifting off", then "more of those jerks
  at the release, but about as before"; asked again on 23/12: **the same to him**. *Measured*: the spark no longer drops as the
  switch closes; it goes from 25° to 10–16° as the load falls through
  26 to 22, a third to half a second later and still within a tenth or
  two, and the fuel's cut follows at 1.2 s. **So the spark's step at
  the switch was not it**; what stands is the fall at the load of 22–26
  (the column `../proposals.md` C30 would have raised; dropped 24/12, below),
  the cut, and the play.
- **With the clutch in** (*owner*, 22/12 night, new: "on shifting, the
  clutch pressed and the pedal let go, the engine speed goes up a
  little; nothing serious, but a bit, yes"). *Measured*: **48 rpm at the
  median over 34 such releases on `115`, 60 and more in 38 %**, the peak
  about 0.35 s after the switch closes; 33 rpm over the 127 of the nine
  drives before, 60 and more in 25 %. *Reasoned*: release 7's: the spark
  stands 10 to 12° earlier for the first third of a second after the
  switch closes, while the actuator still holds the plate open and the
  engine has nothing to pull. **Not a symptom of its own** (*the
  owner's decision*, 23/12). What would lower it is less spark at 1,800–3,000
  rpm in the table's second column, which is the step at a held pedal
  back in part.
- **On release 9** (`116`, 23/12 night), the cut 0.4 s later at a
  release: *the owner*: "completely solved for me, not a single jerk" —
  **asked the same day whether that takes in the jerk at a release: no.**
  The symptom stands. *Reasoned*: the cut half a second later did not take
  it away, so of the three left above the fall of the spark at a load of
  22–26 and the play are the likelier (measured since: the play, next).
- **What the recordings show of it** (24/12; 338 releases in gear on twenty
  drives of `94`–`132`, the wheels' own speed on thirteen of them; *measured*
  unless marked; scratch scripts). **The kick comes as the engine's net torque
  goes through nought**, 0.2 to 0.4 s after the pedal, and alike every time: in
  3rd −22 ± 2 and +24 ± 3 rpm within a third of a second, in 2nd, 4th and 5th of
  the same size. Lined up on the fuel's cut a quarter of it is left, at the wheels
  nothing. **It is the drive's play taken up from the other side**
  (*reasoned*): two masses with play between them, fitted to the engine's speed
  alone, have 36 / 33 / 28 / 27° of crank of it in 2nd / 3rd / 4th / 5th, and
  give the wheels' speed, which the fit never saw, to R² 0.83 / 0.85 / 0.78 /
  0.68. The looseness is S30's; **S30 and S31 stay two symptoms** (*the owner*,
  24/12/2026).
- **Refuted: a softer spark with the pedal let go** (24/12). The same model
  wants 15 % less swing at the wheels at gentle lifts from release 7's table;
  the car gave **19 ± 3 % more** there and 4 ± 11 % more in the engine's speed (307
  releases, the pedal, gear, speed and torque before held alike), and he felt the
  same. No change of that table is worth building for this: **the column at load 22
  raised too, `../proposals.md` C30's last step, was dropped on it** (*the owner*,
  24/12/2026). The ECU's own damping
  of the driveline by the spark runs only at 960–2,200 rpm and does nothing that
  can be measured at a release. Untried: how fast the air is let go
  (it was `../proposals.md` C52, declined by the owner 27/12/2026), on the word of that same model.
- **Read again 1/1/2027** (*the owner*, after a drive in a new Škoda Superb: far less
  of a jerk of the whole car there at a release and in a change of gear; could the
  ECU let the engine's work go less abruptly, the engine braking and the fuel's cut
  kept, the cut's wait up to 2 s if it were the only way). **The play stays closed as
  accepted; what follows is S33's evidence.** 1,411 releases with the car
  moving on `94`–`168`, 465 of them in gear with the brake untouched and the pedal
  let go 1.2 s and more; the engine's speed less the gear's own at the road's speed
  ("the twist"), the ECU's torque as 0x280's b1 less b6 at `lab/road.py`'s 1.06 Nm a
  count; *measured* unless marked; scratch scripts. How the air is let go is in
  `../../ecu/README.md`, *The dashpot*.
  - **The course of a release from a light pedal** (release 7 on, 2,000–2,600 rpm):
    the flag at 0; the plate falls with the dashpot, 37 % of its way left at 0.3 s;
    the load 45 → 26 at 0.3 s → 20 at 0.5 s → 14 at 1 s; the ECU's net torque through
    nought at 0.29 s; **the engine falls 40 to 65 rpm under the gear's speed by
    0.47–0.6 s and swings back** — the play crossed and met; the spark falls 20° from
    0.4 to 0.8 s, as the load goes through 26 to 22; the fuel is cut at 1.0 to 1.6 s.
    The car's deceleration is half there at 0.24–0.34 s and nine tenths at 0.62–0.78.
  - **The kick's size** (the twist from its lowest to its swing back, 1,800–3,200 rpm,
    release 7 on): **95 ± 4 rpm in 3rd, 91 ± 5 in 4th, 90 ± 2 in 5th** (84, 36 and 68
    releases of `116`–`168`; `tools/liftscan.py` by its rule of 2/1/2027 — the scratch reading of the
    same day had 63 ± 6, 80 ± 6 and 90 ± 2, its band for "in gear" narrower than the hardest
    kicks in 3rd, which it left out); by that older band, before release 7 69 ± 7, 83 ± 7 and 84 ± 3 (16, 8, 16) — in the engine's
    speed release 7's table is told in 5th alone, 7 ± 4 % more.
  - **It goes with how much torque the engine takes in the quarter second behind the
    crossing**: in 3rd a fall of 37 rpm under the gear's speed at 4.0 Nm, 56 at 6.8, 67
    at 10.1 (thirds of 56 releases); over 257 releases in 3rd to 5th the fall as that
    torque to the power 0.58 ± 0.05, 0.45 ± 0.06 with the engine speed held. A play of
    one size crossed under a torque gives the square root (*general*): **half the
    torque there is some 0.7 of the kick, and nothing takes the play out.**
  - **The fuel's cut is not in it**: the twist's swing in the 0.35 s behind a cut is
    32 / 33 / 22 rpm in 3rd / 4th / 5th (20, 44, 101 cuts), and 34 / 27 / 26 in the same
    window just before it. Of 595 cuts from release 9 on, 28 would not come with the
    wait 0.4 s longer and 52 with 0.8 s — the pedal back first. **A longer wait moves
    nothing of the kick**, which is over a second before the cut.
  - **In a change of gear the kick comes just before the clutch**: the clutch lets the
    engine go 0.53 s after the flag at the median (0.44 to 0.61 the quartiles, 460
    releases), where the play is met at 0.47–0.6 s. With the clutch open the engine
    holds its speed for some 0.3 s (45 rpm up at the median, 60 and more in 38 % of
    39), is 243 rpm down at 0.8 s and 503 at 1.0 s; **on `166` his upshifts close the
    clutch with the engine 351 rpm over the new gear's speed** (`tools/revmatch.py`,
    101 upshifts, 0.7 s a shift).
  - **The ECU's torque stretched in time behind the flag** (*modelled*: the measured
    course of each of 149 releases, the fall of the kick by the law above): 8.1 Nm in
    that quarter second today, 6.2 with the air let go 1.5 times as slowly and 5.4
    with twice — **the kick × 0.86–0.89 and × 0.79–0.83**, the crossing at 0.42 and
    0.55 s for 0.29, behind the clutch's opening in most changes of gear; and the
    engine that much later in falling with the clutch open. The ECU's figure is near
    the free engine's own fall (−17 to −19 Nm at 0.8–1.1 s, where the fall is 20 Nm's),
    but a model of this kind failed release 7's test (above), **and with the clutch open
    this one is poor**: run at today's pace it has the engine 327 rpm up at 0.2 s and 262
    at 0.4, where the car shows 9 up and 53 down, and a flare of 344 rpm for 45 measured.
    **An estimate, to be measured on the car** — release 21, `plan.md`.

**In the hypotheses**: left out of the fit tables — a driving symptom
whose two candidates are named in it (the ECU's own table, by the car
against it since 24/12, and the driveline); no hypothesis of the idle predicts
it.

**Its links and its places in the rankings, as they stood in `open.md`:**

- S31 ↔ S30 — **one looseness** (24/12, *reasoned*); **they stay two symptoms** (*the owner*, 24/12/2026) — the kick at a release comes as the net torque goes through nought; a model with 27 to 36° of crank of play gives the wheels (S31)

### D29. S32 — a hesitation after an upshift with the pedal floored again, the lambda controller carried lean — closed 29/12/2026

**Closed at the owner's word, 29/12**: gone since release 16 (28/12 evening), whose
lambda controller is held at nought while the full-load flag stands; none of 41
reopenings in 3rd and up carried lean on its first evening, none of 13 on release 17's. **What would revive it**:
the hesitation felt again in 3rd to 5th in the dry, or a reopening LEAN by
`tipinscan.py`, which goes on being read on every captured drive. The same symptom for
its first cause, the load's cap: D20.

**What it was**: at 4th to 5th at full throttle, a second or so of hesitation, then the
pull as ever. The evidence as it stood in `evidence.md`:

**Closed 24/12 as the ECU's cap on the load** (`refuted.md` D20: release 10 raised the
cap, and no slow reopening in 3rd to 5th has come since). **Reopened 28/12 at the
owner's word, with this written beside it: it is not the load's cap now.** *The owner*,
release 15's first drive, about 02:00: shifting 4th to 5th at full throttle "that
hesitation again, for about a second, not as strong, then it went normally". `146`,
2,757.7 to 2,760 s (*measured*; `tipinscan.py`, the frames in a scratch script):

- **The cap is out of it**: 15,011 against a load word of 14,700 to 15,025 through the
  reopening, the ECU's torque (b7) back in 0.07 s, the spark as in every pull, no
  traction request. `tipinscan.py`'s rule of 18/12 calls it quick.
- **The load is the meter's own through it** (*measured*, 28/12, the same frames): 144.5
  for the meter's 147.6 in the first half second of the reopening and within 2 of it
  after, where the throttle model's load would stand at 130. The desk had shown the ECU
  putting the model's load in the meter's place for 2.3 s behind a lift, at one or two
  moments of a hundred, the original as often (the air mass meter's own diagnosis;
  `../../ecu/README.md`, *An upshift at every moment*): **the car has not done it** —
  none of 259 full-throttle runs of `92`–`146`, 81 of them behind a lift, and no row
  of whole-numbered loads, the model's mark, in 12.6 hours of the `-tel9` frames; and
  this very lift, its plate and air put on the desk's board at 23 moments of the
  diagnosis's period, is caught at none (`ecu/m59replay.py`; `../../ecu/README.md`,
  *The ECU at the desk driven by a recording*).
- **The desk shows the carry, and that it is a matter of the moment** (28/12, the same
  replay at forty moments of the ECU's slow loop, `m59replay.py --slow 40`;
  `../../ecu/README.md`, *The ECU at the desk driven by a recording*): on release 15
  the loop does not close in this lift at 29 of the forty, closes and does no harm at
  8, and **is carried into the pull at 3** — the controller at −10 % and under for
  0.3 s and more behind the plate, up to 0.53 s, to −25 %, the loop open up to 0.85 s
  behind it —; **the original at 6 of forty**, release 9 at 6. (Counted by the
  controller's own seconds and on the stretch's own clock since the audit's A027.5,
  28/12 evening; by a loop called closed 0.3 s with the controller that low at any
  moment of it, the count until then, release 15 has 4.) At part load on
  the loop, 18 s before, the desk's controller follows the car's to 1.4 %.
- **The controller carried into the pull.** In the lift from 5,700 rpm the lambda loop
  closed 0.67 s before the plate opened again, the front probe still rich at 0.86 V
  from the full-load enrichment, and the controller ran lean **from nought to −19.4 %
  by the reopening** (2,758.7 s) and **to its limit, −25.0 %, 0.3 s into the pull; the
  loop stayed closed for 1.12 s of the pull**, before the enrichment opened it and
  the controller stood at nought again. Meanwhile the fuel a revolution for the load
  stood **23 to 27 % under** the second after, **the rear probe fell from 0.78 to
  0.03 V** for 0.9 s, and **the road speed stood at 148.8 to 148.9 km/h for 1.6 s**
  (the first second −0.3 km/h for a pull's +1 to +2 in 5th).
- **How fast it runs there** (*measured*, the same frames; the maps read in the
  original, `../../ecu/README.md`, *The lambda controller*): **25.2 to 25.8 % a second
  through the whole lift**, the engine speed falling from 5,640 to 4,670 rpm with the
  load at 13 to 18 — the ramp's cell is looked up in the ECU's slow loop and stands
  through the lift at what the pull left in it, 84 to 90 counts an update (the desk;
  no state of the controller's own is in it, as was first read); **22.4 % a
  second in the pull** at 4,570 rpm — the ramp map's own cell there (72 counts, the
  last column, 22.0 %). The idle's ramp is 6 counts on this image, 1.8 % a second.
- **It is not release 15's**, nor new: the trim's target does not act off the idle, and
  the same carry is on `130` (1,137.9 s, 5th, the loop closed 0.68 s into the pull, to
  −23.1 %), `134` (858.4 s, 5th, 0.49 s, −25.0 %), `140` (2,061.4 s, 3rd, 1.02 s,
  −16.3 %) and once more on `146` (2,912.3 s, 4th, 0.30 s, −18.2 %). **Five of the 68
  reopenings in 3rd and up on the `-tel9` captures (`117`–`146`)**, the speed gaining
  as in any pull on the other four; the one felt is the longest and the only one at
  the limit for a whole second. The captures before 0x6B4 do not carry the loop's
  flag, so what share of the hesitations before release 10 was this and not the cap
  is *not known*.
- **Why it is seldom** (*read in the code and run at the desk*, 28/12;
  `../../ecu/README.md`, *Who closes the loop, and when*): **whether the loop is closed
  is decided in the ECU's slow loop, one turn of which takes 0.7 to 1.2 s at full
  throttle from 4,500 rpm**, and the 10 ms pass copies the last verdict. A released
  pedal bars the loop only once the load is under 22: a verdict that falls in the
  first tenths of a second of the lift, the manifold still emptying, or in the moment
  the pedal goes down again, closes it — and it stays closed until the first verdict
  behind the full-load flag, up to a whole turn into the pull. Any other moment leaves
  it open through the lift. So the same lift hesitates or not by where the slow loop
  stands as the pedal comes up: one in seven to ten at the desk, five of 68 on the
  car. A lift of several seconds ends in the overrun's cut, which resets the
  controller.
- **`tipinscan.py` reads it since 28/12**: each reopening's seconds with the loop
  closed into the pull and the controller's lowest value in them, **LEAN** at 0.3 s
  and more with −10 % or under; one in 3rd to 5th is told him with the drive.
- **What the ECU could do about it** is `plan.md`, *Release 16*, C71: variant B, the
  controller at nought in the pull, is in release 16 (*the owner*, 28/12). **At the
  desk, on this lift**: put to nought once as the full-load flag comes up it runs
  lean again at 3 of 7 moments; **held at nought while the flag stands, at none of
  16**. **Release 16 as built**: the lift at forty moments of
  the slow loop, carried into the pull at none (release 15: 3), the controller at
  −5 % and under behind the plate for 0.04 s at the most (release 15: up to 0.70 s).
  The four carries of 0.3 s and more on file were at 4,531, 4,854, 4,781 and
  5,380 rpm; the full-load flag itself rises at once at any engine speed from a
  hundred seconds behind the start on (30/12/2026: this said only from 4,200 rpm,
  which holds before that, `ecu/README.md`, *Who closes the loop, and when*).
- **On the car: none of 54** — 13 more on release 17, `156` and `157`, the controller at
  nought and none slow — **and before them none of 41** (`147` to `154`, 28/12 evening, release 16; `tipinscan.py`,
  *measured*): the reopenings in 3rd and up 7 / 7 / 7 / 3 / 1 / 5 / 6 / 5 a capture, 18 of
  them from 4,200 rpm, the loop called closed into the pull in four, **the controller at
  nought in each of those**, none slow in 3rd and up. By the five in 68 of before, three
  would have been expected.

### D30. S33 — the engine's work let go too abruptly at a release, the ECU's part of the jerk — closed 2/1/2027

**Closed by its own rule**: three paces driven on one evening, and *the owner* kept one, 1. Kept over CAN in release 21 since 1/1, 23:51, and release 22's own. The driveline's play,
the larger part of the jerk, stays closed as accepted (D28). **What would revive it**: the jerk grown, or the revs hanging in a change of gear; `tools/liftscan.py` goes on being read on every captured drive.

**What it was**: the whole car jerks as the pedal is let go, and before the clutch in a change of gear; far less so in a new Superb (*owner*, 1/1/2027). The engine falls 40 to 65 rpm under the gear's speed within 0.6 s and
swings back; it goes with the torque just behind nought, and that with how fast the idle positioner lets the air go.

**The three paces** (`169` at 0, `170` at 1, `171` at 2; 1/1/2027, 22:07–23:50, one road, rain, 3 °C; `liftscan.py` on the plan's releases — 3rd and 4th, 2,000–2,800 rpm, a light pedal, a second and a half; *measured*):

| pace | releases, 3rd / 4th | the kick, rpm, 3rd / 4th | against 0 | set right for the engine speed and the torque let go | the fuel's cut, median / latest | the engine over the new gear in a change up |
|---|---|---|---|---|---|---|
| 0, the factory's | 18 / 15 | 137 / 102 | — | — | 1.1 / 1.34 s | +88 rpm |
| **1, one and a half times as slow** | 12 / 10 | 111 / 72 | **× 0.79 ± 0.05** | × 0.85 ± 0.05 | 1.2 / 1.49 s | −13 |
| 2, twice | 15 / 10 | 109 / 87 | × 0.81 ± 0.04 | × 0.89 ± 0.06 | 1.2 / 1.61 s | −2 |

- **A tenth and more at 1, and nothing more at 2**: 0.86–0.89 and 0.79–0.83 were foretold. The play is crossed under less torque, and at 2 the clutch or the next thing is there first (*reasoned*).
- *The owner*: hardly a difference to be felt between the three; at 2 the revs hang a little in a change of gear, so 2 is out, and between 0 and 1 the bus was to decide. The bus shows no hang at any pace: the engine no higher over the new gear at the clutch's closing.
- **Into the clutch the play is met before it opens at every pace** (8 of 8, 6 of 6, 3 of 3): what was hoped of the changes of gear did not come.
- **One correction of the tool on the way**: `liftscan.py` left the hardest kicks out of "in gear", still ringing as it judged them (two on `169`). It now takes the mean over the judged stretch.

**The evidence as it stood in `evidence.md`:**

*Added 1/1/2027 at the owner's word*, out of S31: after a drive in a new Škoda Superb he
asked what the ECU could do about the jerk at a release and in a change of gear, and split
it in two — the driveline's play, accepted and closed (`refuted.md` D28), and the ECU's part,
open until it is put right.

- **What it rests on is D28's *Read again 1/1/2027*** (1,411 releases on `94`–`168`): the
  kick's size by gear, its law by the torque in the quarter second behind nought, the cut
  and its wait that have no part in it, where the clutch opens. Not repeated here; new
  readings go here. **`tools/liftscan.py` reads it from every drive**: on the 53 captures `116`–`168`
  the kick is 95 ± 4 / 91 ± 5 / 90 ± 2 rpm in 3rd / 4th / 5th at a light pedal and 1,800–3,200 rpm, the
  torque behind nought 8.7 / 9.3 / 9.0 Nm; into the clutch, open 0.55 s behind the pedal, the play is met
  before it in 130 of 141, 58 rpm at the median; the engine is 303 rpm down at 0.8 s, and 150 over
  the new gear as the clutch closes in an upshift (689; 351 on `166`).
- **The cause**: the idle positioner's dashpot, a share of what is left every 20 ms by a
  curve on the engine speed (`../../ecu/README.md`, *The dashpot*).
- **What was tried on it before**: release 7's spark, which did not soften it, and release
  9's later cut (D28). The dashpot's pace never was before release 21.
- **Release 21 has it as a cell of the tuning** (built and written 1/1/2027): 0 the factory's, 1 one and a half times as slow, 2 twice.
  On the whole ECU at the desk, a release from 2,500 rpm: of the positioner's way let go 0.8 s on 7, 17 and 25 % are left. **The fuel's cut
  counts from the load's fall to 22**, on 97 releases of `160`–`168` 0.42 / 0.45 / 0.39 s behind the pedal in 3rd / 4th / 5th, so a slower pace would put it off to some 2 s in 3rd;
  the image has the wait shorter for it, 0.8 s in every gear from 2nd, and the cut by 1.73 s at the latest at the desk (`../../ecu/README.md`, *The dashpot's pace over CAN*).

### D9. "A higher idle quiets the misfires" — measured, 12/10/2026
The specified idle raised from 780 to 830 rpm, the ECU's limit (VW's
procedure, login 01283): 014 kept counting and `IdleHealth` rose slightly with
engine speed. Put back the same day.
