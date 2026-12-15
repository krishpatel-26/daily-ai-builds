# Numeric delta calculations

The `numeric_delta` endpoint uses Python Decimal on two plain numerical values. It returns `difference = new - old` and `percentage_change = (new-old)/old×100` where the old value is nonzero.

For example, values 10 and 12 produce difference 2 and percentage change 20. Old value zero yields no percentage change.

Strings with units (such as '500 mm') are not interpreted as numbers. This limitation prevents silently converting or comparing incompatible units. Currency, tolerances, measurement uncertainty and rounding rules need a distinct validated layer.
