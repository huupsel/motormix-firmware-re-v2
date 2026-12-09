"""
Motormix Remote Script for Ableton Live 11+
Maps 8 motorized faders to track volumes with bank support

Installation:
1. Locate Ableton Remote Scripts folder:
   macOS:   ~/Music/Ableton Live 11 Preferences/Remote Scripts/
   Windows: C:\\Users\\<username>\\AppData\\Roaming\\Ableton\\Live 11.x\\Preferences\\Remote Scripts\\

2. Create folder: Motormix

3. Copy this file to: Motormix/__init__.py

4. Create empty file: Motormix/MIDI Remote Scripts Info.txt
   (Optional, helps Ableton recognize it)

5. Restart Ableton Live

6. Set up control surface:
   - Preferences > MIDI/Sync > Control Surfaces
   - New entry: Motormix
   - MIDI Input: Motormix > mm out
   - MIDI Output: Motormix > mm in

Usage:
- Each fader controls one track volume (banks of 8)
- Motorized faders follow Ableton volume changes
- Drag faders in Motormix to change Ableton track volumes
"""

from __future__ import absolute_import, print_function, unicode_literals

import Live
from Live.Midi import CTRL_STATUS
import logging

logger = logging.getLogger(__name__)


class MotormixController(Live.ControlSurface.ControlSurface):
    """Motormix controller for Ableton Live"""
    
    def __init__(self, c_instance):
        super(MotormixController, self).__init__(c_instance)
        
        self.log_message("=" * 60)
        self.log_message("Initializing Motormix Remote Script")
        self.log_message("=" * 60)
        
        # Configuration
        self.NUM_FADERS = 8
        self.CURRENT_BANK = 0
        
        # MIDI CC assignments from Motormix firmware
        self.FADER_CC_MSB = list(range(0, 8))      # CC 0-7 (MSB - upper 7 bits)
        self.FADER_CC_LSB = list(range(32, 40))    # CC 32-39 (LSB - lower 7 bits)
        
        # 14-bit value storage per fader
        self.fader_values = [0] * 8
        
        # Track volume listeners
        self.volume_listeners = []
        
        # Setup MIDI message handlers
        self._setup_midi_handlers()
        
        # Listen to track changes
        self.song.add_tracks_listener(self._on_tracks_changed)
        self.song.add_return_tracks_listener(self._on_return_tracks_changed)
        
        self.log_message("✅ Motormix initialized")
        self.log_message(f"   8 faders ready")
        self.log_message(f"   Banks: Tracks 1-8, 9-16, 17-24, etc.")
        self.log_message("=" * 60)
    
    def _setup_midi_handlers(self):
        """Setup MIDI CC message routing"""
        # Map all CC messages from Motormix to handlers
        # This will be called for every MIDI CC message received
        pass
    
    def disconnect(self):
        """Clean up on disconnect"""
        # Remove all listeners
        for listener in self.volume_listeners:
            try:
                listener['track'].mixer_device.volume.remove_value_listener(
                    listener['callback']
                )
            except:
                pass
        
        self.song.remove_tracks_listener(self._on_tracks_changed)
        self.song.remove_return_tracks_listener(self._on_return_tracks_changed)
        
        self.log_message("Motormix disconnected")
        super(MotormixController, self).disconnect()
    
    def receive_midi(self, midi_message_bytes):
        """
        Handle incoming MIDI messages from Motormix
        
        MIDI message format: [status, data1, data2]
        CC: [0xB0, CC_number, value]
        """
        status = midi_message_bytes[0]
        
        # Only handle Control Change (0xB0 = CC on channel 1)
        if status == 0xB0 and len(midi_message_bytes) >= 3:
            cc_num = midi_message_bytes[1]
            cc_value = midi_message_bytes[2]
            
            self._handle_cc(cc_num, cc_value)
    
    def _handle_cc(self, cc_num, cc_value):
        """Handle individual CC message from Motormix"""
        # Find which fader this CC belongs to
        
        # Check MSB CCs (0-7)
        if cc_num in self.FADER_CC_MSB:
            fader_idx = self.FADER_CC_MSB.index(cc_num)
            # Update upper 7 bits
            self.fader_values[fader_idx] = (self.fader_values[fader_idx] & 0x7F) | (cc_value << 7)
            self._update_track_volume(fader_idx)
        
        # Check LSB CCs (32-39)
        elif cc_num in self.FADER_CC_LSB:
            fader_idx = self.FADER_CC_LSB.index(cc_num)
            # Update lower 7 bits
            self.fader_values[fader_idx] = (self.fader_values[fader_idx] & 0x3F80) | cc_value
            self._update_track_volume(fader_idx)
    
    def _update_track_volume(self, fader_idx):
        """Update track volume based on fader value"""
        track_idx = self.CURRENT_BANK * self.NUM_FADERS + fader_idx
        
        # Get track
        if track_idx < len(self.song.tracks):
            track = self.song.tracks[track_idx]
            
            # Convert 14-bit MIDI value (0-16383) to Ableton volume (0-2)
            # 0 = silent, 1 = unity (0dB), 2 = max boost
            midi_value = self.fader_values[fader_idx]
            
            # Map: 0 → 0.0 (silent), 16383 → 2.0 (max boost)
            ableton_volume = (midi_value / 16383.0) * 2.0
            
            # Clamp to Ableton's volume range
            ableton_volume = max(0.0, min(2.0, ableton_volume))
            
            # Update track volume
            track.mixer_device.volume.value = ableton_volume
            
            self.log_message(
                f"Fader {fader_idx + 1} → Track {track_idx + 1}: "
                f"MIDI {midi_value:5d} = Volume {ableton_volume:.2f}"
            )
    
    def _send_motorized_feedback(self, fader_idx, volume_value):
        """
        Send CC messages to update Motormix fader position
        (Motorized feedback from Ableton to Motormix)
        """
        # Convert Ableton volume (0-2) to 14-bit MIDI value (0-16383)
        midi_value = int((volume_value / 2.0) * 16383)
        midi_value = max(0, min(16383, midi_value))
        
        # Split into MSB and LSB
        val_msb = (midi_value >> 7) & 0x7F    # Upper 7 bits
        val_lsb = midi_value & 0x7F             # Lower 7 bits
        
        # Get CC numbers for this fader
        cc_msb = self.FADER_CC_MSB[fader_idx]
        cc_lsb = self.FADER_CC_LSB[fader_idx]
        
        # Send CC messages to Motormix
        # Format: [status, cc_number, value]
        # 0xB0 = CC status on channel 1
        self.send_midi([0xB0, cc_msb, val_msb])
        self.send_midi([0xB0, cc_lsb, val_lsb])
        
        self.log_message(
            f"Motorized Fader {fader_idx + 1}: "
            f"Volume {volume_value:.2f} → MIDI {midi_value}"
        )
    
    def _setup_volume_listeners(self):
        """Setup listeners for motorized feedback"""
        # Remove old listeners
        for listener in self.volume_listeners:
            try:
                listener['track'].mixer_device.volume.remove_value_listener(
                    listener['callback']
                )
            except:
                pass
        
        self.volume_listeners = []
        
        # Create listeners for all 8 faders in current bank
        for fader_idx in range(self.NUM_FADERS):
            track_idx = self.CURRENT_BANK * self.NUM_FADERS + fader_idx
            
            if track_idx < len(self.song.tracks):
                track = self.song.tracks[track_idx]
                
                # Create callback for this fader
                def make_listener(idx):
                    def listener():
                        volume = self.song.tracks[
                            self.CURRENT_BANK * self.NUM_FADERS + idx
                        ].mixer_device.volume.value
                        self._send_motorized_feedback(idx, volume)
                    return listener
                
                callback = make_listener(fader_idx)
                track.mixer_device.volume.add_value_listener(callback)
                
                self.volume_listeners.append({
                    'track': track,
                    'callback': callback
                })
    
    def _on_tracks_changed(self):
        """Called when track list changes"""
        self.log_message("Track list changed - updating listeners")
        self._setup_volume_listeners()
    
    def _on_return_tracks_changed(self):
        """Called when return track list changes"""
        self.log_message("Return tracks changed")
    
    def change_bank(self, direction):
        """
        Change bank (up or down)
        Can be called from a custom button mapping
        
        Args:
            direction: 1 for next bank, -1 for previous bank
        """
        new_bank = self.CURRENT_BANK + direction
        
        # Clamp to valid banks
        max_banks = (len(self.song.tracks) + self.NUM_FADERS - 1) // self.NUM_FADERS
        new_bank = max(0, min(new_bank, max_banks - 1))
        
        self.CURRENT_BANK = new_bank
        self._setup_volume_listeners()
        
        track_start = new_bank * self.NUM_FADERS + 1
        track_end = min((new_bank + 1) * self.NUM_FADERS, len(self.song.tracks))
        
        self.log_message(f"Bank {new_bank + 1}: Tracks {track_start}-{track_end}")


def create_instance(c_instance):
    """Entry point called by Ableton Live"""
    return MotormixController(c_instance)
