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
- Nova-native error reporting quality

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
6. Module manager loads registered modules through the shared lifecycle.
7. Dependency validation reports missing dependencies before module initialization.
8. Adapter manager tracks registered adapters by module capability name.
9. Incomplete assignments report a formatted syntax error with an example.
10. Undefined variables report a formatted semantic error.
11. Missing modules report a formatted module error with available modules.
12. NovaBook cells return structured error results instead of tracebacks.
