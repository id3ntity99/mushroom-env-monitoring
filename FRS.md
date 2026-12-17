# Mushroom Env Monitor — Functional Requirements Specification (FRS)

- Version: v0.2a
- Last updated: 2026-12-12
- Scope: what the product must do and why. *How* it is done (class design) is in the class spec.
- Related documents: `FMEA.md` (failure modes and responses), `CLAUDE.md` (project context and checklists)

Requirements use "shall". Each requirement has an ID so that the FMEA, checklists and code reviews can refer to it. Items marked *(later)* are planned and not part of v0.2a.

---

## 1. Purpose

The Mushroom Env Monitor measures the environment of a home mushroom growth chamber, evaluates it against the active growth-stage profile, and (from v0.4) controls the humidifier and fans. It is the first step of a DIY smart farm for oyster mushrooms.

v0.2a adds a rotary encoder to select a growth-stage profile, and a control mode that keeps the system safe when hardware fails.

## 2. Definitions

| Term | Meaning |
| --- | --- |
| Evaluation (`state`) | Whether the current environment is within the active profile: `OK`, `WARN`, `ERROR` |
| Control mode (`mode`) | Whether the system has a sound basis for control: `NORMAL`, `DEGRADED`, `FAILSAFE` |
| Profile | Target temperature and humidity ranges for one growth stage: `INCUBATION`, `PINNING`, `FRUITING` |
| UI state | What the display shows and how input is interpreted: `BootUpDisplayState`, `DashboardDisplayState`, `ProfileSelectionDisplayState` |
| `SHORT` / `LONG` | Encoder button press released before 1 s / held for 1 s (fires at 1 s, no `SHORT` on release) |
| `ROTATE(n)` | n detents of encoder rotation; positive = clockwise |

## 3. Hardware

| Part | Pin | Role |
| --- | --- | --- |
| DHT22 | GPIO 4 | Temperature and humidity sensor |
| SSD1306 OLED 128×64 | SDA 21 / SCL 22, I2C `0x3C` | Display |
| Green LED | GPIO 26 | Evaluation `OK` (humidifier output from v0.4) |
| Red LED | GPIO 27 | Evaluation `WARN` / `ERROR` (fan output from v0.4) |
| KY-040 encoder | CLK 32 / DT 33 / SW 13 | User input |

---

## 4. Functional requirements

### 4.1 Boot

| ID | Requirement |
| --- | --- |
| FR-BOOT-01 | The system shall initialize all hardware and check whether each initialization succeeded. |
| FR-BOOT-02 | The system shall start in control mode `FAILSAFE` on every boot, whatever the boot cause. |
| FR-BOOT-03 | The system shall read `machine.reset_cause()` and print a boot event JSON (see 5). |
| FR-BOOT-04 | The system shall run boot diagnostics on all hardware (see 4.3) and continue booting even if a diagnostic fails. |
| FR-BOOT-05 | The display shall show the logo when the display initializes and passes its diagnostic. If the display fails, boot shall continue without it. |
| FR-BOOT-06 | The boot screen shall move to the dashboard after 10 s or on `SHORT`, independent of the control mode. |
| FR-BOOT-07 | A button already held when boot starts shall not count as `SHORT` (reserved for factory reset in v0.2b). |

### 4.2 Measurement and evaluation

| ID | Requirement |
| --- | --- |
| FR-MEAS-01 | The system shall measure temperature and humidity every 2 s. |
| FR-MEAS-02 | The system shall calculate the dew point (Magnus formula) from each valid measurement. |
| FR-MEAS-03 | The system shall evaluate each valid measurement against the active profile: `OK` if both values are in range, otherwise `WARN`. |
| FR-MEAS-04 | The evaluation shall be `ERROR` after 3 consecutive read failures. |
| FR-MEAS-05 | The system shall print each measurement as one line of JSON, including the control mode (see 5). |
| FR-MEAS-06 | Measurement, evaluation, LED update and JSON output shall keep running in every UI state and every control mode. The main loop shall be non-blocking. |

### 4.3 Diagnostics

| ID | Requirement |
| --- | --- |
| FR-DIAG-01 | DHT22: a measurement passes if `-40 <= temp <= 80` °C and `0 <= humid <= 100` %. A failed first measurement at boot shall be retried (the sensor needs 1–2 s to stabilize). |
| FR-DIAG-02 | SSD1306: the display passes if it answers at `0x3C` on the I2C bus and `show()` completes without a communication error. |
| FR-DIAG-03 | Encoder: at boot only, CLK, DT and SW shall read `1` at rest. A failure shall print a warning and shall not change the control mode. |
| FR-DIAG-04 | LEDs: at boot only, both LEDs shall blink once (lamp test, visual check). |
| FR-DIAG-05 | In operation, the DHT22 and the display shall be checked continuously. The encoder cannot be checked in operation (pull-up resistors hide a disconnection). |

### 4.4 Control mode

| ID | Requirement |
| --- | --- |
| FR-MODE-01 | The control mode shall be derived from current hardware health using this table, not promoted step by step: |

| Failed hardware | Control mode |
| --- | --- |
| None | `NORMAL` |
| SSD1306 | `DEGRADED` |
| DHT22 (with or without others) | `FAILSAFE` |
| Encoder only | no change (warning only) |

| ID | Requirement |
| --- | --- |
| FR-MODE-02 | If more than one part fails, the most severe mode shall apply (`FAILSAFE` > `DEGRADED` > `NORMAL`). |
| FR-MODE-03 | The system shall enter `FAILSAFE` immediately when the DHT22 fails: 3 consecutive read failures, or a value outside the range in FR-DIAG-01. |
| FR-MODE-04 | The system shall leave `FAILSAFE` only after the DHT22 passes its diagnostic and produces 3 consecutive valid measurements (about 6 s). The same rule applies at boot and when the sensor recovers in operation. |
| FR-MODE-05 | The system shall print a mode change event JSON every time the control mode changes (see 5). |
| FR-MODE-06 | The control mode shall be shown in the measurement JSON and on the dashboard. A dedicated mode LED is *(later, v0.4)*. |
| FR-MODE-07 | A control mode change shall never force a UI state change, and the UI flow shall never wait for a control mode change. |

### 4.5 LEDs

| ID | Requirement |
| --- | --- |
| FR-LED-01 | Green on = evaluation `OK`. Red on = `WARN`. Red blinking = `ERROR`. (Unchanged from v0.1.) |

### 4.6 User interface

| ID | Requirement |
| --- | --- |
| FR-UI-01 | The dashboard shall show the active profile, evaluation, temperature, humidity, dew point, target ranges and the control mode. It shall redraw when a new measurement arrives. |
| FR-UI-02 | On the dashboard, `LONG` shall open the profile selection screen. `ROTATE` and `SHORT` shall be ignored. |
| FR-UI-03 | The profile selection screen shall list the profiles, with a cursor (`>`) and a mark (`*`) on the active profile. On entry the cursor shall be on the active profile. |
| FR-UI-04 | `ROTATE(n)` shall move the cursor n steps, wrapping from end to start. One detent shall move exactly one step, at any rotation speed. |
| FR-UI-05 | `SHORT` shall confirm the profile under the cursor and return to the dashboard (see 4.7). |
| FR-UI-06 | `LONG` on the profile selection screen shall be ignored *(reserved for field editing in v0.2b)*. |
| FR-UI-07 | 30 s after the last input, the profile selection screen shall return to the dashboard without changing the profile or printing an event. |
| FR-UI-08 | Clockwise rotation shall move the cursor down the list, counter-clockwise up (direction verified on Wokwi: CLK falls first on clockwise; to be re-measured on the real module). |

### 4.7 Profile management

| ID | Requirement |
| --- | --- |
| FR-PROF-01 | The default profiles shall be defined in one place in the code. |

| Profile | Stage | Temperature (°C) | Humidity (%RH) |
| --- | --- | --- | --- |
| `INCUBATION` | Spawn run | 20–25 | 60–75 |
| `PINNING` | Primordia formation | 12–18 | 90–95 |
| `FRUITING` | Fruiting and harvest | 15–22 | 85–95 |

| ID | Requirement |
| --- | --- |
| FR-PROF-02 | When the user confirms a different profile, the system shall change the active profile and immediately re-evaluate the last measurement, without waiting for the next one. If the evaluation is `ERROR`, it shall stay `ERROR`. |
| FR-PROF-03 | After a profile change, the LEDs and display shall update and a profile change event JSON shall be printed (see 5). |
| FR-PROF-04 | Confirming the profile that is already active shall change nothing and print no event. |

---

## 5. Output formats

Each line on the serial console is one JSON object. Field names are shared with the v0.3 MQTT payloads and InfluxDB fields, so they shall not be renamed casually.

| Output | Example |
| --- | --- |
| Measurement | `{"t":19.0,"rh":88.0,"dp":16.9,"profile":"FRUITING","state":"OK","mode":"NORMAL","uptime":42}` |
| Boot event | `{"event":"boot","cause":"PWRON"}` |
| Mode change event | `{"event":"mode_change","from":"FAILSAFE","to":"NORMAL","reason":"sensor_recovered"}` |
| Profile change event | `{"event":"profile_change","profile":"PINNING"}` |

## 6. Acceptance criteria (v0.2a)

| # | Criterion | Requirements |
| --- | --- | --- |
| 1 | One detent moves the cursor exactly one step, also when rotated fast | FR-UI-04 |
| 2 | Rotation direction matches cursor direction | FR-UI-08 |
| 3 | `SHORT` and `LONG` are clearly distinguished; `LONG` produces no `SHORT` | Definitions |
| 4 | At 19 °C / 88 %, `FRUITING` is `OK` and `PINNING` / `INCUBATION` are `WARN`, immediately on confirmation | FR-PROF-02 |
| 5 | Measurement, JSON output and `ERROR` blinking keep running on every screen | FR-MEAS-06 |
| 6 | 30 s without input returns to the dashboard without a profile change | FR-UI-07 |
| 7 | While the sensor is in `ERROR`, a profile change keeps `ERROR` | FR-PROF-02 |
| 8 | The five encoder decoding scenarios in `CLAUDE.md` pass | FR-UI-04 |
| 9 | Right after boot the mode is `FAILSAFE`; it becomes `NORMAL` after the diagnostics and 3 valid measurements | FR-BOOT-02, FR-MODE-04 |
| 10 | Disconnecting the DHT22 enters `FAILSAFE`; reconnecting returns to `NORMAL` only after 3 valid measurements | FR-MODE-03, FR-MODE-04 |
| 11 | The profile selection screen works while the mode is `FAILSAFE` | FR-MODE-07 |
| 12 | Every boot prints a boot event | FR-BOOT-03 |

## 7. Out of scope for v0.2a

- v0.2b: editing profile values, validation, saving to `settings.json`, factory reset, display burn-in prevention
- v0.3: Wi-Fi, MQTT publishing, phone alerts on mode change
- v0.4: humidifier and fan control with hysteresis, stage-specific `FAILSAFE` behavior, watchdog, humidifier maximum on-time, stuck-value and rate-of-change detection, mode LED
- v0.5: CO₂ sensor and interlocks
- Real hardware: SHT31 + DHT22 redundancy
