"""California PUR pound rule.

One output row stays one application. Its pounds are the sum of every active
ingredient weight (CDPR lbs_chm_used, or lbs_prd_used * prodchem_pct / 100).
The named active ingredient is the heaviest one; that name also sets the
chemical class. Adjuvant-only rows keep a blank ingredient and a blank amount.
Product weight is never used as the amount.

A known active ingredient with no weight keeps its name; only the amount is
blank. INERT INGREDIENTS is not an active ingredient.

Identical ingredient lines on the same application (same chemical code and the
same pounds) are counted once, so a repeated line cannot inflate the sum.
"""

INERT_NAMES = {"INERT INGREDIENTS", "INERT INGREDIENT", "INERT"}


def to_float(v):
    try:
        if v is None or v == "":
            return None
        return float(v)
    except (TypeError, ValueError):
        return None


def chem_code(v):
    n = to_float(v)
    if n is None:
        return None
    return int(n)


def is_inert_name(name):
    return (name or "").strip().upper() in INERT_NAMES


class ApplicationPounds:
    """Accumulate one application's active-ingredient lines."""

    def __init__(self):
        self._seen = None
        self.amount = 0.0
        self.ai = ""
        self.known = ""
        self.best_lbs = None
        self.n_ai = 0

    def _remember(self, key):
        if self._seen is None:
            self._seen = key
            return True
        if not isinstance(self._seen, set):
            if self._seen == key:
                return False
            self._seen = {self._seen, key}
            return True
        if key in self._seen:
            return False
        self._seen.add(key)
        return True

    def add(self, code, name, lbs):
        lbs = to_float(lbs)
        name = (name or "").strip()
        if is_inert_name(name):
            return False
        numeric = chem_code(code)
        if numeric is not None:
            if numeric <= 0:
                return False
            ident = numeric
        else:
            ident = str(code or name or "").strip().upper()
            if not ident or is_inert_name(ident):
                return False
        if name and not self.known:
            self.known = name
        if lbs is None:
            return False
        key = (ident, round(lbs, 9))
        if not self._remember(key):
            return False
        self.amount += lbs
        self.n_ai += 1
        if self.best_lbs is None or lbs > self.best_lbs:
            self.best_lbs = lbs
            self.ai = name or self.ai
        return True

    def result(self):
        if self.n_ai:
            return self.ai or self.known, self.amount
        if self.known:
            return self.known, None
        return "", None


def collapse_ai_rows(rows, key_fn, code_fn, name_fn, lbs_fn):
    """Group AI-grain rows by key_fn. Returns {key: (ai, amount, first_row)}."""
    groups = {}
    order = []
    for row in rows:
        key = key_fn(row)
        if not key:
            continue
        if key not in groups:
            groups[key] = [ApplicationPounds(), row]
            order.append(key)
        groups[key][0].add(code_fn(row), name_fn(row), lbs_fn(row))
    out = {}
    for key in order:
        acc, first = groups[key]
        ai, amount = acc.result()
        out[key] = (ai, amount, first)
    return out


def product_ai_pounds(lbs_prd, ingredients):
    """Sum product-grain AI pounds from PROD_CHEM percents.

    ingredients: iterable of (chem_code, chem_name, prodchem_pct).
    Duplicate identical (code, pct) lines count once.
    """
    acc = ApplicationPounds()
    lbs_prd = to_float(lbs_prd)
    seen_pct = set()
    for code, name, pct in ingredients:
        code_n = chem_code(code)
        pct_n = to_float(pct)
        if code_n is None or code_n <= 0 or is_inert_name(name):
            continue
        if pct_n is None or lbs_prd is None:
            acc.add(code_n, name, None)
            continue
        mark = (code_n, round(pct_n, 9))
        if mark in seen_pct:
            continue
        seen_pct.add(mark)
        acc.add(code_n, name, lbs_prd * pct_n / 100.0)
    return acc.result()
