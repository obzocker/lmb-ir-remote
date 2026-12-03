"""Command bytes of the LMB-RC handset. NEC adds the inverse bytes on the wire."""
from infrared_protocols.commands.nec import NECCommand

COMMANDS = {
    "power_toggle": 0x1A,
    "pause": 0x02,
    "volume_up": 0x01,
    "volume_down": 0x04,
    "cycle_up": 0x03,
    "cycle_down": 0x06,
    "brightness_up": 0x1B,
    "brightness_down": 0x1F,
    "effects_left": 0x09,
    "effects_right": 0x08,
    "red": 0x0C,
    "green": 0x0D,
    "blue": 0x0E,
    "yellow": 0x0F,
    "orange": 0x00,
    "magenta": 0x19,
    "warm_white": 0x0A,
    "cool_white": 0x07,
}


def encode(name: str) -> NECCommand:
    return NECCommand(address=0x80, command=COMMANDS[name])
