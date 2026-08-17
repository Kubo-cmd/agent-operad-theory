#!/usr/bin/env python3
"""
Agent Operad Theory — Mathematics of composition patterns.

Operads formalize abstract composition: how operations combine in trees and networks.
While categories handle sequential composition, operads handle multi-input composition.

Key concepts:
- Operations with multiple inputs and one output
- Composition via substitution (plugging operations into inputs)
- Symmetric operads: inputs can be permuted
- Algebras over operads: concrete implementations

For agents:
- Operations = agent behaviors/actions
- Composition = coordinated multi-agent actions
- Operad algebras = concrete agent implementations
"""

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
from itertools import permutations


@dataclass
class Operation:
    """
    An operation in an operad: n inputs, 1 output.
    
    Represents an abstract composition pattern.
    """
    name: str
    arity: int  # Number of inputs
    description: str = ""
    
    def __repr__(self) -> str:
        return f"Op({self.name}, arity={self.arity})"
    
    def __hash__(self) -> int:
        return hash((self.name, self.arity))
    
    def __eq__(self, other) -> bool:
        return self.name == other.name and self.arity == other.arity


class Operad:
    """
    An operad: collection of operations with composition rules.
    
    An operad O consists of:
    - Sets O(n) of n-ary operations for each n ≥ 0
    - Composition: if f ∈ O(n) and g₁,...,gₙ ∈ O(k), then f∘(g₁,...,gₙ) ∈ O(k)
    - Identity: id ∈ O(1) such that id∘f = f
    """
    
    def __init__(self, name: str):
        self.name = name
        self.operations: Dict[int, Set[Operation]] = {}  # arity -> operations
        self.compositions: Dict[Tuple, Operation] = {}  # (op, *inputs) -> result
    
    def add_operation(self, operation: Operation):
        """Add an operation to the operad."""
        arity = operation.arity
        if arity not in self.operations:
            self.operations[arity] = set()
        self.operations[arity].add(operation)
    
    def get_operations(self, arity: int) -> Set[Operation]:
        """Get all operations of given arity."""
        return self.operations.get(arity, set())
    
    def compose(
        self,
        outer: Operation,
        inner_ops: List[Operation]
    ) -> Operation:
        """
        Compose operations: plug inner operations into outer's inputs.
        
        If outer has arity n and each inner op has arity k,
        result has arity n*k.
        """
        if len(inner_ops) != outer.arity:
            raise ValueError(
                f"Outer operation has arity {outer.arity}, "
                f"but got {len(inner_ops)} inner operations"
            )
        
        # Calculate result arity
        result_arity = sum(op.arity for op in inner_ops)
        
        # Create composed operation name
        inner_names = "+".join(op.name for op in inner_ops)
        composed_name = f"{outer.name}∘({inner_names})"
        
        result = Operation(
            name=composed_name,
            arity=result_arity,
            description=f"Composition of {outer.name} with [{inner_names}]"
        )
        
        # Store composition
        self.compositions[(outer, *inner_ops)] = result
        
        return result
    
    def identity(self) -> Operation:
        """Get the identity operation (arity 1)."""
        id_op = Operation("id", 1, "Identity operation")
        self.add_operation(id_op)
        return id_op
    
    def __repr__(self) -> str:
        total_ops = sum(len(ops) for ops in self.operations.values())
        return f"Operad({self.name}, {total_ops} operations)"


class SymmetricOperad(Operad):
    """
    A symmetric operad: inputs can be permuted.
    
    Adds action of symmetric group S_n on O(n).
    """
    
    def permute_inputs(
        self,
        operation: Operation,
        permutation: List[int]
    ) -> Operation:
        """
        Permute the inputs of an operation.
        
        For operation with arity n, permutation is a rearrangement of [0,...,n-1].
        """
        if len(permutation) != operation.arity:
            raise ValueError(
                f"Permutation length {len(permutation)} doesn't match "
                f"operation arity {operation.arity}"
            )
        
        if sorted(permutation) != list(range(operation.arity)):
            raise ValueError(f"Invalid permutation: {permutation}")
        
        perm_name = f"{operation.name}_σ{''.join(map(str, permutation))}"
        return Operation(
            name=perm_name,
            arity=operation.arity,
            description=f"Permuted {operation.name} by {permutation}"
        )
    
    def all_permutations(self, operation: Operation) -> List[Operation]:
        """Get all permutations of an operation's inputs."""
        n = operation.arity
        perms = []
        for perm in permutations(range(n)):
            perms.append(self.permute_inputs(operation, list(perm)))
        return perms


class AgentOperad(SymmetricOperad):
    """
    Operad for agent behaviors and coordination.
    
    Operations represent agent actions:
    - Arity 0: sensors (no inputs, produce observations)
    - Arity 1: transformers (one input, one output)
    - Arity 2+: coordinators (multiple inputs, one output)
    """
    
    def __init__(self, name: str = "AgentOperad"):
        super().__init__(name)
        self._setup_basic_operations()
    
    def _setup_basic_operations(self):
        """Setup basic agent operations."""
        # Sensors (arity 0)
        self.add_operation(Operation("sense", 0, "Sense environment"))
        
        # Transformers (arity 1)
        self.add_operation(Operation("process", 1, "Process information"))
        self.add_operation(Operation("decide", 1, "Make decision"))
        self.add_operation(Operation("act", 1, "Execute action"))
        
        # Coordinators (arity 2+)
        self.add_operation(Operation("merge", 2, "Merge two inputs"))
        self.add_operation(Operation("vote", 3, "Majority vote"))
        self.add_operation(Operation("consensus", 4, "Reach consensus"))
    
    def create_sensor(self, name: str) -> Operation:
        """Create a custom sensor operation."""
        op = Operation(name, 0, f"Sensor: {name}")
        self.add_operation(op)
        return op
    
    def create_transformer(self, name: str) -> Operation:
        """Create a custom transformer operation."""
        op = Operation(name, 1, f"Transformer: {name}")
        self.add_operation(op)
        return op
    
    def create_coordinator(self, name: str, arity: int) -> Operation:
        """Create a custom coordinator operation."""
        op = Operation(name, arity, f"Coordinator: {name}")
        self.add_operation(op)
        return op
    
    def build_agent_pipeline(
        self,
        sensors: List[Operation],
        transformer: Operation,
        coordinator: Operation
    ) -> Operation:
        """
        Build a complete agent pipeline.
        
        Sensors (arity 0) → Transformer (arity 1) → Coordinator (arity n)
        """
        # Apply transformer to each sensor
        transformed = []
        for sensor in sensors:
            if sensor.arity != 0:
                raise ValueError(f"Sensor {sensor.name} must have arity 0")
            transformed.append(self.compose(transformer, [sensor]))
        
        # Combine with coordinator
        if coordinator.arity != len(transformed):
            raise ValueError(
                f"Coordinator expects {coordinator.arity} inputs, "
                f"got {len(transformed)}"
            )
        
        return self.compose(coordinator, transformed)


class OperadAlgebra:
    """
    An algebra over an operad: concrete implementation.
    
    Maps abstract operations to concrete functions.
    """
    
    def __init__(self, operad: Operad, carrier: Any):
        self.operad = operad
        self.carrier = carrier  # The set/type being operated on
        self.interpretations: Dict[Operation, Callable] = {}
    
    def interpret(self, operation: Operation, implementation: Callable):
        """Provide concrete implementation for an operation."""
        if operation not in self.operad.operations.get(operation.arity, set()):
            raise ValueError(f"Operation {operation} not in operad")
        
        self.interpretations[operation] = implementation
    
    def evaluate(self, operation: Operation, *inputs) -> Any:
        """Evaluate an operation on concrete inputs."""
        if operation not in self.interpretations:
            raise ValueError(f"No interpretation for {operation}")
        
        return self.interpretations[operation](*inputs)
    
    def evaluate_composition(
        self,
        outer: Operation,
        inner_ops: List[Operation],
        *inputs
    ) -> Any:
        """Evaluate a composed operation."""
        # First evaluate all inner operations
        inner_results = []
        idx = 0
        for inner_op in inner_ops:
            # Extract inputs for this inner operation
            op_inputs = inputs[idx:idx + inner_op.arity]
            idx += inner_op.arity
            inner_results.append(self.evaluate(inner_op, *op_inputs))
        
        # Then evaluate outer operation on inner results
        return self.evaluate(outer, *inner_results)


def main():
    """Demonstrate operad theory for agents."""
    print("=" * 70)
    print("Agent Operad Theory — Mathematics of Composition")
    print("=" * 70)
    print()
    
    # Create agent operad
    agent_op = AgentOperad("MultiAgentCoordination")
    
    print("Basic operations:")
    for arity in sorted(agent_op.operations.keys()):
        ops = agent_op.operations[arity]
        print(f"  Arity {arity}: {', '.join(op.name for op in ops)}")
    print()
    
    # Create custom operations
    temp_sensor = agent_op.create_sensor("temperature_sensor")
    humidity_sensor = agent_op.create_sensor("humidity_sensor")
    normalize = agent_op.create_transformer("normalize")
    weighted_avg = agent_op.create_coordinator("weighted_average", 2)
    
    print("Custom operations:")
    print(f"  {temp_sensor}")
    print(f"  {humidity_sensor}")
    print(f"  {normalize}")
    print(f"  {weighted_avg}")
    print()
    
    # Composition
    print("Composition examples:")
    
    # Simple composition
    processed_temp = agent_op.compose(normalize, [temp_sensor])
    print(f"  normalize∘(temperature_sensor) = {processed_temp}")
    
    # Complex composition
    merged = agent_op.compose(weighted_avg, [processed_temp, normalize])
    print(f"  weighted_average∘(processed_temp, normalize) = {merged}")
    print()
    
    # Build complete pipeline
    print("Building agent pipeline:")
    pipeline = agent_op.build_agent_pipeline(
        sensors=[temp_sensor, humidity_sensor],
        transformer=normalize,
        coordinator=weighted_avg
    )
    print(f"  Pipeline: {pipeline}")
    print(f"  Arity: {pipeline.arity} (takes {pipeline.arity} inputs)")
    print()
    
    # Symmetric operad: permutations
    print("Symmetric operad (input permutations):")
    vote_op = Operation("vote", 3, "Majority vote")
    agent_op.add_operation(vote_op)
    
    perms = agent_op.all_permutations(vote_op)
    print(f"  vote has {len(perms)} permutations")
    for i, perm in enumerate(perms[:3]):  # Show first 3
        print(f"    {perm.name}")
    print(f"    ... and {len(perms) - 3} more")
    print()
    
    # Operad algebra: concrete implementation
    print("Operad algebra (concrete implementation):")
    
    # Define algebra over real numbers
    real_algebra = OperadAlgebra(agent_op, float)
    
    # Implement operations
    real_algebra.interpret(temp_sensor, lambda: 25.0)
    real_algebra.interpret(humidity_sensor, lambda: 60.0)
    real_algebra.interpret(normalize, lambda x: x / 100.0)
    real_algebra.interpret(weighted_avg, lambda x, y: 0.7 * x + 0.3 * y)
    
    # Evaluate
    temp_val = real_algebra.evaluate(temp_sensor)
    print(f"  temperature_sensor() = {temp_val}")
    
    norm_val = real_algebra.evaluate(normalize, temp_val)
    print(f"  normalize({temp_val}) = {norm_val}")
    
    # Evaluate composition
    composed_val = real_algebra.evaluate_composition(
        weighted_avg,
        [normalize, normalize],
        25.0, 60.0
    )
    print(f"  weighted_avg∘(normalize, normalize)(25.0, 60.0) = {composed_val}")
    print()
    
    print("=" * 70)
    print("Operad theory provides:")
    print("  • Formal composition patterns (not just sequential)")
    print("  • Multi-input operations (coordination)")
    print("  • Symmetric composition (permutation invariance)")
    print("  • Abstract/concrete separation (operad vs algebra)")
    print("  • Reusable composition templates")
    print("=" * 70)


if __name__ == "__main__":
    main()
