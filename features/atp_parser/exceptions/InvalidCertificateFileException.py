class InvalidCertificateFileException(Exception):
    def __init__(self, message="Invalid certificate file"):
        self.message = message
        super().__init__(self.message)
