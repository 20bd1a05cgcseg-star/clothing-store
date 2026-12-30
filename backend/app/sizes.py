"""Puts sizes in the order a shopper expects, because "10" sorts before "2T" alphabetically."""

LETTER_SIZES = ["XS", "S", "M", "L", "XL", "XXL"]
KIDS_SIZES = ["2T", "3T", "4T", "6", "8", "10", "12", "14"]


def size_order(size: str) -> tuple[int, int, int]:
    """A sort key: letter sizes first, then waist x length such as 32x30, then kids sizes."""
    if size in LETTER_SIZES:
        return (0, LETTER_SIZES.index(size), 0)
    if size in KIDS_SIZES:
        return (2, KIDS_SIZES.index(size), 0)
    waist, _, length = size.partition("x")
    if waist.isdigit() and length.isdigit():
        return (1, int(waist), int(length))
    return (3, 0, 0)
