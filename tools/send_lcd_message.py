#!/usr/bin/env python3
"""
Motor Mix LCD Display Control via MIDI SysEx

Send custom text to Motor Mix 40×2 LCD display using SysEx protocol.
Works with any MIDI output port (USB MIDI, serial MIDI, etc.)

Usage:
    python send_lcd_message.py --port "Motor Mix" --text "Hello World" --address 0
    python send_lcd_message.py --port "Motor Mix" --top "Bass1" --bottom "Snare"
"""

import sys
import argparse
import struct
from pathlib import Path

try:
    import mido
except ImportError:
    print("Error: mido library not installed")
    print("Install with: pip install python-rtmidi mido")
    sys.exit(1)


class MotorMixLCD:
    """Motor Mix LCD Controller via MIDI SysEx"""
    
    # Motor Mix SysEx header
    HEADER = bytes([0xF0, 0x00, 0x01, 0x0F, 0x00, 0x11, 0x00])
    LCD_TEXT_COMMAND = 0x10
    SysEx_END = 0xF7
    
    # Display dimensions
    DISPLAY_WIDTH = 40
    DISPLAY_HEIGHT = 2
    TOTAL_CHARS = 80  # 40×2
    
    # Address mapping
    TOP_ROW_START = 0x00
    BOTTOM_ROW_START = 0x28
    TOP_ROW_END = 0x27
    BOTTOM_ROW_END = 0x4F
    
    # Strip positions (5 chars per strip × 8 strips)
    STRIP_WIDTH = 5
    STRIPS = 8
    
    def __init__(self, port_name=None):
        """Initialize MIDI connection"""
        self.port_name = port_name
        self.output = None
        
        if port_name:
            self.connect(port_name)
    
    def list_ports(self):
        """List available MIDI output ports"""
        print("Available MIDI output ports:")
        for i, port in enumerate(mido.get_output_names()):
            print(f"  {i}: {port}")
        return mido.get_output_names()
    
    def connect(self, port_name):
        """Connect to MIDI output port"""
        try:
            self.output = mido.open_output(port_name)
            print(f"✓ Connected to: {port_name}")
            return True
        except Exception as e:
            print(f"✗ Error connecting to {port_name}: {e}")
            # List available ports
            self.list_ports()
            return False
    
    def disconnect(self):
        """Disconnect from MIDI port"""
        if self.output:
            self.output.close()
            self.output = None
    
    def _build_sysex_message(self, address, text):
        """Build Motor Mix LCD SysEx message"""
        if not 0 <= address <= 0x4F:
            raise ValueError(f"Address must be 0-79 (0x00-0x4F), got {address}")
        
        if len(text) > (self.TOTAL_CHARS - address):
            raise ValueError(f"Text too long for address {address}")
        
        # Build message: HEADER + 10 + ADDRESS + ASCII bytes + END
        message = bytearray(self.HEADER)
        message.append(self.LCD_TEXT_COMMAND)
        message.append(address)
        
        # Convert text to ASCII bytes
        for char in text:
            message.append(ord(char))
        
        message.append(self.SysEx_END)
        
        return bytes(message)
    
    def send_text(self, text, address=0):
        """Send text to LCD at specific address"""
        if not self.output:
            print("Error: Not connected to MIDI device")
            return False
        
        try:
            message = self._build_sysex_message(address, text)
            self.output.send(mido.Message('sysex', data=message))
            print(f"✓ Sent {len(text)} chars to address 0x{address:02X}")
            return True
        except Exception as e:
            print(f"✗ Error sending message: {e}")
            return False
    
    def send_top_row(self, text):
        """Send text to top row (addresses 0x00-0x27)"""
        return self.send_text(text, self.TOP_ROW_START)
    
    def send_bottom_row(self, text):
        """Send text to bottom row (addresses 0x28-0x4F)"""
        return self.send_text(text, self.BOTTOM_ROW_START)
    
    def send_strip(self, strip_num, text, row='top'):
        """Send text to specific strip (1-8)"""
        if not 1 <= strip_num <= self.STRIPS:
            raise ValueError(f"Strip must be 1-{self.STRIPS}")
        
        # Pad text to exactly 5 characters
        text = text[:self.STRIP_WIDTH]
        text = text.ljust(self.STRIP_WIDTH)
        
        if row == 'top':
            address = self.TOP_ROW_START + (strip_num - 1) * self.STRIP_WIDTH
        elif row == 'bottom':
            address = self.BOTTOM_ROW_START + (strip_num - 1) * self.STRIP_WIDTH
        else:
            raise ValueError("row must be 'top' or 'bottom'")
        
        return self.send_text(text, address)
    
    def clear_display(self):
        """Clear both rows with spaces"""
        self.send_top_row(" " * self.DISPLAY_WIDTH)
        self.send_bottom_row(" " * self.DISPLAY_WIDTH)
    
    def demo(self):
        """Run demonstration"""
        if not self.output:
            print("Error: Not connected")
            return
        
        print("\n" + "="*60)
        print("MOTOR MIX LCD DEMO")
        print("="*60)
        
        # Clear display
        print("\n1. Clearing display...")
        self.clear_display()
        input("   Press Enter to continue...")
        
        # Send top row
        print("\n2. Sending top row: 'TOP ROW TEST'")
        self.send_top_row("TOP ROW TEST")
        input("   Press Enter to continue...")
        
        # Send bottom row
        print("\n3. Sending bottom row: 'BOTTOM ROW TEST'")
        self.send_bottom_row("BOTTOM ROW TEST")
        input("   Press Enter to continue...")
        
        # Send per-strip
        print("\n4. Sending individual strips:")
        self.clear_display()
        for strip in range(1, 9):
            label = f"ST{strip:1d}"
            self.send_strip(strip, label, 'top')
            print(f"   Strip {strip}: '{label}'")
        
        input("   Press Enter to continue...")
        
        # Send 8-channel layout
        print("\n5. Sending channel layout (Bass, Synth, Kick, Snare, etc.):")
        self.clear_display()
        channels_top = ["Bass ", "Synth", "Kick ", "Snare", "Tom  ", "Clap ", "Perc ", "Pad  "]
        channels_bot = ["V:00 ", "V:50 ", "V:FF ", "V:80 ", "V:40 ", "V:20 ", "V:60 ", "V:FF "]
        
        for strip in range(1, 9):
            self.send_strip(strip, channels_top[strip-1], 'top')
            self.send_strip(strip, channels_bot[strip-1], 'bottom')
            print(f"   {channels_top[strip-1]} / {channels_bot[strip-1]}")
        
        input("   Press Enter to finish...")
        self.clear_display()
        print("\n✓ Demo complete!")


def main():
    parser = argparse.ArgumentParser(
        description="Motor Mix LCD Display Control",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List ports
  python send_lcd_message.py --list
  
  # Send text to top row
  python send_lcd_message.py --port "Motor Mix" --top "Hello World"
  
  # Send to specific address
  python send_lcd_message.py --port "Motor Mix" --text "Test" --address 0
  
  # Send per-strip
  python send_lcd_message.py --port "Motor Mix" --strip 1 "Bass " --strip 2 "Synth"
  
  # Run demo
  python send_lcd_message.py --port "Motor Mix" --demo
        """
    )
    
    parser.add_argument('--list', action='store_true', help='List available MIDI ports')
    parser.add_argument('--port', type=str, help='MIDI output port name')
    parser.add_argument('--text', type=str, help='Text to send at specific address')
    parser.add_argument('--address', type=lambda x: int(x, 0), default=0, 
                       help='LCD address (0-79, hex ok: 0x00-0x4F)')
    parser.add_argument('--top', type=str, help='Send to top row (40 chars)')
    parser.add_argument('--bottom', type=str, help='Send to bottom row (40 chars)')
    parser.add_argument('--strip', type=int, nargs=2, action='append',
                       metavar=('NUM', 'TEXT'), 
                       help='Send to strip 1-8 (5 chars each)')
    parser.add_argument('--demo', action='store_true', help='Run demonstration')
    
    args = parser.parse_args()
    
    # List ports and exit
    if args.list:
        lcd = MotorMixLCD()
        return 0
    
    # Need port for other commands
    if not args.port:
        print("Error: --port required (use --list to see available ports)")
        return 1
    
    # Connect
    lcd = MotorMixLCD()
    if not lcd.connect(args.port):
        return 1
    
    try:
        # Demo mode
        if args.demo:
            lcd.demo()
        
        # Send text to top row
        elif args.top:
            lcd.send_top_row(args.top)
        
        # Send text to bottom row
        elif args.bottom:
            lcd.send_bottom_row(args.bottom)
        
        # Send text to strips
        elif args.strip:
            for strip_num, text in args.strip:
                lcd.send_strip(strip_num, text, 'top')
        
        # Send text at specific address
        elif args.text:
            lcd.send_text(args.text, args.address)
        
        else:
            parser.print_help()
    
    finally:
        lcd.disconnect()
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
