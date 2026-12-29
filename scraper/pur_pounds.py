"""California PUR pound rule.

One output row stays one application. Its pounds are the sum of every active
ingredient weight (CDPR lbs_chm_used, or lbs_prd_used * prodchem_pct / 100).
The named active ingredient is the heaviest one; that name also sets the
chemical class. Adjuvant-only rows keep a blank ingredient and a blank amount.
Product weight is never used as the amount.

Identical ingredient lines on the same application (same chemical code and the
same pounds) are counted once, so a repeated line cannot inflate the sum.
"""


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


class ApplicationPounds:
    """Accumulate one application's active-ingredient lines."""

    def __init__(self):
        self._seen = set()
        self.amount = 0.0
        self.ai = ""
        self.best_lbs = None
        self.n_ai = 0

    def add(self, code, name, lbs):
        lbs = to_float(lbs)
        name = (name or "").strip()
        numeric = chem_code(code)
        if numeric is not None:
            if numeric <= 0 or lbs is None:
                return False
            ident = numeric
        else:
            ident = str(code or name or "").strip().upper()
            if not ident or lbs is None:
                return False
        key = (ident, round(lbs, 9))
        if key in self._seen:
            return False
        self._seen.add(key)
        self.amount += lbs
        self.n_ai += 1
        if self.best_lbs is None or lbs > self.best_lbs:
            self.best_lbs = lbs
            self.ai = name
        return True

    def result(self):
        if self.n_ai == 0:
            return "", None
        return self.ai, self.amount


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
    if lbs_prd is None:
        return "", None
    seen_pct = set()
    for code, name, pct in ingredients:
        code_n = chem_code(code)
        pct_n = to_float(pct)
        if code_n is None or code_n <= 0 or pct_n is None:
            continue
        mark = (code_n, round(pct_n, 9))
        if mark in seen_pct:
            continue
        seen_pct.add(mark)
        acc.add(code_n, name, lbs_prd * pct_n / 100.0)
    return acc.result()
