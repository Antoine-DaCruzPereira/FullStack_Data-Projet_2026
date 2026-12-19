class DomainError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ResourceNotFound(DomainError):
    pass


class BusinessConflict(DomainError):
    pass


class AccessDenied(DomainError):
    pass


class EmailAlreadyUsed(DomainError):
    pass
