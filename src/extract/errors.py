"""Diagnostics safe for the exposure-blinded validation CLI."""


class CheckError(ValueError):
    """Use fixed check names, never input text or exception messages."""


def require(ok, name):
    if not ok:
        raise CheckError(name)


def cell_check(ok, name, page, row):
    if not ok:
        raise CheckError(f"{name} page {int(page)} row {int(row)}")
