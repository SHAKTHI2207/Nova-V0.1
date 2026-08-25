# Nova Foundation Modules v0.3

Status: Product design for the first Nova platform modules.

These modules define Nova's ecosystem identity. They should be designed as Nova products, not thin wrappers around Python packages.

## Foundation Rule

Nova users import capabilities, not backend libraries.

Prefer:

```nova
go analytics
go dataframe
go dashboard
go ai
go ml
```

Avoid:

```nova
go pandas
go sklearn
go torch
go transformers
```

The implementation may use Python libraries internally, but Nova APIs should stay stable if the backend changes.

## Shared Runtime Flow

```text
Nova Runtime
  -> Module Manager
  -> Adapter Manager
  -> Python Adapter
  -> Nova Object
  -> User Program
```

Every module follows the same lifecycle:

```text
load
  -> dependency check
  -> adapter selection
  -> initialize
  -> Nova object exposure
  -> execute
  -> cleanup
```

The current Sprint 1 implementation provides the foundation:

- `NovaModule`
- `ModuleManager`
- `AdapterManager`
- `DependencyValidator`
- `ModuleRegistry`

## Module 1 - analytics

Purpose:

- business intelligence
- marketing analysis
- sales analysis
- finance metrics
- operations reporting
- KPIs
- forecasting

Nova:

```nova
go analytics
sales = csv("sales.csv")
summary = analyze(sales)
dashboard(summary)
```

Internal backend candidates:

- pandas
- NumPy
- SciPy
- Polars

Nova API candidates:

- `analyze()`
- `summary()`
- `describe()`
- `correlation()`
- `forecast()`
- `segment()`
- `group()`
- `pivot()`
- `trend()`
- `outliers()`
- `report()`
- `kpi()`
- `clean()`

## Module 2 - dataframe

Purpose:

Universal table engine.

Nova:

```nova
go dataframe
sales = csv("sales.csv")
sales.head()
sales.filter()
sales.select()
sales.sort()
sales.export()
```

Nova object:

```text
NovaDataFrame
```

Backend candidates:

- pandas
- Polars
- future Nova-native table engine

Method candidates:

- `rows()`
- `columns()`
- `head()`
- `tail()`
- `select()`
- `filter()`
- `join()`
- `merge()`
- `group()`
- `sort()`
- `describe()`
- `export()`

## Module 3 - dashboard

Purpose:

Visual analytics.

Nova:

```nova
go dashboard
dashboard(sales)
```

Expected output:

- KPIs
- charts
- filters
- tables

Backend candidates:

- Plotly
- Dash
- Streamlit

Nova API candidates:

- `dashboard()`
- `line()`
- `bar()`
- `pie()`
- `scatter()`
- `heatmap()`
- `map()`
- `show()`
- `export()`

## Module 4 - ai

Purpose:

LLM and intelligent workflow interface.

Nova:

```nova
go ai
assistant = chat()
reply = assistant.ask("Summarize")
```

Backend candidates:

- local LLM
- OpenAI SDK
- Anthropic SDK
- Hugging Face Transformers

Nova API candidates:

- `chat()`
- `complete()`
- `summarize()`
- `translate()`
- `rewrite()`
- `extract()`
- `classify()`
- `embed()`
- `rag()`
- `tool()`

## Module 5 - ml

Purpose:

Machine learning workflows.

Nova:

```nova
go ml
model = regression()
model.train(data)
prediction = model.predict(test)
```

Backend candidates:

- scikit-learn
- PyTorch
- TensorFlow

Nova API candidates:

- `regression()`
- `classification()`
- `cluster()`
- `train()`
- `predict()`
- `evaluate()`
- `save()`
- `load()`

## Sprint Order

### Sprint 1 - Module Foundation

Status: implemented foundation.

Includes:

- `ModuleManager`
- `AdapterManager`
- `NovaModule`
- `DependencyValidator`
- `ModuleRegistry`
- lifecycle tests

### Sprint 2 - dataframe

Planned:

- `NovaDataFrame`
- pandas adapter
- stable Nova table API
- tests for 20-30 table operations

### Sprint 3 - analytics

Planned:

- statistical summaries
- KPIs
- forecasting helpers
- reporting helpers

### Sprint 4 - dashboard

Planned:

- Plotly adapter
- auto-dashboard generation
- export support

### Sprint 5 - ai

Planned:

- provider abstraction
- chat interface
- embeddings
- tool calling
- local model support

### Sprint 6 - ml

Planned:

- model abstraction
- training pipeline
- prediction pipeline
- save/load

## Product Boundary

These modules must return Nova objects, not raw backend objects.

Examples:

- `csv()` returns `NovaDataFrame`, not a pandas DataFrame.
- `chat()` returns `NovaAssistant`, not a provider SDK object.
- `regression()` returns `NovaModel`, not a scikit-learn object.

This keeps Nova programs stable as backend implementations evolve.
