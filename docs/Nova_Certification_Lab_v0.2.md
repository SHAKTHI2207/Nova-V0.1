# Nova Certification Lab (NCL)

The Nova Certification Lab is a structured test plan for validating the Nova runtime experience, module system, and future adapter ecosystem.

## Levels

### Level 1 - Compiler
- syntax correctness
- parser robustness
- semantic validation
- C generation stability

### Level 2 - Runtime
- persistent variable state
- expression evaluation
- slash command handling
- error reporting quality

### Level 3 - Python Adapters
- module loading
- dependency validation
- result conversion
- exception mapping to Nova-native errors

### Level 4 - AI & Analytics
- large dataset handling
- model invocation stability
- concurrency and resource behavior

### Level 5 - Enterprise
- documentation quality
- module contract consistency
- integration reliability
- workload performance and observability

## Initial Certification Checks

1. Runtime state persists between inputs.
2. Variables can be referenced directly after assignment.
3. Module registry exposes a consistent module surface.
4. Slash commands work inside the workspace runtime.
5. The runtime can be extended through adapter-based modules without changing the core compiler.
