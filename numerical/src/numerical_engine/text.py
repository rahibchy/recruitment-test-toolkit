"""Numbers, money and small pieces of wording, turned into text."""
from __future__ import annotations

import math
from fractions import Fraction as F

MINUS = "−"


def is_int(x) -> bool:
    return F(x).denominator == 1


def decimals_ok(x, places: int) -> bool:
    """True if x has at most `places` decimal places."""
    return (F(x) * 10**places).denominator == 1


def round_to(x, places: int) -> F:
    """Round half up to `places` decimals, without going through a float."""
    scale = 10**places
    return F(math.floor(F(x) * scale + F(1, 2)), scale)


def num(x) -> str:
    """An exact number: 1,250, −3, 0.075, or 2/3 when the decimal does not end."""
    x = F(x)
    sign, size = (MINUS if x < 0 else ""), abs(x)
    if size.denominator == 1:
        return f"{sign}{size.numerator:,}"
    for places in range(1, 7):
        if decimals_ok(size, places):
            whole, part = divmod(int(size * 10**places), 10**places)
            return f"{sign}{whole:,}.{part:0{places}d}"
    return f"{sign}{size.numerator}/{size.denominator}"


def br(x) -> str:
    """Like num(), in brackets when the number is negative or a fraction."""
    s = num(x)
    return f"({s})" if s.startswith(MINUS) or "/" in s else s


def coef(a, letter: str) -> str:
    """A coefficient and its letter: 3x, x, −x, −2x."""
    if abs(a) == 1:
        return (MINUS if a < 0 else "") + letter
    return num(a) + letter


def plus(a, letter: str = "") -> str:
    """A further term of an expression: ' + 3x', ' − 5'."""
    body = coef(abs(a), letter) if letter else num(abs(a))
    return f" + {body}" if a > 0 else f" {MINUS} {body}"


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def a_an(noun: str) -> str:
    return ("an " if noun[:1].lower() in "aeiou" else "a ") + noun


def join_and(items) -> str:
    items = [str(i) for i in items]
    return ", ".join(items[:-1]) + " and " + items[-1]


class Money:
    """Writes amounts in one currency.

    "$" gives $1,200. A code or abbreviation is set off with a space: "Tk" gives Tk 1,200.
    For anything else use a pattern: "{} kr" gives 1,200 kr.
    """

    def __init__(self, currency: str = "$"):
        if not isinstance(currency, str) or not currency.strip():
            raise ValueError('The currency must be some text, such as "$", "EUR" or "{} kr".')
        if any(c.isdigit() for c in currency):
            raise ValueError("The currency must not contain digits.")
        currency = currency.strip()
        if "{}" in currency:
            self.pattern = currency
        elif currency[-1].isalpha() or currency[-1] == ".":
            self.pattern = currency + " {}"
        else:
            self.pattern = currency + "{}"
        self.label = self.pattern.replace("{}", "").strip()
        if not self.label:
            raise ValueError("The currency needs a symbol or a name.")

    def __call__(self, amount) -> str:
        """An amount, or a letter standing for one: $1,200, $x."""
        if isinstance(amount, str):
            return self.pattern.replace("{}", amount)
        amount = F(amount)
        text = num(abs(amount)) if is_int(amount) else f"{float(round_to(abs(amount), 2)):,.2f}"
        return (MINUS if amount < 0 else "") + self.pattern.replace("{}", text)
