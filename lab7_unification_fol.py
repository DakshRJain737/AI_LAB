def is_variable(x):
    return isinstance(x, str) and len(x) == 1 and x.islower()

def occur_check(var, x, theta):
    if var == x:
        return True
    elif is_variable(x) and x in theta:
        return occur_check(var, theta[x], theta)
    elif isinstance(x, list):
        return any(occur_check(var, arg, theta) for arg in x[1:])
    return False

def substitute(x, theta):
    if is_variable(x) and x in theta:
        return substitute(theta[x], theta)
    elif isinstance(x, list):
        return [x[0]] + [substitute(arg, theta) for arg in x[1:]]
    return x

def unify_var(var, x, theta):
    if var in theta:
        return unification(theta[var], x, theta)
    elif is_variable(x) and x in theta:
        return unification(var, theta[x], theta)
    elif occur_check(var, x, theta):
        return "Failure"
    else:
        theta[var] = x
        return theta

def unification(x, y, theta=None):
    if theta is None:
        theta = {}
    if theta == "Failure":
        return "Failure"

    if x == y:
        return theta

    if is_variable(x):
        return unify_var(x, y, theta)

    if is_variable(y):
        return unify_var(y, x, theta)

    if isinstance(x, list) and isinstance(y, list):
        if x[0] != y[0] or len(x) != len(y):
            return "Failure"
        
        for xi, yi in zip(x[1:], y[1:]):
            theta = unification(substitute(xi, theta), substitute(yi, theta), theta)
            if theta == "Failure":
                return "Failure"
        return theta

    return "Failure"

print("Enter expressions in Python list format: ['Predicate', 'arg1', 'arg2']")
print("Example for Knows(x, y): ['Knows', 'x', 'y']\n")

expr1 = eval(input("Enter first expression: "))
expr2 = eval(input("Enter second expression: "))

result = unification(expr1, expr2)

if result == "Failure":
    print("Output: Not Unifiable")
else:
    final_subs = {k: substitute(v, result) for k, v in result.items()}
    print("Output: Unifiable | Substitution (θ):", final_subs)
