# Nova Engineering Principles

Status: Platform-phase engineering manifesto.

Nova is not trying to become a larger Python syntax. Nova is a readable language, a persistent runtime workspace, and a modular ecosystem with stable Nova APIs over replaceable backend implementations.

These principles exist to keep the project simple as it grows.

## 1. The Compiler Remains Independent

The compiler must not depend on the runtime workspace.

The compiler accepts Nova source and produces validated output. The runtime may call the compiler, but the compiler should not know about workspace history, slash commands, dashboards, adapters, or package registries.

## 2. The Runtime Does Not Know Backend Details

The runtime coordinates user experience.

It should not care whether generated code uses C, LLVM, bytecode, or another backend. Backend details belong behind compiler and adapter interfaces.

## 3. The Core Language Stays Small

The language should remain the grammar of thought.

The core keyword set should grow slowly and intentionally. Nova should prefer modules and runtime capabilities over adding more syntax.

## 4. Every Library Is a Module

Libraries enter Nova through module contracts.

The module system should define how a capability is loaded, validated, initialized, exposed, tested, and documented.

## 5. Every Module Follows the Same Lifecycle

Module lifecycle:

```text
request
  -> resolve
  -> validate
  -> initialize
  -> expose Nova API
  -> execute
  -> report diagnostics
```

No flagship module should bypass this lifecycle.

## 6. Python Is an Implementation Detail

Nova can leverage Python libraries, but Nova programs should expose Nova concepts.

Prefer:

```nova
go analytics
sales = csv("sales.csv")
dashboard(sales)
```

Avoid designing public Nova APIs around backend package names such as pandas, sklearn, torch, or transformers.

## 7. Nova APIs Stay Stable When Backends Change

The same Nova code should survive backend changes.

For example, `go dataframe` may use pandas today and Polars later, but Nova users should keep using the same Nova-facing API.

## 8. Developer Experience Comes Before Feature Count

Nova should optimize for clarity, diagnostics, discoverability, and smooth workflows before adding more features.

A small module that is excellent is better than many modules that are fragile.

## 9. Performance Is Measured

Performance claims require measurements.

Benchmarks should be added when performance matters, and optimizations should be justified by data.

## 10. Every Feature Must Be Testable

If a feature cannot be tested, it is not stable.

Every compiler stage, runtime command, adapter contract, and module lifecycle step should have a test path.

## 11. Simplicity Beats Cleverness

Nova should choose boring architecture when boring architecture is enough.

The question before adding anything:

```text
Does this reduce complexity, or does it only add capability?
```

## 12. Users Think in Outcomes

Nova modules should map to outcomes and domains, not implementation libraries.

Good module names:

- `analytics`
- `dataframe`
- `dashboard`
- `ai`
- `ml`
- `vision`
- `business`

Weak module names:

- `pandas`
- `sklearn`
- `torch`
- `transformers`

The user should think in work they want to accomplish, not in backend packages.

