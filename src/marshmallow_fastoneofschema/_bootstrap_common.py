from __future__ import annotations

import logging
import warnings
from importlib import metadata


def _installed(name: str) -> bool:
    try:
        metadata.distribution(name)
    except metadata.PackageNotFoundError:
        return False
    return True


def warn_if_both_installed() -> None:
    """Emit a warning if both upstream and fast packages are installed."""
    try:
        # Looked up by name: the .pth file runs this at every interpreter start, and reading the metadata of every
        # installed package took hundreds of milliseconds in a large environment.
        if _installed("marshmallow-oneofschema") and _installed(
            "marshmallow-fastoneofschema"
        ):
            msg = (
                "Both marshmallow-oneofschema and marshmallow-fastoneofschema are installed. "
                "Proceeding with the fast fork and ignoring the upstream package. "
                "For reliability, uninstall marshmallow-oneofschema."
            )
            logging.getLogger("marshmallow_oneofschema").error(msg)
            warnings.warn(msg, RuntimeWarning, stacklevel=2)
    except Exception:
        pass
