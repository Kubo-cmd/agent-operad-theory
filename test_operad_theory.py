"""Tests for Agent Operad Theory."""

import pytest
from agent_operad_theory import (
    Operation,
    Operad,
    SymmetricOperad,
    AgentOperad,
    OperadAlgebra,
)


# =============================================================================
# Operation Tests
# =============================================================================

class TestOperation:
    def test_create_operation(self):
        op = Operation("add", 2, "Addition")
        assert op.name == "add"
        assert op.arity == 2
        assert op.description == "Addition"

    def test_operation_repr(self):
        op = Operation("multiply", 2)
        assert "multiply" in repr(op)
        assert "arity=2" in repr(op)

    def test_operation_equality(self):
        op1 = Operation("add", 2)
        op2 = Operation("add", 2)
        op3 = Operation("add", 3)
        assert op1 == op2
        assert op1 != op3

    def test_operation_hash(self):
        op1 = Operation("add", 2)
        op2 = Operation("add", 2)
        assert hash(op1) == hash(op2)
        # Can use in sets/dicts
        ops = {op1, op2}
        assert len(ops) == 1


# =============================================================================
# Operad Tests
# =============================================================================

class TestOperad:
    def test_create_operad(self):
        op = Operad("TestOperad")
        assert op.name == "TestOperad"
        assert len(op.operations) == 0

    def test_add_operation(self):
        op = Operad("TestOperad")
        add = Operation("add", 2)
        op.add_operation(add)
        assert 2 in op.operations
        assert add in op.operations[2]

    def test_get_operations(self):
        op = Operad("TestOperad")
        add = Operation("add", 2)
        sub = Operation("sub", 2)
        op.add_operation(add)
        op.add_operation(sub)
        ops = op.get_operations(2)
        assert add in ops
        assert sub in ops

    def test_get_operations_empty(self):
        op = Operad("TestOperad")
        ops = op.get_operations(5)
        assert len(ops) == 0

    def test_compose_operations(self):
        op = Operad("TestOperad")
        f = Operation("f", 2)
        g = Operation("g", 1)
        h = Operation("h", 1)
        op.add_operation(f)
        op.add_operation(g)
        op.add_operation(h)

        composed = op.compose(f, [g, h])
        assert composed.arity == 2  # 1 + 1
        assert "f" in composed.name
        assert "g" in composed.name
        assert "h" in composed.name

    def test_compose_wrong_arity(self):
        op = Operad("TestOperad")
        f = Operation("f", 2)
        g = Operation("g", 1)
        op.add_operation(f)
        op.add_operation(g)

        with pytest.raises(ValueError, match="arity 2"):
            op.compose(f, [g])  # Need 2 inner ops

    def test_identity(self):
        op = Operad("TestOperad")
        id_op = op.identity()
        assert id_op.arity == 1
        assert id_op.name == "id"
        assert id_op in op.operations[1]

    def test_operad_repr(self):
        op = Operad("TestOperad")
        op.add_operation(Operation("f", 1))
        op.add_operation(Operation("g", 2))
        repr_str = repr(op)
        assert "TestOperad" in repr_str
        assert "2 operations" in repr_str


# =============================================================================
# SymmetricOperad Tests
# =============================================================================

class TestSymmetricOperad:
    def test_permute_inputs(self):
        sop = SymmetricOperad("TestSym")
        op = Operation("f", 3)
        sop.add_operation(op)

        permuted = sop.permute_inputs(op, [2, 0, 1])
        assert permuted.arity == 3
        assert "σ" in permuted.name

    def test_permute_wrong_length(self):
        sop = SymmetricOperad("TestSym")
        op = Operation("f", 3)
        sop.add_operation(op)

        with pytest.raises(ValueError, match="length"):
            sop.permute_inputs(op, [0, 1])

    def test_permute_invalid_permutation(self):
        sop = SymmetricOperad("TestSym")
        op = Operation("f", 3)
        sop.add_operation(op)

        with pytest.raises(ValueError, match="Invalid permutation"):
            sop.permute_inputs(op, [0, 0, 1])

    def test_all_permutations(self):
        sop = SymmetricOperad("TestSym")
        op = Operation("f", 3)
        sop.add_operation(op)

        perms = sop.all_permutations(op)
        assert len(perms) == 6  # 3! = 6
        # All should have arity 3
        for p in perms:
            assert p.arity == 3


# =============================================================================
# AgentOperad Tests
# =============================================================================

class TestAgentOperad:
    def test_create_agent_operad(self):
        aop = AgentOperad()
        assert aop.name == "AgentOperad"
        # Should have basic operations
        assert 0 in aop.operations  # sensors
        assert 1 in aop.operations  # transformers
        assert 2 in aop.operations  # coordinators

    def test_basic_operations_exist(self):
        aop = AgentOperad()
        # Check some basic operations exist
        all_ops = set()
        for arity_ops in aop.operations.values():
            all_ops.update(op.name for op in arity_ops)
        assert "sense" in all_ops
        assert "process" in all_ops
        assert "merge" in all_ops

    def test_create_sensor(self):
        aop = AgentOperad()
        sensor = aop.create_sensor("temp")
        assert sensor.arity == 0
        assert sensor.name == "temp"
        assert sensor in aop.operations[0]

    def test_create_transformer(self):
        aop = AgentOperad()
        trans = aop.create_transformer("normalize")
        assert trans.arity == 1
        assert trans.name == "normalize"
        assert trans in aop.operations[1]

    def test_create_coordinator(self):
        aop = AgentOperad()
        coord = aop.create_coordinator("vote", 3)
        assert coord.arity == 3
        assert coord.name == "vote"
        assert coord in aop.operations[3]

    def test_build_agent_pipeline(self):
        aop = AgentOperad()
        s1 = aop.create_sensor("s1")
        s2 = aop.create_sensor("s2")
        trans = aop.create_transformer("t")
        coord = aop.create_coordinator("c", 2)

        pipeline = aop.build_agent_pipeline([s1, s2], trans, coord)
        assert pipeline.arity == 0  # Sensors have arity 0

    def test_build_pipeline_wrong_sensor_arity(self):
        aop = AgentOperad()
        s1 = aop.create_sensor("s1")
        bad_op = Operation("bad", 1)  # Not a sensor
        trans = aop.create_transformer("t")
        coord = aop.create_coordinator("c", 2)

        with pytest.raises(ValueError, match="arity 0"):
            aop.build_agent_pipeline([s1, bad_op], trans, coord)

    def test_build_pipeline_wrong_coordinator_arity(self):
        aop = AgentOperad()
        s1 = aop.create_sensor("s1")
        s2 = aop.create_sensor("s2")
        trans = aop.create_transformer("t")
        coord = aop.create_coordinator("c", 3)  # Expects 3 inputs

        with pytest.raises(ValueError, match="expects 3"):
            aop.build_agent_pipeline([s1, s2], trans, coord)


# =============================================================================
# OperadAlgebra Tests
# =============================================================================

class TestOperadAlgebra:
    def test_create_algebra(self):
        op = Operad("TestOperad")
        alg = OperadAlgebra(op, float)
        assert alg.operad == op
        assert alg.carrier == float

    def test_interpret_operation(self):
        op = Operad("TestOperad")
        add = Operation("add", 2)
        op.add_operation(add)

        alg = OperadAlgebra(op, float)
        alg.interpret(add, lambda x, y: x + y)
        assert add in alg.interpretations

    def test_interpret_nonexistent_operation(self):
        op = Operad("TestOperad")
        alg = OperadAlgebra(op, float)
        add = Operation("add", 2)

        with pytest.raises(ValueError, match="not in operad"):
            alg.interpret(add, lambda x, y: x + y)

    def test_evaluate_operation(self):
        op = Operad("TestOperad")
        add = Operation("add", 2)
        op.add_operation(add)

        alg = OperadAlgebra(op, float)
        alg.interpret(add, lambda x, y: x + y)

        result = alg.evaluate(add, 3.0, 4.0)
        assert result == 7.0

    def test_evaluate_uninterpreted(self):
        op = Operad("TestOperad")
        add = Operation("add", 2)
        op.add_operation(add)

        alg = OperadAlgebra(op, float)

        with pytest.raises(ValueError, match="No interpretation"):
            alg.evaluate(add, 3.0, 4.0)

    def test_evaluate_composition(self):
        op = Operad("TestOperad")
        f = Operation("f", 2)
        g = Operation("g", 1)
        h = Operation("h", 1)
        op.add_operation(f)
        op.add_operation(g)
        op.add_operation(h)

        alg = OperadAlgebra(op, float)
        alg.interpret(f, lambda x, y: x * y)
        alg.interpret(g, lambda x: x + 1)
        alg.interpret(h, lambda x: x * 2)

        # f(g(a), h(b)) = (a+1) * (b*2)
        result = alg.evaluate_composition(f, [g, h], 3.0, 4.0)
        assert result == (3.0 + 1) * (4.0 * 2)

    def test_algebra_with_list_carrier(self):
        op = Operad("TestOperad")
        concat = Operation("concat", 2)
        op.add_operation(concat)

        alg = OperadAlgebra(op, list)
        alg.interpret(concat, lambda x, y: x + y)

        result = alg.evaluate(concat, [1, 2], [3, 4])
        assert result == [1, 2, 3, 4]


# =============================================================================
# Integration Tests
# =============================================================================

class TestIntegration:
    def test_full_agent_workflow(self):
        """Test complete agent workflow with operad."""
        aop = AgentOperad("Workflow")

        # Create operations
        temp = aop.create_sensor("temp")
        humidity = aop.create_sensor("humidity")
        normalize = aop.create_transformer("normalize")
        average = aop.create_coordinator("average", 2)

        # Build pipeline
        pipeline = aop.build_agent_pipeline(
            [temp, humidity],
            normalize,
            average
        )

        # Create algebra
        alg = OperadAlgebra(aop, float)
        alg.interpret(temp, lambda: 20.0)
        alg.interpret(humidity, lambda: 80.0)
        alg.interpret(normalize, lambda x: x / 100.0)
        alg.interpret(average, lambda x, y: (x + y) / 2)

        # Evaluate
        t_val = alg.evaluate(temp)
        h_val = alg.evaluate(humidity)
        t_norm = alg.evaluate(normalize, t_val)
        h_norm = alg.evaluate(normalize, h_val)
        avg = alg.evaluate(average, t_norm, h_norm)

        assert t_val == 20.0
        assert h_val == 80.0
        assert t_norm == 0.2
        assert h_norm == 0.8
        assert avg == 0.5

    def test_multi_level_composition(self):
        """Test composing multiple levels."""
        op = Operad("MultiLevel")

        f = Operation("f", 2)
        g = Operation("g", 2)
        h = Operation("h", 1)
        k = Operation("k", 1)

        op.add_operation(f)
        op.add_operation(g)
        op.add_operation(h)
        op.add_operation(k)

        # Compose h and k
        hk = op.compose(h, [k])
        assert hk.arity == 1

        # Compose f with g and hk
        fg_hk = op.compose(f, [g, hk])
        assert fg_hk.arity == 3  # 2 + 1

    def test_symmetric_coordination(self):
        """Test symmetric operad for coordination."""
        aop = AgentOperad("SymCoord")

        vote = aop.create_coordinator("vote", 3)
        perms = aop.all_permutations(vote)

        # Should have 3! = 6 permutations
        assert len(perms) == 6

        # All should have arity 3
        for p in perms:
            assert p.arity == 3

    def test_operad_with_identity(self):
        """Test operad with identity operation."""
        op = Operad("WithIdentity")
        id_op = op.identity()

        f = Operation("f", 2)
        op.add_operation(f)

        # Compose identity with f
        id_f = op.compose(id_op, [f])
        assert id_f.arity == 2

    def test_nested_composition(self):
        """Test deeply nested composition."""
        op = Operad("Nested")

        f = Operation("f", 2)
        g = Operation("g", 1)
        h = Operation("h", 1)

        op.add_operation(f)
        op.add_operation(g)
        op.add_operation(h)

        # Build: f(g(h(x)), h(y))
        gh = op.compose(g, [h])
        hh = op.compose(h, [h])
        result = op.compose(f, [gh, hh])

        assert result.arity == 2  # 1 + 1
