# GPT OSS 120b
# -*- coding: utf-8 -*-
"""Main entry point for the test_project package.

This module provides two separate utilities:

1. ``list_directory`` – a small helper that lists the contents of the current
   working directory (the original functionality of the file).
2. A **user registration** subsystem that stores registered users in a simple
   text‑file database.  The implementation follows common best practices:
   - type hints and ``dataclasses`` for clear data modelling;
   - input validation and duplicate‑check logic;
   - password hashing using :pymod:`hashlib` (no plain‑text passwords are stored);
   - a thin, pure‑Python “database” based on a line‑delimited CSV file;
   - comprehensive docstrings and logging.

The module also contains a short demonstration that can be executed with
``python -m test_project.main``.
"""

from __future__ import annotations

import csv
import hashlib
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import List

# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------
# In a real‑world application the logger would be configured by the application
# entry point or a dedicated configuration file.  For the purpose of this
# educational project a simple configuration is sufficient.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class User:
    """Immutable representation of a registered user.

    Attributes
    ----------
    username: str
        Unique identifier chosen by the user.
    email: str
        User's e‑mail address.
    password_hash: str
        Hex‑encoded SHA‑256 hash of the user's password.
    """

    username: str
    email: str
    password_hash: str

    def to_record(self) -> List[str]:
        """Convert the user instance into a CSV‑compatible record.

        Returns
        -------
        List[str]
            ``[username, email, password_hash]`` suitable for ``csv.writer``.
        """

        return [self.username, self.email, self.password_hash]

    @staticmethod
    def from_record(record: List[str]) -> "User":
        """Create a :class:`User` from a CSV record.

        Parameters
        ----------
        record:
            A list ``[username, email, password_hash]``.
        """

        if len(record) != 3:
            raise ValueError(f"Invalid user record: {record!r}")
        username, email, password_hash = record
        return User(username=username, email=email, password_hash=password_hash)

# ---------------------------------------------------------------------------
# Helper functions for the “database”
# ---------------------------------------------------------------------------

def _db_path(path: str | os.PathLike) -> Path:
    """Resolve *path* to an absolute :class:`~pathlib.Path`.

    The function also ensures that the parent directory exists, creating it
    when necessary.
    """

    p = Path(path).expanduser().resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def load_users(db_file: str | os.PathLike = "users.txt") -> List[User]:
    """Load all users from *db_file*.

    Parameters
    ----------
    db_file:
        Path to the text‑file database.  If the file does not exist, an empty
        list is returned.

    Returns
    -------
    List[User]
        All registered users.
    """

    path = _db_path(db_file)
    if not path.is_file():
        logger.debug("User database %s does not exist – returning empty list", path)
        return []

    users: List[User] = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            try:
                users.append(User.from_record(row))
            except ValueError as exc:
                logger.warning("Skipping malformed user record %s: %s", row, exc)
    logger.info("Loaded %d user(s) from %s", len(users), path)
    return users


def _hash_password(password: str) -> str:
    """Return a SHA‑256 hex digest for *password*.

    The function deliberately uses a simple hash for educational purposes.  In
    production you would employ a dedicated password‑hashing library such as
    ``bcrypt`` or ``argon2``.
    """

    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _is_username_taken(username: str, users: List[User]) -> bool:
    """Check whether *username* already exists in *users*.
    """

    return any(user.username == username for user in users)


def register_user(
    username: str,
    email: str,
    password: str,
    db_file: str | os.PathLike = "users.txt",
) -> User:
    """Register a new user and persist the record.

    The function performs minimal validation:

    * ``username`` must be non‑empty and unique.
    * ``email`` must contain an ``@`` character.
    * ``password`` must be at least eight characters long.

    After validation the password is hashed and the new user is appended to the
    CSV‑style text file.

    Parameters
    ----------
    username:
        Desired login name.
    email:
        User's e‑mail address.
    password:
        Plain‑text password (will be hashed before storage).
    db_file:
        Destination file for the user database.

    Returns
    -------
    User
        The freshly created :class:`User` instance.

    Raises
    ------
    ValueError
        If validation fails.
    """

    logger.info("Attempting to register user %s", username)

    # Basic validation – raise ``ValueError`` with a clear message for callers.
    if not username:
        raise ValueError("Username must not be empty")
    if "@" not in email:
        raise ValueError("Invalid e‑mail address")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long")

    existing_users = load_users(db_file)
    if _is_username_taken(username, existing_users):
        raise ValueError(f"Username '{username}' is already taken")

    password_hash = _hash_password(password)
    new_user = User(username=username, email=email, password_hash=password_hash)

    path = _db_path(db_file)
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(new_user.to_record())
    logger.info("User %s registered successfully", username)
    return new_user

# ---------------------------------------------------------------------------
# Original utility – retained for backward compatibility
# ---------------------------------------------------------------------------

def list_directory() -> List[str]:
    """Return a list of entries in the current working directory.

    The function mirrors the behaviour of the original ``main`` implementation
    but is renamed to avoid confusion with the new registration API.
    """

    logger.info("Listing directory contents")
    cwd = os.getcwd()
    logger.debug("Current working directory: %s", cwd)
    try:
        entries = os.listdir(".")
        logger.info("Found %d entries", len(entries))
        return entries
    except Exception as exc:  # pragma: no cover – defensive programming
        logger.exception("Failed to list directory contents: %s", exc)
        raise

# ---------------------------------------------------------------------------
# Demonstration when executed as a script
# ---------------------------------------------------------------------------

def _demo() -> None:
    """Run a tiny demonstration of the registration workflow.

    The demo creates two users (the second attempt demonstrates error handling)
    and prints the current list of registered users.
    """

    demo_db = Path("demo_users.txt")
    # Ensure a clean start for the demo.
    if demo_db.is_file():
        demo_db.unlink()

    try:
        register_user("alice", "alice@example.com", "s3cur3P@ss", demo_db)
        register_user("bob", "bob@example.org", "another$Pass123", demo_db)
        # Attempt to register a duplicate – should raise ``ValueError``.
        register_user("alice", "alice2@example.com", "newpass123", demo_db)
    except ValueError as exc:
        logger.warning("Expected registration error: %s", exc)

    users = load_users(demo_db)
    print("\nRegistered users:")
    for user in users:
        print(f"- {user.username} ({user.email})")

    # Show that the original utility still works.
    print("\nCurrent directory entries:")
    for entry in list_directory():
        print(f"* {entry}")


if __name__ == "__main__":
    _demo()
