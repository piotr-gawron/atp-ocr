class CertificateTest:
    def __init__(
            self,
            testing_station: str = "",
            report_number: str = "",
    ):
        self.testing_station = testing_station
        self.report_number = report_number

    def to_dict(self):
        return {
            "testing_station": self.testing_station,
            "report_number": self.report_number,
        }
