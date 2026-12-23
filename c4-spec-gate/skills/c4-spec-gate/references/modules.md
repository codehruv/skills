# Module boundaries

Split the code well before you split it across servers. A module boundary is cheap to move. A network boundary isn't. Simon Brown makes this case in [Modular monoliths](https://static.simonbrown.je/modular-monoliths.pdf).

## Choose the components

- Group code by what the business does (Loans, Members), not by technical layer (controllers, repositories). A change should usually stay inside one component.
- Each component owns its data. Others ask through its interface and never read its tables.
- Keep the interface small. If callers need ten functions to do one job, the boundary is in the wrong place.
- Arrows go one way. If two components need each other, they may be one component, or a third is hiding between them.

Test a boundary with a question: could someone replace the inside of this component without telling its callers?

## Write the interface

For each arrow between components, write the operation, what goes in, what comes out and how it fails:

```text
Returns desk -> Loans
CloseLoan(ReturnBook) -> LoanReceipt | AlreadyClosed | UnknownLoan
```

Name the specific operation. "Uses Loans" allows everything, so it enforces nothing.

## Make a tool enforce it

A rule that lives only in a diagram lasts until the first deadline.

| Language | How to stop code reaching past the interface |
|---|---|
| Rust | Private modules, `pub(crate)`, or a crate per component |
| Java, Kotlin | Package-private types, Java modules, Spring Modulith or ArchUnit |
| C# | `internal` with a project per component |
| Go | `internal/` packages |
| TypeScript | Package `exports`, with dependency-cruiser or an ESLint import rule |
| Python | import-linter contracts |

Run it in CI, then add a deliberate violation once to see it fail. For old code, record today's violations as a baseline, block new ones and pay the rest down.

These tools check imports. They don't see one component reading another's table, so give each its own database schema or user where that matters.

## When to split into services

Split when a component needs its own release schedule, scaling, security boundary or team, and that need is real today. The arrow then becomes a network call that can be slow, fail or repeat, and it needs a contract.
