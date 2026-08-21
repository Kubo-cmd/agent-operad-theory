# Agent Operad Theory

Mathematics of composition patterns for multi-agent systems.

## Overview

Operads formalize how operations compose in trees and networks. While category theory handles sequential composition, operads handle multi-input composition - perfect for modeling how agents coordinate.

## Core Concepts

### Operations
An operation has `n` inputs and `1` output. For example:
- `merge(a, b)` - binary operation (arity 2)
- `vote(a, b, c)` - ternary operation (arity 3)

### Composition
Operations compose by plugging outputs into inputs:
```
merge(process(a), process(b))
```

### Symmetric Operads
Inputs can be permuted - `merge(a, b)` and `merge(b, a)` are related by symmetry.

### Operad Algebras
Concrete implementations of abstract operations. An algebra over an operad provides actual functions for each operation.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from agent_operad_theory import AgentOperad, OperadAlgebra

# Create agent operad
operad = AgentOperad()

# Define operations
sense = operad.create_operation("sense", 0)  # No inputs
process = operad.create_operation("process", 1)
merge = operad.create_operation("merge", 2)

# Compose operations
pipeline = operad.compose(merge, [
    operad.compose(process, [sense]),
    operad.compose(process, [sense])
])

# Create algebra (concrete implementation)
algebra = OperadAlgebra(operad)
algebra.implement("sense", lambda: 42)
algebra.implement("process", lambda x: x * 2)
algebra.implement("merge", lambda x, y: x + y)

# Evaluate
result = algebra.evaluate(pipeline)  # 42*2 + 42*2 = 168
```

## Multi-Agent Coordination

```python
# Voting operad
voting = AgentOperad()
vote = voting.create_operation("majority_vote", 3)

# Permute inputs (symmetric operad)
permutations = voting.permute_inputs(vote, [2, 0, 1])

# Build consensus protocol
consensus = voting.compose(vote, [
    voting.compose(process, [sense]),
    voting.compose(process, [sense]),
    voting.compose(process, [sense])
])
```

## Testing

```bash
python3 -m pytest test_operad_theory.py -v
```

All 36 tests pass.

## Mathematical Foundation

Operads were introduced by May (1972) in algebraic topology. Key properties:

1. **Composition**: Operations compose associatively
2. **Identity**: Identity operation `id(x) = x`
3. **Symmetry**: Inputs can be permuted (symmetric operads)
4. **Substitution**: Can substitute operations into operations

## Why Operads for Agents?

1. **Multi-input composition**: Agents coordinate via multi-argument operations
2. **Hierarchical structure**: Teams compose into larger teams
3. **Symmetry**: Order doesn't matter for many coordination patterns
4. **Abstraction**: Separate composition patterns from implementations
5. **Formal verification**: Mathematical properties ensure correctness

## Comparison with Category Theory

| Aspect | Category Theory | Operad Theory |
|--------|----------------|---------------|
| Composition | Sequential (binary) | Tree-structured (n-ary) |
| Focus | Morphisms between objects | Operations with inputs |
| Symmetry | Limited | Built-in |
| Use case | State transitions | Coordination patterns |

## Files

- `agent_operad_theory.py` - Core implementation
- `test_operad_theory.py` - Comprehensive test suite
- `README.md` - This file
- `LICENSE` - MIT license
- `pyproject.toml` - Package configuration
- `requirements.txt` - Dependencies
- `.gitignore` - Git ignore rules

## License

MIT

## Agent Math Series

Part of a 12-repo series applying advanced mathematics to agent systems:

- [agent-category-theory](https://github.com/Kubo-cmd/agent-category-theory) - Composition algebra
- [agent-lie-groups](https://github.com/Kubo-cmd/agent-lie-groups) - Continuous symmetry
- [agent-knot-theory](https://github.com/Kubo-cmd/agent-knot-theory) - Entanglement invariants
- [agent-tqft](https://github.com/Kubo-cmd/agent-tqft) - Topological QFT
- [agent-operad-theory](https://github.com/Kubo-cmd/agent-operad-theory) - Multi-input composition
- [agent-homotopy-type-theory](https://github.com/Kubo-cmd/agent-homotopy-type-theory) - Identity types
- [agent-topos-theory](https://github.com/Kubo-cmd/agent-topos-theory) - Logic and geometry
- [agent-sheaf-theory](https://github.com/Kubo-cmd/agent-sheaf-theory) - Local-to-global data
- [agent-representation-theory](https://github.com/Kubo-cmd/agent-representation-theory) - Symmetry representations
- [agent-information-geometry](https://github.com/Kubo-cmd/agent-information-geometry) - Fisher information
- [agent-wasserstein-geometry](https://github.com/Kubo-cmd/agent-wasserstein-geometry) - Optimal transport
- [agent-memory-topology](https://github.com/Kubo-cmd/agent-memory-topology) - Persistent homology

