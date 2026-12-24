class AppException(Exception):
    """Base exception for Freelance AI Agent."""

    def __init__(
        self,
        message: str,
        code: str = "APP_ERROR"
    ):
        self.message = message
        self.code = code

        super().__init__(message)


class ConfigurationError(AppException):
    pass


class DatabaseError(AppException):
    pass


class IntegrationError(AppException):
    pass


class KarlancerError(IntegrationError):
    pass


class KarlancerConnectionError(KarlancerError):
    pass


class KarlancerParsingError(KarlancerError):
    pass


class ProjectError(AppException):
    pass


class ProjectNotFoundError(ProjectError):
    pass


class AIError(AppException):
    pass
