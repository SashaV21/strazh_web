class AppException(Exception):
    message: str = "Base App Exception"
    code: str = "100"
    status: int = 500

    def __init__(self, message: str = "", **kwargs):
        self.details = kwargs
        self.details["code"] = self.code
        message = message or self.message
        message = ("[{code}] " + message).format(**self.details)
        self.details["message"] = message
        super().__init__(message)


class AuthBaseError(AppException):
    message: str = "Base Auth error"
    code: str = "200"
    status: int = 403


class InvalidTokenError(AuthBaseError):
    message: str = "JWT token is invalid"
    code: str = "201"


class UserAlreadyExistError(AuthBaseError):
    message: str = "Username or email already taken"
    code: str = "202"
    status: int = 409


class InvalidCredintalsError(AuthBaseError):
    message: str = "Invalid username or password"
    code: str = "203"
    status: int = 401


class FobiddenError(AuthBaseError):
    message: str = "Доступ запрещён"
    code: str = "403"
    status: int = 403


class NotFoundError(AppException):
    message: str = "Entity not found"
    code: str = "405"
    status: int = 404


class RoleAlreadyAssignedError(AuthBaseError):
    message: str = "Role already assigned to this user"
    code: str = "207"
    status: int = 409


class RoleNotAssgnedError(AuthBaseError):
    message: str = "Role is not assigned to this user"
    code: str = "208"
    status: int = 404


class StrazhBaseError(AppException):
    message: str = "Base Strazh error"
    code: str = "400"
    status: int = 400


class SubmissionNotFoundError(StrazhBaseError):
    message: str = "Submission not found"
    code: str = "401"
    status: int = 404


class InvalidSubmissionContentError(StrazhBaseError):
    message: str = "Invalid submission content"
    code: str = "402"
    status: int = 400


class TrialExhaustedError(StrazhBaseError):
    message: str = "Trial check limit reached"
    code: str = "403"
    status: int = 403


class EmailNotVerifiedError(AuthBaseError):
    message: str = "Email not verified"
    code: str = "209"
    status: int = 403


class PasswordMismatchError(AuthBaseError):
    message: str = "Passwords do not match"
    code: str = "210"
    status: int = 400
