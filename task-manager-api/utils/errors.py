class DomainError(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.message = message


class ValidationError(DomainError):
    pass


class UnauthenticatedError(DomainError):
    pass


class ForbiddenError(DomainError):
    pass


class NotFoundError(DomainError):
    pass


class ConflictError(DomainError):
    pass
