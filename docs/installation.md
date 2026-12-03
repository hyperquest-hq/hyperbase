# Installation

Hyperbase requires Python >=3.10.

## Install with pip

```bash
pip install hyperbase
```

## Install with uv

[uv](https://docs.astral.sh/uv/) is a fast Python package manager. To add hyperbase to your project:

```bash
uv add hyperbase
```

Or to install it in a standalone environment:

```bash
uv pip install hyperbase
```

## Install from source

Clone the repository and install:

```bash
git clone https://github.com/hyperbase/hyperbase.git
cd hyperbase
pip install .
```

Or using uv:

```bash
git clone https://github.com/hyperbase/hyperbase.git
cd hyperbase
uv sync
```

To run the tests from the project root:

```bash
pytest
```

Or using uv:

```bash
uv run pytest
```

## Parsing text

Hyperbase is the foundation for working with Semantic Hypergraphs: it does not parse natural language itself. Parsing text into hyperedges is done by a separate package, hyperparser, which depends on hyperbase. Its edge records (`EdgeRecord`, one per sentence) can be turned into hyperedges with `hedge()`, or loaded from an edge-records `.jsonl` file with `load_edges()`.

Reading text out of sources such as PDF files, web pages and Wikipedia articles is likewise the job of a separate package, hyperreaders.
