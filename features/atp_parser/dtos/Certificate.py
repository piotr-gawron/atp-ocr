from enum import Enum

from features.atp_parser.dtos.CertificateTest import CertificateTest
from features.atp_parser.dtos.RefrigerationUnit import RefrigerationUnit


class DocumentType(str, Enum):
    TUV = "TUV"
    DNV = "DNV"
    LT = "LT"
    KRA = "KRA"


class Certificate:
    def __init__(
            self,
            document_type: DocumentType,
            number: str = "",
            vin: str = "",
            assigned_by: str = "",
            insulated_box: str = "",
            issuing_authority: str = "",
            clazz: str = "",
            tests: list[CertificateTest] = None,
            k_coefficient: str = "",
            valid_until: str = "",  # string in format MM.YYYY
            date: str = "",  # string in format DD.MM.YYYY
            refrigeration_unit: RefrigerationUnit = None,
            insulated_box_production_date: str = "",  # string in format MM.YYYY
    ):
        self.number = number
        self.vin = vin
        self.assigned_by = assigned_by
        self.insulated_box = insulated_box
        self.insulated_box_production_date = insulated_box_production_date
        self.issuing_authority = issuing_authority
        self.clazz = clazz
        self.k_coefficient = k_coefficient
        self.valid_until = valid_until
        self.date = date
        if tests is None:
            self.tests = []
        else:
            self.tests = tests
        self.refrigeration_unit = refrigeration_unit
        self.document_type = document_type

    def to_dict(self):
        return {
            "number": self.number,
            "vin": self.vin,
            "assigned_by": self.assigned_by,
            "insulated_box": self.insulated_box,
            "insulated_box_production_date": self.insulated_box_production_date,
            "issuing_authority": self.issuing_authority,
            "class": self.clazz,
            "tests": [test.to_dict() for test in self.tests],
            "k_coefficient": self.k_coefficient,
            "valid_until": self.valid_until,
            "date": self.date,
            "refrigeration_unit": self.refrigeration_unit.to_dict() if self.refrigeration_unit is not None else None,
            "document_type": self.document_type
        }
