# Motormix MIDI Button Map & LED Feedback

**All buttons:** CC 0x0F with different Button IDs

## Channel Buttons (Button IDs 0x00-0x07, 8 channels × 5 types = 40 buttons)

### MUTE (Channel 1-8)
- **Button ID:** 0x00
- **Pressed:** `B0 0F 00 2F 42` → LED feedback: `?`
- **Released:** `B0 0F 00 2F 02` → LED feedback: `?`

### SOLO (Channel 1-8)
- **Button ID:** 0x01
- **Pressed:** `B0 0F 01 2F 42` → LED feedback: `?`
- **Released:** `B0 0F 01 2F 02` → LED feedback: `?`

### REC (Channel 1-8)
- **Button ID:** 0x02
- **Pressed:** `B0 0F 02 2F 42` → LED feedback: `?`
- **Released:** `B0 0F 02 2F 02` → LED feedback: `?`

### SEL (Channel 1-8)
- **Button ID:** 0x03
- **Pressed:** `B0 0F 03 2F 42` → LED feedback: `?`
- **Released:** `B0 0F 03 2F 02` → LED feedback: `?`

### PAN (Channel 1-8)
- **Button ID:** 0x04
- **Pressed:** `B0 0F 04 2F 42` → LED feedback: `?`
- **Released:** `B0 0F 04 2F 02` → LED feedback: `?`

---

## Left-Side Buttons (Button ID 0x08, 8 buttons)

- **SHIFT** → `B0 0F 08 2F 40` / `B0 0F 08 2F 00` → LED: `?`
- **UNDO** → `B0 0F 08 2F 41` / `B0 0F 08 2F 01` → LED: `?`
- **DEFAULT** → `B0 0F 08 2F 42` / `B0 0F 08 2F 02` → LED: `?`
- **ALL** → `B0 0F 08 2F 43` / `B0 0F 08 2F 03` → LED: `?`
- **WINDOW** → `B0 0F 08 2F 44` / `B0 0F 08 2F 04` → LED: `?`
- **PLUG IN** → `B0 0F 08 2F 45` / `B0 0F 08 2F 05` → LED: `?`
- **SUSPEND** → `B0 0F 08 2F 46` / `B0 0F 08 2F 06` → LED: `?`
- **AUTO** → `B0 0F 08 2F 47` / `B0 0F 08 2F 07` → LED: `?`

---

## Right-Side Buttons (Button ID 0x09, 8 buttons)

- **ESCAPE** → `B0 0F 09 2F 40` / `B0 0F 09 2F 00` → LED: `?`
- **ENTER** → `B0 0F 09 2F 41` / `B0 0F 09 2F 01` → LED: `?`
- **LAST** → `B0 0F 09 2F 42` / `B0 0F 09 2F 02` → LED: `?`
- **NEXT** → `B0 0F 09 2F 43` / `B0 0F 09 2F 03` → LED: `?`
- **REWIND** → `B0 0F 09 2F 44` / `B0 0F 09 2F 04` → LED: `?`
- **F-FWD** → `B0 0F 09 2F 45` / `B0 0F 09 2F 05` → LED: `?`
- **STOP** → `B0 0F 09 2F 46` / `B0 0F 09 2F 06` → LED: `?`
- **PLAY** → `B0 0F 09 2F 47` / `B0 0F 09 2F 07` → LED: `?`

---

## Global-Left Buttons (Button ID 0x0A, 7 buttons - UNIQUE!)

- **LEFT ARROW** → `B0 0F 0A 2F 40` / `B0 0F 0A 2F 00` → LED: `?`
- **RIGHT ARROW** → `B0 0F 0A 2F 41` / `B0 0F 0A 2F 01` → LED: `?`
- **BANK** → `B0 0F 0A 2F 42` / `B0 0F 0A 2F 02` → LED: `?`
- **GROUP** → `B0 0F 0A 2F 43` / `B0 0F 0A 2F 03` → LED: `?`
- **REC/RDY** → `B0 0F 0A 2F 44` / `B0 0F 0A 2F 04` → LED: `?`
- **WRITE** → `B0 0F 0A 2F 45` / `B0 0F 0A 2F 05` → LED: `?`
- **OTHER** → `B0 0F 0A 2F 46` / `B0 0F 0A 2F 06` → LED: `?`

---

## Global-Right Buttons (Button ID 0x0B, 4 buttons - UNIQUE!)

- **FX-BYPASS** → `B0 0F 0B 2F 40` / `B0 0F 0B 2F 00` → LED: `?`
- **SEND MUTE** → `B0 0F 0B 2F 41` / `B0 0F 0B 2F 01` → LED: `?`
- **PRE/POST** → `B0 0F 0B 2F 42` / `B0 0F 0B 2F 02` → LED: `?`
- **SELECT** → `B0 0F 0B 2F 43` / `B0 0F 0B 2F 03` → LED: `?`

---

## LED Feedback Patterns

**Firmware Locations:**
- **0x7626** - LED/Button control routine
- **0xbadc** - All LEDs ON (button lighting)
- **0x3bb6** - LED sequence/rainbow pattern
- **0xb7c9** - LED/Button shutdown

**TO BE DETERMINED:** Welke CC/Button ID/Values voor LED aan/uit?

Mogelijke patronen:
- Dezelfde CC 0x0F met andere data values?
- Andere CC channel?
- Andere SysEx commands?

---

## Button Input Handlers

**Firmware Locations:**
- **0x04CF** - External interrupt handler (button detection)
- **0x055D** - Button combo validation function
- **0x877C** - CC dispatcher (sends button CC messages via UART)

