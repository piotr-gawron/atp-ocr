from features.atp_parser.dtos.PowerEntry import PowerEntry


class RefrigerationUnit:
    def __init__(
            self,
            type: str = "",
            serial_number: str = "",
            power: list[PowerEntry] = None
    ):
        self.type = type
        self.serial_number = serial_number
        if power is None:
            self.power = []
        else:
            self.power = power

    def to_dict(self):
        return {
            "type": self.type,
            "serial_number": self.serial_number,
            "power": [entry.to_dict() for entry in self.power],
        }
