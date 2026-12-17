# Mushroom Env Monitor — Failure Mode and Effects Analysis (FMEA)

- Version: v0.2a
- Last updated: 2026-12-12
- Related documents: `FRS.md` (requirement IDs referenced below), `CLAUDE.md`

This FMEA lists how each part of the system can fail, what the failure does to the mushrooms, and how the product responds. It covers v0.2a and the parts planned up to v0.4, because the worst effects appear only once the humidifier and fans are connected.

**All scores are initial estimates for the home PoC.** Re-evaluate them after the first cultivation cycle, using real failure logs.

---

## 1. Rating scales

**Severity (S)** — effect on the crop, rated for the system as it will be in v0.4 (with humidifier and fans)

| S | Meaning |
| --- | --- |
| 9–10 | Crop loss within hours (e.g. pins dry out, outputs stuck) |
| 7–8 | Quality loss or deformation over hours to days |
| 4–6 | Control continues, but the user loses visibility or control |
| 1–3 | Inconvenience only |

**Occurrence (O)** — how likely the failure is in a humid home chamber over one cultivation cycle

| O | Meaning |
| --- | --- |
| 8–10 | Expected to happen |
| 4–7 | Plausible |
| 1–3 | Unlikely |

**Detection (D)** — how hard it is for the system to notice the failure before it harms the crop (higher = harder)

| D | Meaning |
| --- | --- |
| 1–3 | Detected immediately by the firmware |
| 4–6 | Detected late or only indirectly |
| 7–10 | Not detected by the firmware |

**RPN** (Risk Priority Number) = S × O × D. Use it to rank what to fix first, not as an absolute measure.

---

## 2. Failure modes

| ID | Part | Failure mode | Possible causes | Effect on the crop | S | O | D | RPN | Detection | Current response (v0.2a) | Planned action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FM-01 | DHT22 | No response / read failure | Loose wire, power, dead sensor, condensation | No basis for control; humidity and ventilation run blind | 9 | 5 | 2 | 90 | 3 consecutive read failures | `FAILSAFE` immediately, `ERROR` red blink, mode change event (FR-MODE-03, FR-MODE-05) | v0.3 phone alert; v0.4 stage-specific `FAILSAFE` behavior |
| FM-02 | DHT22 | Value outside the sensor range | Sensor fault, electrical noise | Same as FM-01 | 9 | 3 | 3 | 81 | Range check (FR-DIAG-01) | `FAILSAFE` immediately | Same as FM-01 |
| FM-03 | DHT22 | **Stuck value** (same reading for a long time) | Condensation on the sensing element in high humidity | Control acts on a false "everything is fine" | 9 | 4 | 8 | **288** | Not detected in v0.2a | None | v0.4 stuck-value detection (no change for 30 min → `FAILSAFE`) |
| FM-04 | DHT22 | **Drift**: plausible but wrong values (e.g. reads 88 % when the real value is 72 %) | Ageing, contamination, high-humidity exposure | Chamber is kept at the wrong humidity for days; dry caps or bacterial spots | 8 | 4 | 9 | **288** | Not detectable with one sensor | None | Real hardware: SHT31 + DHT22 cross-check; periodic check against a reference hygrometer |
| FM-05 | DHT22 | Impossible rate of change (e.g. +20 %p in 2 s) | Electrical noise, intermittent contact | One wrong control decision per bad reading | 7 | 3 | 5 | 105 | Not detected in v0.2a | None | v0.4 rate-of-change check |
| FM-06 | DHT22 | First read fails at boot | Sensor still stabilizing after power-up | False `FAILSAFE` report at every boot | 2 | 8 | 1 | 16 | First read result | Retry first read (FR-DIAG-01); start in `FAILSAFE` anyway (FR-BOOT-02) | — |
| FM-07 | SSD1306 | No I2C answer / write error | Loose wire, dead module | User cannot see status; control unaffected | 4 | 3 | 2 | 24 | I2C scan, `show()` error (FR-DIAG-02) | `DEGRADED`, status still on serial JSON | v0.3 alert |
| FM-08 | SSD1306 | Burn-in | Same image shown for months | Display becomes hard to read | 2 | 5 | 10 | 100 | Not detectable by software | None | v0.2b+: dim or turn off the display after inactivity |
| FM-09 | Encoder | Disconnected or broken | Loose wire, worn switch | User cannot change the profile; control continues with the active profile | 3 | 3 | 9 | 81 | Not detectable (pull-ups read `1` like a resting knob) | No mode change (FR-DIAG-03); user notices when the knob does nothing | — |
| FM-10 | Encoder | Boot diagnostic fails while hardware is fine | Knob touched during boot | False alarm | 1 | 6 | 2 | 12 | Boot diagnostic | Warning only, no mode change (FR-DIAG-03) | — |
| FM-11 | Encoder | Missed or wrong-direction steps | Contact bounce; interrupts blocked during DHT22 reads | Wrong profile under the cursor | 2 | 5 | 6 | 60 | Not detected | Gray-code state machine ignores bounce and invalid jumps; 5 test scenarios | Optional: ESP32 PCNT hardware decoder (`machine.Encoder`) |
| FM-12 | Button | Held at boot, read as `SHORT` | User holding the knob | Boot screen skipped unintentionally | 2 | 3 | 3 | 18 | — | Held button ignored at boot (FR-BOOT-07) | v0.2b: used for factory reset |
| FM-13 | User | **Wrong profile selected** (e.g. `INCUBATION` left active during fruiting) | Human error | Chamber controlled to the wrong stage's targets; dry or deformed fruit bodies | 7 | 4 | 7 | **196** | Not detected | Active profile always shown on the dashboard (FR-UI-01) | Later: stage start date and expected duration; reminder when a stage runs too long |
| FM-14 | Firmware | **Hang** (infinite loop, unhandled exception) | Bug | In v0.4, outputs stay in their last state (e.g. humidifier stuck ON) | 10 | 3 | 7 | **210** | Not detected in v0.2a | Non-blocking loop design | v0.4 watchdog (`machine.WDT`); boot cause logged (FR-BOOT-03) |
| FM-15 | Firmware | Boot loop (repeated watchdog resets) | Bug hit at every boot | No control at all | 8 | 2 | 4 | 64 | Boot cause and count | Boot event (FR-BOOT-03); starts in `FAILSAFE` | v0.4: stay in `FAILSAFE` and alert after repeated watchdog resets |
| FM-16 | Power | Power outage / reboot | Grid outage, unplugged | No control during the outage; active profile reset to default after reboot | 6 | 5 | 3 | 90 | Boot cause (power-on) | Starts in `FAILSAFE`, boot event | v0.2b: active profile restored from `settings.json` |
| FM-17 | Storage | `settings.json` corrupted *(v0.2b)* | Power loss while writing | Wrong or default profile values | 5 | 2 | 3 | 30 | JSON parse and validation at boot | — | v0.2b: write to temp file then rename; fall back to defaults with a log |
| FM-18 | Output | **Output stuck ON at reset** *(v0.4)* | GPIO floats during boot; MOSFET gate without pull-down | Humidifier or fan runs uncontrolled | 9 | 3 | 6 | **162** | Not detected | — | Check the MOSFET module's gate pull-down with a multimeter; humidifier maximum on-time limit |
| FM-19 | Humidifier | **Water tank empty** *(v0.4)* | Not refilled | Humidity drops; pins dry out | 8 | 6 | 4 | **192** | Indirect: humidity keeps falling | — | Float switch (in the parts budget); alert when humidity does not rise while humidifying |
| FM-20 | Fan | Fan stalled *(v0.4)* | Worn bearing, moisture | CO₂ builds up; long stems, small caps | 7 | 3 | 8 | 168 | Not detected without a CO₂ sensor or fan tachometer | — | v0.5 CO₂ sensor; optional fan tachometer input |

---

## 3. Priorities

Ranked by RPN:

| Rank | ID | Failure mode | RPN | Next action |
| --- | --- | --- | --- | --- |
| 1 | FM-03 | DHT22 stuck value | 288 | v0.4 stuck-value detection |
| 1 | FM-04 | DHT22 drift | 288 | Sensor redundancy at the real-hardware stage |
| 3 | FM-14 | Firmware hang | 210 | v0.4 watchdog |
| 4 | FM-13 | Wrong profile selected | 196 | Stage duration tracking (later) |
| 5 | FM-19 | Water tank empty | 192 | Float switch in v0.4 |

What this shows:

- **The highest risks are failures the firmware cannot see.** A sensor that stops responding (FM-01) is handled well already. A sensor that keeps answering with wrong values (FM-03, FM-04) is the real blind spot, so sensor redundancy matters more than better init checks.
- **Human error is a real failure mode.** Leaving the wrong profile active (FM-13) is as risky as most hardware failures.
- **Several top risks appear only in v0.4.** The watchdog, output pull-downs and humidifier limits must be part of v0.4, not added after it.

## 4. Review

Re-score this FMEA:

- after the first cultivation cycle, with real failure logs
- when hardware changes (SHT31, CO₂ sensor, real MOSFET modules)
- when a new failure is observed that is not in this table
