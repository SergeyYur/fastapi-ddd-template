from dataclasses import dataclass

from application.common.exceptions.base import BaseApplicationError


@dataclass(eq=True)
class RepoError(BaseApplicationError):
    message: str = "An error occurred at repository."


@dataclass(eq=True)
class CommitError(BaseApplicationError):
    message: str = "An error occurred at commit."


@dataclass(eq=True)
class RollbackError(BaseApplicationError):
    message: str = "An error occurred at rollback."
