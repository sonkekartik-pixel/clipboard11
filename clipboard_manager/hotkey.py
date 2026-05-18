import keyboard

class HotkeyManager:
    def __init__(self):
        self._hotkeys = {}

    def register(self, hotkey_str: str, callback):
        if hotkey_str in self._hotkeys:
            keyboard.unregister_hotkey(hotkey_str)
        keyboard.register_hotkey(hotkey_str, callback)
        self._hotkeys[hotkey_str] = callback

    def unregister_all(self):
        for hotkey_str in list(self._hotkeys.keys()):
            keyboard.unregister_hotkey(hotkey_str)
        self._hotkeys.clear()