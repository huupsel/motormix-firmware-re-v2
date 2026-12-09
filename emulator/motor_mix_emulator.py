#!/usr/bin/env python3
"""
Motor Mix Hardware Emulator - Enhanced Version
Emulates the Motor Mix controller with 8 motorized faders, full layout, and MIDI I/O
"""

import sys
from typing import Optional
from dataclasses import dataclass
import rtmidi

try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
        QSlider, QLabel, QPushButton, QComboBox, QStatusBar, QMessageBox,
        QGridLayout, QFrame
    )
    from PyQt6.QtCore import Qt, pyqtSignal, QThread, pyqtSlot
    from PyQt6.QtGui import QFont, QColor, QBrush, QIcon
except ImportError:
    print("Error: PyQt6 not installed. Install with: pip install PyQt6")
    sys.exit(1)


@dataclass
class MidiConfig:
    """MIDI configuration"""
    output_port: Optional[str] = None
    input_port: Optional[str] = None
    midi_channel: int = 0


class MotorMixFirmware:
    """Emulates Motor Mix firmware MIDI logic"""
    
    # CC numbers for faders (0-7 MSB, 32-39 LSB)
    CC_FADER_MSB = list(range(0, 8))      # CC 0-7
    CC_FADER_LSB = list(range(32, 40))    # CC 32-39
    
    def __init__(self):
        self.fader_values = [0] * 8  # 14-bit values (0-16383)
    
    def set_fader_value(self, fader_index: int, value_14bit: int) -> tuple:
        """
        Set fader value and return MIDI messages
        
        Returns:
            tuple: (status_byte, cc_msb, val_msb, cc_lsb, val_lsb)
        """
        value_14bit = max(0, min(16383, value_14bit))
        self.fader_values[fader_index] = value_14bit
        
        val_msb = (value_14bit >> 7) & 0x7F  # Upper 7 bits
        val_lsb = value_14bit & 0x7F          # Lower 7 bits
        
        status_byte = 0xB0  # CC status on channel 1
        cc_msb = self.CC_FADER_MSB[fader_index]
        cc_lsb = self.CC_FADER_LSB[fader_index]
        
        return (status_byte, cc_msb, val_msb, cc_lsb, val_lsb)
    
    def fader_to_14bit(self, slider_position: int) -> int:
        """Convert slider position (0-100) to 14-bit MIDI value (0-16383)"""
        return int((slider_position / 100.0) * 16383)
    
    def bit14_to_slider(self, value_14bit: int) -> int:
        """Convert 14-bit MIDI value to slider position (0-100)"""
        return int((value_14bit / 16383.0) * 100)


class MidiThread(QThread):
    """Background thread for MIDI input handling"""
    
    midi_received = pyqtSignal(bytes)
    error = pyqtSignal(str)
    
    def __init__(self, input_port_name: Optional[str] = None):
        super().__init__()
        self.running = True
        self.input_port_name = input_port_name
        self.midiin = None
    
    def run(self):
        """MIDI input loop"""
        try:
            self.midiin = rtmidi.MidiIn()
            ports = self.midiin.get_ports()
            
            if not ports:
                self.midiin.open_virtual_port("Motor Mix Emulator Input")
                return
            
            port_index = 0
            if self.input_port_name:
                for i, port in enumerate(ports):
                    if self.input_port_name in port:
                        port_index = i
                        break
            
            self.midiin.open_port(port_index)
            
            while self.running:
                msg = self.midiin.get_message()
                if msg:
                    midi_data, _ = msg
                    self.midi_received.emit(bytes(midi_data))
                else:
                    self.msleep(10)
        
        except Exception as e:
            self.error.emit(f"MIDI input error: {str(e)}")
    
    def stop(self):
        """Stop the MIDI input thread"""
        self.running = False
        self.wait()


class FaderWidget(QWidget):
    """Custom widget for a single fader with knob visualization"""
    
    valueChanged = pyqtSignal(int)
    
    def __init__(self, fader_number: int):
        super().__init__()
        self.fader_number = fader_number
        
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Fader label
        label = QLabel(f"Fader {fader_number}")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        layout.addWidget(label)
        
        # Vertical slider
        self.slider = QSlider(Qt.Orientation.Vertical)
        self.slider.setMinimum(0)
        self.slider.setMaximum(100)
        self.slider.setValue(0)
        self.slider.setMinimumHeight(300)
        self.slider.setStyleSheet(self._get_stylesheet())
        self.slider.valueChanged.connect(self.valueChanged.emit)
        layout.addWidget(self.slider)
        
        # Value display
        self.value_label = QLabel("0")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.value_label.setFont(QFont("Courier", 9))
        layout.addWidget(self.value_label)
        
        # CC display
        self.cc_label = QLabel(f"CC{fader_number}/CC{fader_number+32}")
        self.cc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cc_label.setFont(QFont("Courier", 7))
        self.cc_label.setStyleSheet("color: #666;")
        layout.addWidget(self.cc_label)
        
        self.setLayout(layout)
    
    def _get_stylesheet(self) -> str:
        """Get stylesheet for fader slider"""
        return """
            QSlider::groove:vertical {
                background-color: #2a2a2a;
                width: 10px;
                border-radius: 5px;
                border: 1px solid #1a1a1a;
            }
            QSlider::handle:vertical {
                background-color: #0066CC;
                height: 20px;
                margin: -5px 0px;
                border-radius: 10px;
                border: 2px solid #004499;
            }
            QSlider::handle:vertical:hover {
                background-color: #0080FF;
                border: 2px solid #0066CC;
            }
            QSlider::handle:vertical:pressed {
                background-color: #004488;
            }
        """
    
    def set_value(self, value: int):
        """Set fader value without emitting signal"""
        self.slider.blockSignals(True)
        self.slider.setValue(value)
        self.slider.blockSignals(False)
    
    def update_display(self, value_14bit: int, cc_msb: int, val_msb: int, 
                      cc_lsb: int, val_lsb: int):
        """Update the display labels with current MIDI values"""
        self.value_label.setText(f"{value_14bit}\n({val_msb}|{val_lsb})")
        self.cc_label.setText(f"CC{cc_msb}:{val_msb} | CC{cc_lsb}:{val_lsb}")


class MotorMixEmulator(QMainWindow):
    """Main Motor Mix emulator window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Motor Mix Emulator - MIDI Controller")
        self.setGeometry(100, 50, 1400, 700)
        self.setStyleSheet("QMainWindow { background-color: #1a1a1a; color: #fff; }")
        
        # Firmware emulation
        self.firmware = MotorMixFirmware()
        
        # MIDI setup
        self.midi_config = MidiConfig()
        self.midiout = None
        self.midiin_thread = None
        
        # UI setup
        self.init_ui()
        
        # Try to connect MIDI
        self.setup_midi()
        
        # Status bar
        self.statusBar().setStyleSheet("background-color: #2a2a2a; color: #fff;")
        self.statusBar().showMessage("Ready")
    
    def init_ui(self):
        """Initialize the user interface"""
        central_widget = QWidget()
        central_widget.setStyleSheet("QWidget { background-color: #1a1a1a; }")
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # === HEADER SECTION ===
        header_layout = QHBoxLayout()
        
        title = QLabel("🎚️ Motor Mix Hardware Emulator")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # MIDI Port selector
        midi_layout = QHBoxLayout()
        
        midi_layout.addWidget(QLabel("MIDI Out:"))
        self.output_port_combo = QComboBox()
        self.output_port_combo.setStyleSheet(self._get_combo_stylesheet())
        self.refresh_midi_ports()
        midi_layout.addWidget(self.output_port_combo)
        
        midi_layout.addWidget(QLabel("MIDI In:"))
        self.input_port_combo = QComboBox()
        self.input_port_combo.setStyleSheet(self._get_combo_stylesheet())
        self.refresh_midi_ports()
        midi_layout.addWidget(self.input_port_combo)
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh_midi_ports)
        refresh_btn.setStyleSheet(self._get_button_stylesheet())
        midi_layout.addWidget(refresh_btn)
        
        connect_btn = QPushButton("🔌 Connect")
        connect_btn.clicked.connect(self.setup_midi)
        connect_btn.setStyleSheet(self._get_button_stylesheet())
        midi_layout.addWidget(connect_btn)
        
        header_layout.addLayout(midi_layout)
        main_layout.addLayout(header_layout)
        
        # === FADERS SECTION ===
        faders_label = QLabel("FADERS")
        faders_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        faders_label.setStyleSheet("color: #0066CC;")
        main_layout.addWidget(faders_label)
        
        faders_layout = QHBoxLayout()
        faders_layout.setSpacing(10)
        
        self.fader_widgets = []
        
        for i in range(8):
            fader_widget = FaderWidget(i + 1)
            fader_widget.valueChanged.connect(lambda val, idx=i: self.on_fader_moved(idx, val))
            self.fader_widgets.append(fader_widget)
            faders_layout.addWidget(fader_widget)
        
        main_layout.addLayout(faders_layout)
        
        # === DEBUG/STATUS SECTION ===
        debug_label = QLabel("MIDI Monitor")
        debug_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        debug_label.setStyleSheet("color: #0066CC;")
        main_layout.addWidget(debug_label)
        
        self.debug_text = QLabel("Waiting for MIDI messages...")
        self.debug_text.setFont(QFont("Courier", 9))
        self.debug_text.setStyleSheet(
            "background-color: #0a0a0a; color: #00FF00; padding: 10px; "
            "border: 1px solid #333; border-radius: 5px; min-height: 100px;"
        )
        self.debug_text.setWordWrap(True)
        self.debug_text.setAlignment(Qt.AlignmentFlag.AlignTop)
        main_layout.addWidget(self.debug_text)
        
        central_widget.setLayout(main_layout)
    
    def _get_combo_stylesheet(self) -> str:
        """Get stylesheet for combo boxes"""
        return """
            QComboBox {
                background-color: #2a2a2a;
                color: #fff;
                padding: 5px;
                border: 1px solid #444;
                border-radius: 4px;
            }
            QComboBox::drop-down { border: none; }
            QComboBox QAbstractItemView {
                background-color: #2a2a2a;
                color: #fff;
                selection-background-color: #0066CC;
            }
        """
    
    def _get_button_stylesheet(self) -> str:
        """Get stylesheet for buttons"""
        return """
            QPushButton {
                background-color: #0066CC;
                color: #fff;
                padding: 6px 12px;
                border-radius: 4px;
                border: none;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0080FF;
            }
            QPushButton:pressed {
                background-color: #004488;
            }
        """
    
    def refresh_midi_ports(self):
        """Refresh available MIDI ports"""
        self.output_port_combo.clear()
        self.input_port_combo.clear()
        
        try:
            midout = rtmidi.MidiOut()
            ports = midout.get_ports()
            
            if not ports:
                self.output_port_combo.addItem("(Virtual Port)")
                self.input_port_combo.addItem("(Virtual Port)")
            else:
                for port in ports:
                    self.output_port_combo.addItem(port)
                    self.input_port_combo.addItem(port)
            
            del midout
            self.statusBar().showMessage(f"Found {len(ports)} MIDI ports")
        except Exception as e:
            self.statusBar().showMessage(f"Error listing MIDI ports: {e}")
    
    def setup_midi(self):
        """Setup MIDI output and input"""
        try:
            # Setup output
            if self.midiout:
                del self.midiout
            
            self.midiout = rtmidi.MidiOut()
            port_name = self.output_port_combo.currentText()
            
            ports = self.midiout.get_ports()
            if ports and port_name != "(Virtual Port)":
                for i, port in enumerate(ports):
                    if port_name in port:
                        self.midiout.open_port(i)
                        break
            else:
                self.midiout.open_virtual_port("Motor Mix Emulator Output")
            
            self.midi_config.output_port = port_name
            
            # Setup input thread
            if self.midiin_thread:
                self.midiin_thread.stop()
            
            input_port = self.input_port_combo.currentText()
            self.midiin_thread = MidiThread(input_port)
            self.midiin_thread.midi_received.connect(self.on_midi_received)
            self.midiin_thread.error.connect(self.on_midi_error)
            self.midiin_thread.start()
            
            msg = f"✅ MIDI Connected - Out: {port_name} | In: {input_port}"
            self.statusBar().showMessage(msg)
            self._update_debug(msg)
        
        except Exception as e:
            self.statusBar().showMessage(f"❌ MIDI setup error: {e}")
            QMessageBox.critical(self, "MIDI Error", f"Failed to setup MIDI: {e}")
    
    def on_fader_moved(self, fader_index: int, slider_value: int):
        """Handle fader movement"""
        # Convert slider (0-100) to 14-bit MIDI value (0-16383)
        value_14bit = self.firmware.fader_to_14bit(slider_value)
        
        # Get MIDI messages
        status, cc_msb, val_msb, cc_lsb, val_lsb = self.firmware.set_fader_value(
            fader_index, value_14bit
        )
        
        # Send MIDI CC messages
        if self.midiout:
            self.midiout.send_message([status, cc_msb, val_msb])
            self.midiout.send_message([status, cc_lsb, val_lsb])
        
        # Update fader widget display
        self.fader_widgets[fader_index].update_display(
            value_14bit, cc_msb, val_msb, cc_lsb, val_lsb
        )
        
        # Debug output
        self._update_debug(
            f"TX: Fader {fader_index+1} → {value_14bit} "
            f"(B0 {cc_msb:02X} {val_msb:02X} | B0 {cc_lsb:02X} {val_lsb:02X})"
        )
    
    def on_midi_received(self, data: bytes):
        """Handle incoming MIDI messages"""
        if len(data) >= 3:
            status = data[0]
            cc = data[1]
            value = data[2]
            
            # Check if it's a CC message for a fader
            if status == 0xB0:  # CC on channel 1
                for i, cc_num in enumerate(self.firmware.CC_FADER_MSB):
                    if cc == cc_num:
                        # Update fader position
                        value_14bit = (value << 7)
                        slider_pos = self.firmware.bit14_to_slider(value_14bit)
                        self.fader_widgets[i].set_value(slider_pos)
                        self._update_debug(f"RX: Fader {i+1} MSB (CC{cc}) = {value}")
            
            self._update_debug(f"RX: {' '.join(f'{b:02X}' for b in data)}")
    
    def on_midi_error(self, error_msg: str):
        """Handle MIDI errors"""
        self.statusBar().showMessage(f"❌ {error_msg}")
        self._update_debug(f"ERROR: {error_msg}")
    
    def _update_debug(self, message: str):
        """Update debug output (keep last 5 messages)"""
        current = self.debug_text.text()
        if current == "Waiting for MIDI messages...":
            lines = [message]
        else:
            lines = current.split('\n')
            lines = lines[-4:] if len(lines) >= 5 else lines
            lines.append(message)
        
        self.debug_text.setText('\n'.join(lines))
    
    def closeEvent(self, event):
        """Clean up on window close"""
        if self.midiin_thread:
            self.midiin_thread.stop()
        
        if self.midiout:
            del self.midiout
        
        event.accept()


def main():
    """Entry point"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    emulator = MotorMixEmulator()
    emulator.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
