# A formula function says how many arguments it takes

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9887
- **Implementation:** pending
- **Builds on:** `calculatedOnCreate` / `calculatedOnUpdate`; `checks: compare` with a formula over another record

## The problem

The specification shows formulas that call `round` and the date helpers, and says neither which functions a formula
may call nor how many arguments each takes. An evaluator that expects two arguments therefore accepts
`min(A, B, C)`, reads two of the three and stores a wrong number, and nobody is told.

## The proposed shape

No new key. `min` and `max` take any number of arguments; every other function has a fixed count, and a formula that
passes another count is refused when the application is generated.

```yaml
- { name: lowest, type: decimal, precision: 18, scale: 2, calculatedOnCreate: "min(A, B, C)" }
```

## Expected behaviour

- With `A = 1`, `B = 0.5` and `C = 3`, `lowest` is `0.50`, stored and in the live preview.
- `round(A, 2, 5)` or `abs(A, B)` fails the generation. The refusal names the entity, the field and the function.

## Edge rules

- `min` and `max` over one argument are that argument. With none they are refused.
- `round` without a second argument rounds to a whole number.
- A `compare` whose right-hand side is a formula over another record follows the same counts for the functions it
  may call.

## Alternatives

Refusing a third argument to `min` and `max`. The author's meaning is unambiguous, and nesting two calls says the same
thing less readably.

## Prior art / workarounds

`min(A, min(B, C))`.

## Specification text

**Anchor:** Calculated fields, after the first example (`net` and `days`).

A formula may call these functions:

| Function | Result |
| --- | --- |
| `round(x)`, `round(x, n)` | `x` rounded half-up to a whole number, or to `n` decimals |
| `abs(x)`, `ceil(x)`, `floor(x)` | the absolute value of `x`, `x` rounded up to a whole number, `x` rounded down to a whole number |
| `min(a, ...)`, `max(a, ...)` | the lowest or the highest of any number of arguments |
| `daysBetween(a, b)` | calendar days from `a` to `b` |
| `businessDaysBetween(a, b)` | the Monday to Friday dates from `a` to `b`, both included |
| `monthsBetween(a, b)` | whole calendar months from `a` to `b` |

> **Normative.**
> `min` and `max` MUST take every argument into account, in the stored value and in the live preview. A formula that
> calls a function with a number of arguments it does not take MUST be rejected when the application is generated,
> naming the entity, the field and the function.

## DSL index

No new row: `calculatedOnCreate` / `calculatedOnUpdate` are indexed already.
