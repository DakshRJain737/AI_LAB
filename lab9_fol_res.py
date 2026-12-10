import re


class Expr:
    def __init__(self, op, left=None, right=None):
        self.op = op
        self.left = left
        self.right = right


def tokenize(s):
    tokens = re.findall(r'<->|->|~|\^|v|\(|\)|[A-Za-z0-9_]+', s)
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected=None):
        tok = self.peek()
        if expected and tok != expected:
            raise ValueError(f"Expected '{expected}', got '{tok}'")
        self.pos += 1
        return tok

    def parse(self):
        return self.parse_iff()

    def parse_iff(self):
        left = self.parse_imp()
        while self.peek() == '<->':
            self.consume('<->')
            right = self.parse_imp()
            left = Expr('<->', left, right)
        return left

    def parse_imp(self):
        left = self.parse_or()
        if self.peek() == '->':
            self.consume('->')
            right = self.parse_imp()
            return Expr('->', left, right)
        return left

    def parse_or(self):
        left = self.parse_and()
        while self.peek() == 'v':
            self.consume('v')
            right = self.parse_and()
            left = Expr('v', left, right)
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.peek() == '^':
            self.consume('^')
            right = self.parse_not()
            left = Expr('^', left, right)
        return left

    def parse_not(self):
        if self.peek() == '~':
            self.consume('~')
            return Expr('~', self.parse_not())
        if self.peek() == '(':
            self.consume('(')
            expr = self.parse_iff()
            self.consume(')')
            return expr
        return Expr('VAR', self.consume())


def eliminate_implications(e):
    if e.op == 'VAR':
        return e
    if e.op == '~':
        return Expr('~', eliminate_implications(e.left))
    left = eliminate_implications(e.left)
    right = eliminate_implications(e.right)
    if e.op == '->':
        return Expr('v', Expr('~', left), right)
    if e.op == '<->':
        imp1 = Expr('v', Expr('~', left), right)
        imp2 = Expr('v', Expr('~', right), left)
        return Expr('^', imp1, imp2)
    return Expr(e.op, left, right)


def push_negations(e):
    if e.op == 'VAR':
        return e
    if e.op == '~':
        sub = e.left
        if sub.op == 'VAR':
            return e
        if sub.op == '~':
            return push_negations(sub.left)
        if sub.op == '^':
            return push_negations(Expr('v', Expr('~', sub.left), Expr('~', sub.right)))
        if sub.op == 'v':
            return push_negations(Expr('^', Expr('~', sub.left), Expr('~', sub.right)))
    return Expr(e.op, push_negations(e.left), push_negations(e.right))


def distribute_or(e):
    if e.op in ('VAR', '~'):
        return e
    left = distribute_or(e.left)
    right = distribute_or(e.right)
    if e.op == '^':
        return Expr('^', left, right)
    if e.op == 'v':
        if left.op == '^':
            return Expr('^', distribute_or(Expr('v', left.left, right)),
                             distribute_or(Expr('v', left.right, right)))
        if right.op == '^':
            return Expr('^', distribute_or(Expr('v', left, right.left)),
                             distribute_or(Expr('v', left, right.right)))
        return Expr('v', left, right)


def extract_clauses(e):
    if e.op == '^':
        return extract_clauses(e.left) + extract_clauses(e.right)

    def get_literals(node):
        if node.op == 'VAR':
            return {node.left}
        if node.op == '~':
            return {'~' + node.left.left}
        if node.op == 'v':
            return get_literals(node.left) | get_literals(node.right)

    lits = get_literals(e)
    for lit in lits:
        neg = lit[1:] if lit.startswith('~') else '~' + lit
        if neg in lits:
            return []
    return [frozenset(lits)]


def to_cnf(formula_str):
    tree = Parser(tokenize(formula_str)).parse()
    tree = eliminate_implications(tree)
    tree = push_negations(tree)
    tree = distribute_or(tree)
    return extract_clauses(tree)


def negate_literal(lit):
    return lit[1:] if lit.startswith('~') else '~' + lit


def resolve(c1, c2):
    resolvents = []
    for lit in c1:
        neg = negate_literal(lit)
        if neg in c2:
            resolvents.append(frozenset((c1 - {lit}) | (c2 - {neg})))
    return resolvents


def pl_resolution(kb_clauses, query_str):
    negated_query_clauses = to_cnf(f"~({query_str})")
    clauses = set(kb_clauses) | set(negated_query_clauses)

    new = set()
    while True:
        clause_list = list(clauses)
        n = len(clause_list)
        for i in range(n):
            for j in range(i + 1, n):
                for res in resolve(clause_list[i], clause_list[j]):
                    if len(res) == 0:
                        return True
                    new.add(res)
        if new.issubset(clauses):
            return False
        clauses.update(new)


if __name__ == "__main__":
    print("Operators: ~ (NOT), ^ (AND), v (OR), -> (IMPLIES), <-> (IFF)\n")

    n = int(input("Enter number of KB statements: "))
    kb = []
    for i in range(n):
        stmt = input(f"Statement {i + 1}: ")
        kb.extend(to_cnf(stmt))

    query = input("\nEnter query formula to prove: ").strip()
    result = pl_resolution(kb, query)
    print(f"\nResult: The query '{query}' is {result}.")
