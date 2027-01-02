"""English and Russian cardinal numbers from zero through one million."""

_EN_SMALL = (
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
    "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
    "sixteen", "seventeen", "eighteen", "nineteen",
)
_EN_TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
_RU_SMALL = (
    "ноль", "один", "два", "три", "четыре", "пять", "шесть", "семь", "восемь",
    "девять", "десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать",
    "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать",
)
_RU_TENS = ("", "", "двадцать", "тридцать", "сорок", "пятьдесят", "шестьдесят",
            "семьдесят", "восемьдесят", "девяносто")
_RU_HUNDREDS = ("", "сто", "двести", "триста", "четыреста", "пятьсот", "шестьсот",
                "семьсот", "восемьсот", "девятьсот")


def _group(n, ru, feminine=False):
    """Spell a nonzero group of up to three digits."""
    hundreds, rest = divmod(n, 100)
    parts = []
    if hundreds:
        parts.append(_RU_HUNDREDS[hundreds] if ru else _EN_SMALL[hundreds] + " hundred")
    if rest >= 20:
        tens, rest = divmod(rest, 10)
        if not ru:
            parts.append(_EN_TENS[tens] + ("-" + _EN_SMALL[rest] if rest else ""))
            return " ".join(parts)
        parts.append(_RU_TENS[tens])
    if rest:
        if ru and feminine and rest in (1, 2):
            parts.append("одна" if rest == 1 else "две")
        else:
            parts.append((_RU_SMALL if ru else _EN_SMALL)[rest])
    return " ".join(parts)


def _thousand(n):
    if 11 <= n % 100 <= 14:
        return "тысяч"
    if n % 10 == 1:
        return "тысяча"
    if 2 <= n % 10 <= 4:
        return "тысячи"
    return "тысяч"


def words(n, ru=False):
    """Return a lowercase standalone cardinal, with no punctuation except English hyphens."""
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if not 0 <= n <= 1_000_000:
        raise ValueError("n must be between 0 and 1,000,000 inclusive")
    if n == 0:
        return _RU_SMALL[0] if ru else _EN_SMALL[0]
    if n == 1_000_000:
        return "один миллион" if ru else "one million"
    thousands, units = divmod(n, 1000)
    parts = []
    if thousands:
        parts.append(_group(thousands, ru, feminine=True))
        parts.append(_thousand(thousands) if ru else "thousand")
    if units:
        parts.append(_group(units, ru))
    return " ".join(parts)


if __name__ == "__main__":
    cases = (
        (0, "zero", "ноль"),
        (1, "one", "один"),
        (2, "two", "два"),
        (11, "eleven", "одиннадцать"),
        (15, "fifteen", "пятнадцать"),
        (19, "nineteen", "девятнадцать"),
        (20, "twenty", "двадцать"),
        (21, "twenty-one", "двадцать один"),
        (42, "forty-two", "сорок два"),
        (80, "eighty", "восемьдесят"),
        (100, "one hundred", "сто"),
        (101, "one hundred one", "сто один"),
        (212, "two hundred twelve", "двести двенадцать"),
        (421, "four hundred twenty-one", "четыреста двадцать один"),
        (1000, "one thousand", "одна тысяча"),
        (1001, "one thousand one", "одна тысяча один"),
        (2002, "two thousand two", "две тысячи два"),
        (4000, "four thousand", "четыре тысячи"),
        (5000, "five thousand", "пять тысяч"),
        (11000, "eleven thousand", "одиннадцать тысяч"),
        (12000, "twelve thousand", "двенадцать тысяч"),
        (14000, "fourteen thousand", "четырнадцать тысяч"),
        (21001, "twenty-one thousand one", "двадцать одна тысяча один"),
        (22022, "twenty-two thousand twenty-two", "двадцать две тысячи двадцать два"),
        (100000, "one hundred thousand", "сто тысяч"),
        (101101, "one hundred one thousand one hundred one", "сто одна тысяча сто один"),
        (111000, "one hundred eleven thousand", "сто одиннадцать тысяч"),
        (112000, "one hundred twelve thousand", "сто двенадцать тысяч"),
        (114004, "one hundred fourteen thousand four", "сто четырнадцать тысяч четыре"),
        (122222, "one hundred twenty-two thousand two hundred twenty-two",
         "сто двадцать две тысячи двести двадцать два"),
        (999999, "nine hundred ninety-nine thousand nine hundred ninety-nine",
         "девятьсот девяносто девять тысяч девятьсот девяносто девять"),
        (1000000, "one million", "один миллион"),
    )
    for number, en, ru_text in cases:
        assert words(number) == en, (number, words(number))
        assert words(number, ru=True) == ru_text, (number, words(number, True))
    for value, error in ((-1, ValueError), (1000001, ValueError), (True, TypeError),
                         (1.0, TypeError), ("42", TypeError)):
        try:
            words(value)
        except error:
            continue
        raise AssertionError(value)
    print(f"Passed {len(cases)} bilingual examples and 5 invalid-input tests.")
