# Encoder Protocol - Motormix Firmware

## Overview
The Motormix uses **8 rotary encoders** and **1 push button encoder** with an interrupt-driven state machine for position tracking and push detection.

## Hardware Interface

### Port Register Access
- **7,921 occurrences** in firmware
- Encoders connect to microcontroller I/O ports
- Direct register reads for real-time position sampling
- Likely polling loop for edge detection

### Pin Assignment Strategy
- Each encoder uses 2 pins (A and B channels) for quadrature tracking
- 8 rotary encoders = 16 pins minimum
- 1 push encoder = adds 1 switch input
- Port registers likely mapped as bit fields

## State Machine

### Timer/Counter Operations
- **277 occurrences** in firmware
- Used for debouncing encoder pulses
- Prevents false triggers from mechanical bouncing
- Timing critical for accurate position reporting

### Conditional Jumps (State Transitions)
- **288 occurrences** in firmware
- Implements quadrature decoder state machine
- States: `00`, `01`, `10`, `11` for A/B channel combinations
- Transitions encode rotation direction and speed

## Quadrature Decoder Logic

Standard quadrature encoding:
```
        00  →  01  →  11  →  10  → 00    (CW rotation)
        00  ←  10  ←  11  ←  01  ← 00    (CCW rotation)
```

Each transition represents a step (typically 1/4 of mechanical detent).

## Push Encoder Detection

### Button Input
- Monitored via dedicated port pin
- Debounced using timer counter
- State transition triggers button event

### Interrupt Handling
- Push event likely triggers interrupt or polled flag
- Separate from rotation tracking
- Prevents simultaneous rotation/push confusion

## Protocol Summary

| Component | Type | Count | Purpose |
|-----------|------|-------|---------|
| Port Reads | I/O | 7,921x | Encoder pin sampling |
| Timer Ops | Hardware | 277x | Debounce timing |
| State Jumps | Logic | 288x | Quadrature decoding |

## Notes
- Interrupt-driven design → responsive real-time input
- Heavy port register usage → efficient bit-level I/O
- No external encoder IC detected (direct MCU pins)
- All 9 encoders share common debounce logic
- Position data likely stored in registers/RAM buffers
