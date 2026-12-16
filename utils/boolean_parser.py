"""Safe parser for Boolean expressions typed by the user.

Accepted notation:
  variables : single letters (A, B, C ...), up to 6 different ones
  constants : 0 and 1
  AND       : &   *   .   AND
  OR        : |   +   OR
  NOT       : ~   !   NOT   or a trailing prime: A'  or  (A+B)'
  XOR       : ^   XOR
Only these characters are allowed, so no arbitrary code can be executed.
"""
import itertools
import re

from sympy import Symbol, sympify
from sympy.logic.boolalg import Boolean

MAX_VARS = 6
KEYWORDS = {"AND": "&", "OR": "|", "NOT": "~", "XOR": "^"}


def _expand_primes(text):
    """Turn trailing primes into ~ :  A' -> ~A  and  (A+B)' -> ~(A+B)."""
    while re.search(r"[A-Za-z]'", text):                      # A' , A'' ...
        text = re.sub(r"([A-Za-z])'", r"~\1", text)
    if "'" not in text:
        return text
    out, stack, match, negate = [], [], {}, set()
    for ch in text:
        if ch == "(":
            stack.append(len(out))
            out.append(ch)
        elif ch == ")":
            if not stack:
                raise ValueError("Brackets do not match.")
            match[len(out)] = stack.pop()
            out.append(ch)
        elif ch == "'" and out and out[-1] == ")":
            negate ^= {match[len(out) - 1]}                   # toggles for A'' style double primes
        elif ch == "'":
            raise ValueError("A prime (') must come right after a variable or a closing bracket.")
        else:
            out.append(ch)
    if stack:
        raise ValueError("Brackets do not match.")
    return "".join(("~" if i in negate else "") + tok for i, tok in enumerate(out))


def parse_expression(text):
    """Return (sympy_expression, [variables]) or raise ValueError."""
    if not text or not text.strip():
        raise ValueError("Please enter a Boolean expression.")
    if len(text) > 200:
        raise ValueError("Expression is too long (max 200 characters).")

    cleaned = _expand_primes(text)
    cleaned = cleaned.replace("*", "&").replace("\u00b7", "&").replace(".", "&")
    cleaned = cleaned.replace("+", "|").replace("!", "~")

    def replace_word(match):
        word = match.group(0)
        if word.upper() in KEYWORDS:
            return f" {KEYWORDS[word.upper()]} "
        if len(word) == 1:
            return word
        raise ValueError(
            f"Unknown word '{word}'. Variables are single letters, so write A & B (or A*B) "
            "instead of AB, and use AND / OR / NOT / XOR for operators."
        )

    cleaned = re.sub(r"[A-Za-z]+", replace_word, cleaned)

    for number in re.findall(r"\d+", cleaned):
        if number not in ("0", "1"):
            raise ValueError(f"Only the constants 0 and 1 are allowed, not '{number}'.")
    leftover = re.sub(r"[A-Za-z01&|~^() ]", "", cleaned)
    if leftover:
        raise ValueError(f"Unsupported characters: {sorted(set(leftover))}")

    names = sorted(set(re.findall(r"[A-Za-z]", cleaned)))
    if not names:
        raise ValueError("The expression needs at least one variable (A, B, C...).")
    if len(names) > MAX_VARS:
        raise ValueError(f"Use at most {MAX_VARS} different variables.")

    # constants: standalone 1 / 0 become True / False (names were collected before this step)
    cleaned = re.sub(r"(?<![A-Za-z0-9])1(?![A-Za-z0-9])", " True ", cleaned)
    cleaned = re.sub(r"(?<![A-Za-z0-9])0(?![A-Za-z0-9])", " False ", cleaned)

    symbols = {n: Symbol(n) for n in names}
    try:
        expr = sympify(cleaned, locals=symbols, convert_xor=False)
    except Exception:
        raise ValueError("Could not understand the expression. Check brackets and operators.")
    if not isinstance(expr, Boolean):
        raise ValueError("That is not a valid Boolean expression.")
    return expr, [symbols[n] for n in names]


def truth_table(expr, variables):
    """List of (input_tuple, output_int) rows; first variable is the MSB."""
    rows = []
    for combo in itertools.product([0, 1], repeat=len(variables)):
        assignment = {v: bool(b) for v, b in zip(variables, combo)}
        rows.append((combo, int(bool(expr.subs(assignment)))))
    return rows


def minterms_of(expr, variables):
    """Row numbers (0-based) where the output is 1."""
    return [i for i, (_, out) in enumerate(truth_table(expr, variables)) if out]


def to_gate_string(expr):
    """Convert a sympy expression to the word form used by the gate drawer."""
    s = str(expr)
    return s.replace("&", " and ").replace("|", " or ").replace("~", " not ").replace("^", " xor ")
