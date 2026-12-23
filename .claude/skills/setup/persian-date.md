# Persian date in Notion

Add this formula to the Expenses database with `notion-update-data-source`. It uses the same method as `scripts/periods.py`, and gives text such as `1405-10-02`.

```sql
ADD COLUMN "Persian date" FORMULA('if(empty(prop("Date")), "", lets(gy, toNumber(formatDate(prop("Date"), "YYYY")), gm, toNumber(formatDate(prop("Date"), "M")), gd, toNumber(formatDate(prop("Date"), "D")), g, if(gm > 2, gy + 1, gy), n, 355666 + 365 * gy + floor((g + 3) / 4) - floor((g + 99) / 100) + floor((g + 399) / 400) + gd + at([0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334], gm - 1), a, mod(n, 12053), b, mod(a, 1461), x, if(b > 365, floor((b - 1) / 365), 0), d, if(b > 365, mod(b - 1, 365), b), jy, 33 * floor(n / 12053) + 4 * floor(a / 1461) + x - 1595, jm, if(d < 186, 1 + floor(d / 31), 7 + floor((d - 186) / 30)), jd, if(d < 186, 1 + mod(d, 31), 1 + mod(d - 186, 30)), format(jy) + "-" + if(jm < 10, "0", "") + format(jm) + "-" + if(jd < 10, "0", "") + format(jd)))')
```
