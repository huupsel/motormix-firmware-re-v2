#!/usr/bin/env python3
"""
Unit tests for Motor Mix Emulator firmware logic
Tests MIDI CC calculation, 14-bit value encoding, and fader mapping
"""

import sys
import unittest

# Import the firmware class
sys.path.insert(0, '/Users/hugo/motormix-firmware-re-v2/emulator')
from motor_mix_emulator import MotorMixFirmware


class TestMotorMixFirmware(unittest.TestCase):
    """Test Motor Mix firmware MIDI logic"""
    
    def setUp(self):
        """Initialize firmware for each test"""
        self.fw = MotorMixFirmware()
    
    def test_fader_cc_mapping(self):
        """Test that faders map to correct CC numbers"""
        # Fader 1 should use CC 0 (MSB) and CC 32 (LSB)
        self.assertEqual(self.fw.CC_FADER_MSB[0], 0)
        self.assertEqual(self.fw.CC_FADER_LSB[0], 32)
        
        # Fader 8 should use CC 7 (MSB) and CC 39 (LSB)
        self.assertEqual(self.fw.CC_FADER_MSB[7], 7)
        self.assertEqual(self.fw.CC_FADER_LSB[7], 39)
    
    def test_fader_to_14bit_conversion(self):
        """Test slider position (0-100) to 14-bit value conversion"""
        # 0% = 0
        self.assertEqual(self.fw.fader_to_14bit(0), 0)
        
        # 50% ≈ 8192
        self.assertEqual(self.fw.fader_to_14bit(50), 8191)  # (50/100 * 16383)
        
        # 100% = 16383
        self.assertEqual(self.fw.fader_to_14bit(100), 16383)
    
    def test_14bit_to_slider_conversion(self):
        """Test 14-bit value to slider position conversion (reverse)"""
        # 0 = 0%
        self.assertEqual(self.fw.bit14_to_slider(0), 0)
        
        # 8191 ≈ 50%
        result = self.fw.bit14_to_slider(8191)
        self.assertAlmostEqual(result, 50, delta=1)
        
        # 16383 = 100%
        self.assertEqual(self.fw.bit14_to_slider(16383), 100)
    
    def test_14bit_value_splitting_min(self):
        """Test 14-bit value splitting at minimum (0)"""
        status, cc_msb, val_msb, cc_lsb, val_lsb = self.fw.set_fader_value(0, 0)
        
        self.assertEqual(status, 0xB0)       # CC status
        self.assertEqual(cc_msb, 0)          # CC 0
        self.assertEqual(val_msb, 0)         # MSB value = 0
        self.assertEqual(cc_lsb, 32)         # CC 32
        self.assertEqual(val_lsb, 0)         # LSB value = 0
    
    def test_14bit_value_splitting_mid(self):
        """Test 14-bit value splitting at 50% (8191)"""
        status, cc_msb, val_msb, cc_lsb, val_lsb = self.fw.set_fader_value(0, 8191)
        
        self.assertEqual(status, 0xB0)
        self.assertEqual(cc_msb, 0)
        self.assertEqual(val_msb, 63)        # (8191 >> 7) = 63
        self.assertEqual(cc_lsb, 32)
        self.assertEqual(val_lsb, 127)       # (8191 & 0x7F) = 127
    
    def test_14bit_value_splitting_max(self):
        """Test 14-bit value splitting at maximum (16383)"""
        status, cc_msb, val_msb, cc_lsb, val_lsb = self.fw.set_fader_value(0, 16383)
        
        self.assertEqual(status, 0xB0)
        self.assertEqual(cc_msb, 0)
        self.assertEqual(val_msb, 127)       # (16383 >> 7) = 127
        self.assertEqual(cc_lsb, 32)
        self.assertEqual(val_lsb, 127)       # (16383 & 0x7F) = 127
    
    def test_fader_value_clamping(self):
        """Test that out-of-range values are clamped"""
        # Test overflow
        status, cc_msb, val_msb, cc_lsb, val_lsb = self.fw.set_fader_value(0, 20000)
        self.assertEqual(self.fw.fader_values[0], 16383)  # Clamped to max
        
        # Test underflow
        status, cc_msb, val_msb, cc_lsb, val_lsb = self.fw.set_fader_value(1, -100)
        self.assertEqual(self.fw.fader_values[1], 0)  # Clamped to min
    
    def test_all_faders_independent(self):
        """Test that each fader has independent state"""
        self.fw.set_fader_value(0, 1000)
        self.fw.set_fader_value(1, 2000)
        self.fw.set_fader_value(7, 15000)
        
        self.assertEqual(self.fw.fader_values[0], 1000)
        self.assertEqual(self.fw.fader_values[1], 2000)
        self.assertEqual(self.fw.fader_values[7], 15000)
    
    def test_14bit_value_reconstruction(self):
        """Test that MSB/LSB can be recombined to original 14-bit value"""
        test_values = [0, 1234, 4096, 8191, 12345, 16383]
        
        for original in test_values:
            status, cc_msb, val_msb, cc_lsb, val_lsb = self.fw.set_fader_value(0, original)
            
            # Reconstruct 14-bit value
            reconstructed = (val_msb << 7) | val_lsb
            
            self.assertEqual(reconstructed, original, 
                           f"Failed for value {original}: got {reconstructed}")
    
    def test_fader_index_to_cc_mapping_all(self):
        """Test CC mapping for all 8 faders"""
        expected_msb = list(range(0, 8))
        expected_lsb = list(range(32, 40))
        
        self.assertEqual(self.fw.CC_FADER_MSB, expected_msb)
        self.assertEqual(self.fw.CC_FADER_LSB, expected_lsb)
    
    def test_midi_status_byte_always_b0(self):
        """Test that MIDI status byte is always 0xB0 (CC on channel 1)"""
        for fader_idx in range(8):
            for value in [0, 5000, 10000, 16383]:
                status, _, _, _, _ = self.fw.set_fader_value(fader_idx, value)
                self.assertEqual(status, 0xB0, 
                               f"Wrong status for fader {fader_idx}, value {value}")


class TestMotorMixIntegration(unittest.TestCase):
    """Integration tests for complete MIDI message flow"""
    
    def setUp(self):
        self.fw = MotorMixFirmware()
    
    def test_complete_fader_to_midi_flow(self):
        """Test complete flow: slider -> 14-bit -> CC messages"""
        # Simulate user dragging Fader 1 to 50%
        slider_pos = 50
        value_14bit = self.fw.fader_to_14bit(slider_pos)
        
        # Send to MIDI
        status, cc_msb, val_msb, cc_lsb, val_lsb = self.fw.set_fader_value(0, value_14bit)
        
        # Verify MIDI messages
        self.assertEqual(status, 0xB0)
        self.assertEqual(cc_msb, 0)      # CC 0 for Fader 1 MSB
        self.assertEqual(cc_lsb, 32)     # CC 32 for Fader 1 LSB
        
        # Verify values are 7-bit
        self.assertLessEqual(val_msb, 127)
        self.assertLessEqual(val_lsb, 127)
        
        # Reconstruct 14-bit
        reconstructed = (val_msb << 7) | val_lsb
        self.assertEqual(reconstructed, value_14bit)
    
    def test_daw_feedback_flow(self):
        """Test receiving MIDI from DAW and updating faders"""
        # Simulate DAW sending CC 0 (MSB) = 64 (represents 50%)
        msb_value = 64
        reconstructed_14bit = msb_value << 7
        slider_pos = self.fw.bit14_to_slider(reconstructed_14bit)
        
        # Should be close to 50%
        self.assertAlmostEqual(slider_pos, 50, delta=1)


def run_tests():
    """Run all tests with verbose output"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestMotorMixFirmware))
    suite.addTests(loader.loadTestsFromTestCase(TestMotorMixIntegration))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)
