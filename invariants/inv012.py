"""INV-012: exact, pure transfers of one commodity between distinct accounts."""


def transfer(balances, origin, destination, quantity):
    """Return a new tuple; account indexes refer to a fixed, disjoint ledger."""
    if type(balances) is not tuple or any(type(x) is not int for x in balances):
        raise TypeError("balances must be a tuple of plain integers")
    if any(type(x) is not int for x in (origin, destination, quantity)):
        raise TypeError("indexes and quantity must be plain integers")
    if any(x < 0 for x in balances) or quantity < 0:
        raise ValueError("negative balance or quantity")
    if not (0 <= origin < len(balances) and 0 <= destination < len(balances)):
        raise ValueError("account outside ledger")
    if origin == destination or quantity > balances[origin]:
        raise ValueError("aliased accounts or insufficient stock")
    result = list(balances)
    result[origin] -= quantity
    result[destination] += quantity
    return tuple(result)
