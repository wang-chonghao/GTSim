"""Shared, backend-independent validation and stable topological ordering."""
from math import isfinite
from gtsim_tilelang import ELEMENT_BITS


SCHEMA = "gtsim.region.v1"
BITS = {
    "float16": 16,
    "bfloat16": 16,
    "float32": 32,
    "float64": 64,
    "custom[tfloat32]": 32,
    "float8_e4m3": 8,
    "float4_e2m1fn": 4,
    "int32": 32,
    "int8": 8,
    "uint8": 8,
}
BITS.update(ELEMENT_BITS)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, allowed, required=()):
    require(isinstance(obj, dict), "expected an object")
    require(not obj.keys() - set(allowed), f"unknown fields: {obj.keys() - set(allowed)}")
    require(set(required) <= obj.keys(), f"missing fields: {set(required) - obj.keys()}")


def integer(value, name, minimum=0):
    require(type(value) is int and value >= minimum, f"{name}: expected integer >= {minimum}")
    return value


def number(value, name, minimum=0):
    require(
        type(value) in (int, float) and isfinite(value) and value >= minimum,
        f"{name}: expected finite number >= {minimum}",
    )
    return value


def label(value):
    require(isinstance(value, str) and bool(value.strip()), "expected a nonempty name/source")
    return value


def ordered_graph(items, dependencies):
    """Topological order with stable input order; reject duplicate/unknown edges."""
    positions = {name: i for i, name in enumerate(items)}
    indegree, children = {}, {name: [] for name in items}
    for name in items:
        deps = dependencies[name]
        require(len(deps) == len(set(deps)), f"duplicate dependency on {name}")
        require(all(dep in positions for dep in deps), f"unknown predecessor of {name}")
        indegree[name] = len(deps)
        for parent in deps:
            children[parent].append(name)
    ready = [name for name in items if not indegree[name]]
    done = []
    while ready:
        done.extend(ready)
        following = []
        for parent in ready:
            for child in children[parent]:
                indegree[child] -= 1
                if not indegree[child]:
                    following.append(child)
        ready = sorted(following, key=positions.__getitem__)
    require(len(done) == len(items), "dependency cycle")
    return done
