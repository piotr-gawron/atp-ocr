class PowerEntry:
    def __init__(
            self,
            temperature: str = "",
            power: str = "",
    ):
        self.temperature = temperature
        self.power = power


    def to_dict(self):
        return {
            "temperature": self.temperature,
            "power": self.power,
        }
