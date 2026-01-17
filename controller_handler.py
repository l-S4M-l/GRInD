from PyQt5 import QtWidgets, QtCore
import XInput
import time
import json

class ControllerThread(QtCore.QThread):
    changed_state = QtCore.pyqtSignal(dict)

    def __init__(self, controller_id=0, parent=None):
        super().__init__(parent)
        self.controller_id = controller_id
        self._running = True
        self.stick_deadzone = 8000      # out of 32767
        self.trigger_deadzone = 30      # out of 255

    def apply_deadzone(self, value, deadzone):
        return value if abs(value) >= deadzone else 0

    def run(self):
        while self._running:
            try:
                state = XInput.get_state(self.controller_id)
            except XInput.XInputNotConnectedError:
                time.sleep(0.5)
                continue
            
            stick_vals = {
                "left_trigger": state.Gamepad.bLeftTrigger if state.Gamepad.bLeftTrigger >= self.trigger_deadzone else 0,
                "right_trigger": state.Gamepad.bRightTrigger if state.Gamepad.bRightTrigger >= self.trigger_deadzone else 0,
                "left_stick": (
                    self.apply_deadzone(state.Gamepad.sThumbLX, self.stick_deadzone),
                    self.apply_deadzone(state.Gamepad.sThumbLY, self.stick_deadzone)
                ),
                "right_stick": (
                    self.apply_deadzone(state.Gamepad.sThumbRX, self.stick_deadzone),
                    self.apply_deadzone(state.Gamepad.sThumbRY, self.stick_deadzone)
                ),
            }
            
            buttons = {
                "DPAD_UP": XInput.get_button_values(state)["DPAD_UP"],
                "DPAD_DOWN": XInput.get_button_values(state)["DPAD_DOWN"],
                "DPAD_LEFT": XInput.get_button_values(state)["DPAD_LEFT"],
                "DPAD_RIGHT": XInput.get_button_values(state)["DPAD_RIGHT"],
                "START": XInput.get_button_values(state)["START"],
                "BACK": XInput.get_button_values(state)["BACK"],
                "LEFT_THUMB": XInput.get_button_values(state)["LEFT_THUMB"],
                "RIGHT_THUMB": XInput.get_button_values(state)["RIGHT_THUMB"],
                "LEFT_SHOULDER": XInput.get_button_values(state)["LEFT_SHOULDER"],
                "RIGHT_SHOULDER": XInput.get_button_values(state)["RIGHT_SHOULDER"],
                "A": XInput.get_button_values(state)["A"],
                "B": XInput.get_button_values(state)["B"],
                "X": XInput.get_button_values(state)["X"],
                "Y": XInput.get_button_values(state)["Y"]
            }

            new_state = {
                "stick_values": stick_vals,
                "buttons": buttons
            }

            self.changed_state.emit(new_state)
            self.msleep(3)

    def stop(self):
        self._running = False
        self.wait()




if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)

    thread = ControllerThread()
    thread.changed_state.connect(lambda b: print("Pressed:", b["stick_values"]))
    thread.start()

    app.aboutToQuit.connect(thread.stop)
    sys.exit(app.exec_())