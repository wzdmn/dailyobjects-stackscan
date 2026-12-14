# StackScan — a snap-on scanner for the DailyObjects Stack case

**Competition:** DailyObjects Reimagine (Design Burger)
**Connection:** Four-dot Stack snap-and-lock
**Images:** `images/01-hero-three-views.png` · `02-exploded-connection.png` ·
`03-in-use-storyboard.png` · `04-cmf-dimensions-specs.png`

> Note for submission: the DailyObjects logo position is marked with a text
> placeholder on boards 01, 02 and 04. Replace it with the official logo file
> (free download with a Design Burger account) before submitting, and verify
> the four-dot positions against the official CAD file.

---

## Entry description (paste into the entry form)

**StackScan — Scan. Tap. Deliver.**

Every parcel that moves through the world is scanned, tapped and signed for —
usually on a bulky shared PDA, or by aiming a phone camera at a crumpled label
with gloves on. StackScan turns the DailyObjects Stack case into the tool
itself: a slim scanning module that snaps onto the four-dot Stack connection
along the base of the case and rides on the back of the iPhone all shift long.

**What it does.** A flip-up scan window houses a 2D imager that reads 1D
barcodes and QR codes at arm's length — point, beep, green LED, done. Below it,
an NFC tap zone reads staff cards, smart locks and NFC parcel tags to confirm
pickup and proof of delivery in one tap. Three LEDs double as a fill light and
torch for dark cages, night routes and label photos. A fold-out slot keeps the
waybill, ID card or return slip flat and visible, and the same flap folds out
as a kickstand at the packing bench. The module talks to the iPhone over
Bluetooth LE, so scans land straight in courier, warehouse or seller software.

**Who it's for.** Couriers who scan hundreds of parcels a day and sign for them
at the doorstep; warehouse pickers who queue for shared PDAs at shift change;
and cross-border online sellers who print labels, process returns and count
stock from a phone. For all three, the phone is already in their hand — the
scanner should be on it, not in a holster, a drawer or someone else's pocket.

**How it attaches.** StackScan uses the four-dot snap-and-lock interface.
Align the module with the base of the case, press until each dot clicks into
its socket, and a green LED confirms power and pairing. A thumb-press on the
side tab releases it in two seconds, and the case is a case again. Four dots
were chosen over MagSafe deliberately: a scanner takes knocks, torque and
one-handed pulls, and a mechanical lock holds where magnets slide — while
leaving MagSafe free for charging.

The module is 68 × 80 × 11 mm and about 68 g, in matte soft-touch PC with TPU
bumper edges, colour-matched to the Stack range (Charcoal, Coral, Forest,
Cobalt, Stone). A 1,200 mAh battery charges over USB-C and is sized for roughly
two shifts per charge. Because compact 2D scan engines and NFC reader chips
are catalogue parts, StackScan is designed to be made, not just imagined.

---

## Design rationale (supporting notes)

### The moment
Logistics runs on three gestures repeated thousands of times a day: **scan**
the label, **tap** to confirm, **show** the paperwork. Each gesture currently
needs a different object — a PDA, a card reader, a pocketful of waybills.
StackScan collapses all three onto the back of the phone the worker already
carries, using the one interface DailyObjects already put there.

### Why the four-dot connection is the hero
- **Mechanical, not magnetic.** Scanning is a physical job: modules get
  knocked against cages, pulled one-handed, twisted in pockets. Snap-and-lock
  resists shear and peel in a way a magnetic ring cannot.
- **Position.** The dots sit along the base of the case, so the module anchors
  low and lies flat against the lower back of the phone — clear of the camera,
  balanced in the hand, and leaving the upper back free.
- **Release ritual.** Snap on at shift start, thumb-press off at shift end.
  The connection becomes the on/off switch for "work mode" — a small,
  satisfying ritual the Stack system is built for.
- **MagSafe stays free** for charging stands and car mounts between routes.

### Form and CMF
- 68 × 80 × 11 mm module; adds ~11 mm over the case back (~21 mm total),
  target weight ~68 g — pocketable, far lighter than a PDA (~250–400 g).
- Matte soft-touch PC shell, TPU overmoulded bumper edges for drop
  protection, tempered scan window.
- Five colours matched to the Stack case range: Charcoal, Coral, Forest,
  Cobalt, Stone. Module and case read as one product family.
- DailyObjects logo centred on the lower shell (placeholder in renders —
  replace with the official file before submission).

### Specification (target)
| Item | Target |
|---|---|
| Scan engine | 2D CMOS imager module (1D + QR), white LED aimer |
| NFC | 13.56 MHz reader, ISO 14443 A/B (cards & tags) |
| Light | 3 × LED fill / torch, two brightness steps |
| Battery | 1,200 mAh Li-Po, USB-C charging, ~2 shifts per charge* |
| Link | Bluetooth LE to iPhone app / courier software |
| Materials | PC + TPU overmould, tempered scan window |
| Size / weight | 68 × 80 × 11 mm, ~68 g |
| Connection | Four-dot Stack snap-and-lock, side-tab release |

### Feasibility (estimates, not quotations)
- **Off-the-shelf core.** Compact 2D scan engines (the class used in ring
  scanners and payment terminals) and NFC reader ICs are catalogue parts with
  reference designs; no custom optics or silicon.
- **Simple mechanics.** One moulded shell, one anchor plate, one hinge flap.
  The only precision feature is the four-dot interface, which already exists
  on the case; final socket geometry must be taken from the official CAD.
- **Cost at volume.*** Estimated BOM ~US$14–20 at 10k units, with the scan
  engine as the main cost driver. Plausible retail US$49–69 — less than a
  month of PDA rental for a small fleet, and an easy add-on sale with a case.
- **Power.*** A 1,200 mAh cell is sized for intermittent scan/tap duty
  (hundreds of scans per shift), not continuous illumination; the torch is a
  short-burst feature. USB-C charging matches the iPhone cable already in
  the van or on the bench.

\* Battery-life and cost figures are engineering estimates for concept
evaluation.

### Originality
StackScan is an original concept created for this competition. It does not
copy any existing product; generic component classes (scan engine, NFC reader)
are referenced only to show feasibility. The DailyObjects and Design Burger
names/logos are used solely for this entry, per the competition terms.
