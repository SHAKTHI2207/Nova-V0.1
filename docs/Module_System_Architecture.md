# Nova Module System Architecture

Status: Design document for the module manager and adapter layer.

Nova modules expose capabilities. Backend libraries are implementation details.

## Core Rule

Users should import outcomes, not backend packages.

Prefer:

```nova
go analytics
go dataframe
go dashboard
go ai
go ml
```

Avoid exposing backend package names as primary Nova modules:

```nova
go pandas
go sklearn
go torch
go transformers
```

## Module Loading Flow

```text
go analytics
  -> Module Manager
  -> Module Registry
  -> Adapter Resolver
  -> Dependency Validator
  -> Initializer
  -> Nova API Surface
```

## Module Lifecycle

Every module should follow the same lifecycle:

1. Discover module request.
2. Resolve module manifest.
3. Validate dependencies.
4. Select adapter.
5. Initialize adapter.
6. Expose Nova API.
7. Execute calls.
8. Convert results to Nova values.
9. Convert failures to Nova diagnostics.
10. Run certification checks.

## Module Manifest

A future module manifest should describe:

- module name
- capability category
- public Nova API
- backend adapter options
- dependency requirements
- version
- documentation entry point
- certification level

Example:

```text
name: analytics
category: business-data
api:
  - csv(path)
  - analyze(data)
  - summarize(data)
adapters:
  - pandas
  - polars
certification: level-2
```

## Adapter Contract

Adapters translate between Nova APIs and backend implementations.

Future adapter responsibilities:

- validate backend availability
- initialize backend resources
- expose Nova-callable functions
- convert Nova values to backend values
- convert backend values to Nova values
- convert backend errors to Nova diagnostics
- report backend capabilities

## Sprint 1 Implementation

The current foundation is implemented under `compiler/modules/`:

- `module.py` defines `NovaModule` and lifecycle state.
- `registry.py` defines `ModuleRegistry`.
- `adapter_manager.py` defines `AdapterManager`.
- `dependency.py` defines `DependencyValidator`.
- `manager.py` defines `ModuleManager`.
- `adapter.py` defines the current `ModuleAdapter` shell.

The implementation intentionally does not add dataframe, analytics, dashboard, AI, or ML behavior yet.

## Stable API Example

Nova code:

```nova
go dataframe
sales = csv("sales.csv")
say rows(sales)
```

Backend option A:

```text
DataFrame Adapter -> pandas
```

Backend option B:

```text
DataFrame Adapter -> Polars
```

Nova user-facing code stays the same.

## Flagship Modules

Initial flagship modules should be few and excellent:

- `analytics`
- `dataframe`
- `dashboard`
- `ai`
- `ml`

Do not expand to dozens of modules until the lifecycle, adapter contract, and certification checks are stable.
