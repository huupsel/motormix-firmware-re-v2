# Motormix LED Feedback Complete Map

**Firmware Location:** `firmware/original/motormix_v2.02.bin`  
**Button Handler:** Address 0x1426 (BUTTON_HANDLER_1)  
**LED Feedback Channel:** CC 0x0C

---

## Channel Strip LEDs (Channels 1-8)

Each channel has 5 LEDs. Format: `B0-0C-(channel)-2C-(value)`

### SELECT LED (Channel 1-8)
- ON/BLINK: `B0-0C-(00thru07)-2C-(41/51)`
- OFF: `B0-0C-(00thru07)-2C-01`

### MULTI LED (Channel 1-8)
- ON/BLINK: `B0-0C-(00thru07)-2C-(44/54)`
- OFF: `B0-0C-(00thru07)-2C-04`

### REC LED (Channel 1-8)
- ON/BLINK: `B0-0C-(00thru07)-2C-(45/55)`
- OFF: `B0-0C-(00thru07)-2C-05`

### SOLO LED (Channel 1-8)
- ON/BLINK: `B0-0C-(00thru07)-2C-(43/53)`
- OFF: `B0-0C-(00thru07)-2C-03`

### MUTE LED (Channel 1-8)
- ON/BLINK: `B0-0C-(00thru07)-2C-(42/52)`
- OFF: `B0-0C-(00thru07)-2C-02`

---

## Left-Side LEDs

### SHIFT LED
- ON/BLINK: `B0-0C-08-2C-(40/50)`
- OFF: `B0-0C-08-2C-00`

### UNDO LED
- ON/BLINK: `B0-0C-08-2C-(41/51)`
- OFF: `B0-0C-08-2C-01`

### DEFAULT LED
- ON/BLINK: `B0-0C-08-2C-(42/52)`
- OFF: `B0-0C-08-2C-02`

### ALL LED
- ON/BLINK: `B0-0C-08-2C-(43/53)`
- OFF: `B0-0C-08-2C-03`

### WINDOW LED
- ON/BLINK: `B0-0C-08-2C-(44/54)`
- OFF: `B0-0C-08-2C-04`

### PLUG IN LED
- ON/BLINK: `B0-0C-08-2C-(45/55)`
- OFF: `B0-0C-08-2C-05`

### SUSPEND LED
- ON/BLINK: `B0-0C-08-2C-(46/56)`
- OFF: `B0-0C-08-2C-06`

### AUTO LED
- ON/BLINK: `B0-0C-08-2C-(47/57)`
- OFF: `B0-0C-08-2C-07`

---

## Right-Side LEDs

### ESCAPE LED
- ON/BLINK: `B0-0C-09-2C-(40/50)`
- OFF: `B0-0C-09-2C-00`

### ENTER LED
- ON/BLINK: `B0-0C-09-2C-(41/51)`
- OFF: `B0-0C-09-2C-01`

### LAST LED
- ON/BLINK: `B0-0C-09-2C-(42/52)`
- OFF: `B0-0C-09-2C-02`

### NEXT LED
- ON/BLINK: `B0-0C-09-2C-(43/53)`
- OFF: `B0-0C-09-2C-03`

### REWIND LED
- ON/BLINK: `B0-0C-09-2C-(44/54)`
- OFF: `B0-0C-09-2C-04`

### F-FWD LED
- ON/BLINK: `B0-0C-09-2C-(45/55)`
- OFF: `B0-0C-09-2C-05`

### STOP LED
- ON/BLINK: `B0-0C-09-2C-(46/56)`
- OFF: `B0-0C-09-2C-06`

### PLAY LED
- ON/BLINK: `B0-0C-09-2C-(47/57)`
- OFF: `B0-0C-09-2C-07`

---

## Global-Left LEDs

### BANK LED
- ON/BLINK: `B0-0C-0A-2C-(40/50)`
- OFF: `B0-0C-0A-2C-00`

### GROUP LED
- ON/BLINK: `B0-0C-0A-2C-(41/51)`
- OFF: `B0-0C-0A-2C-01`

### REC/RDY LED
- ON/BLINK: `B0-0C-0A-2C-(42/52)`
- OFF: `B0-0C-0A-2C-02`

### FUNCTA LED
- ON/BLINK: `B0-0C-0A-2C-(43/53)`
- OFF: `B0-0C-0A-2C-03`

### WRITE LED
- ON/BLINK: `B0-0C-0A-2C-(44/54)`
- OFF: `B0-0C-0A-2C-04`

### FUNCTB LED
- ON/BLINK: `B0-0C-0A-2C-(45/55)`
- OFF: `B0-0C-0A-2C-05`

### OTHER LED
- ON/BLINK: `B0-0C-0A-2C-(46/56)`
- OFF: `B0-0C-0A-2C-06`

### FUNCTC LED
- ON/BLINK: `B0-0C-0A-2C-(47/57)`
- OFF: `B0-0C-0A-2C-07`

---

## Global-Right LEDs

### FX-BYPASS LED
- ON/BLINK: `B0-0C-0B-2C-(40/50)`
- OFF: `B0-0C-0B-2C-00`

### EFF1 LED
- ON/BLINK: `B0-0C-0B-2C-(41/51)`
- OFF: `B0-0C-0B-2C-01`

### SEND MUTE LED
- ON/BLINK: `B0-0C-0B-2C-(42/52)`
- OFF: `B0-0C-0B-2C-02`

### EFF2 LED
- ON/BLINK: `B0-0C-0B-2C-(43/53)`
- OFF: `B0-0C-0B-2C-03`

### PRE/POST LED
- ON/BLINK: `B0-0C-0B-2C-(44/54)`
- OFF: `B0-0C-0B-2C-04`

### EFF3 LED
- ON/BLINK: `B0-0C-0B-2C-(45/55)`
- OFF: `B0-0C-0B-2C-05`

### SELECT LED
- ON/BLINK: `B0-0C-0B-2C-(46/56)`
- OFF: `B0-0C-0B-2C-06`

### EFF4 LED
- ON/BLINK: `B0-0C-0B-2C-(47/57)`
- OFF: `B0-0C-0B-2C-07`

---

## LED Value Meanings

- `0x40` - ON (steady)
- `0x50` - BLINK
- `0x00`, `0x01`, `0x02`, etc. - OFF (varies by LED position in group)

**Note:** OFF values follow the LED index within its group (bit-based addressing)
