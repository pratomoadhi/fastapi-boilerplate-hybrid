class DomainError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class EntityNotFoundError(DomainError):
    def __init__(self, entity_name: str, entity_id: str) -> None:
        super().__init__(
            code=f"{entity_name.upper()}_NOT_FOUND",
            message=f"{entity_name.capitalize()} '{entity_id}' was not found.",
        )