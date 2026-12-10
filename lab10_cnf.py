import re


class FOLtoCNF:

    def __init__(self):
        self.skolem_count = 0
        self.var_count = 0

    def new_skolem(self, universal_vars):
        self.skolem_count += 1
        if not universal_vars:
            return f"C{self.skolem_count}"
        return f"f{self.skolem_count}({','.join(universal_vars)})"

    def new_var(self, base):
        self.var_count += 1
        return f"{base}{self.var_count}"

    def tokenize(self, s):
        s = s.replace("->", ">").replace("<->", "=")
        tokens = re.findall(r"[A-Za-z0-9_]+|[~&|>=\(\),!@]", s)
        return tokens

    def parse(self, tokens):
        self.tokens = tokens
        self.pos = 0
        return self.parse_iff()

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected=None):
        tok = self.peek()
        if expected and tok != expected:
            raise ValueError(f"Expected '{expected}', got '{tok}'")
        self.pos += 1
        return tok

    def parse_iff(self):
        left = self.parse_imp()
        while self.peek() == "=":
            self.consume("=")
            right = self.parse_imp()
            left = ("IFF", left, right)
        return left

    def parse_imp(self):
        left = self.parse_or()
        if self.peek() == ">":
            self.consume(">")
            right = self.parse_imp()
            return ("IMP", left, right)
        return left

    def parse_or(self):
        left = self.parse_and()
        while self.peek() == "|":
            self.consume("|")
            right = self.parse_and()
            left = ("OR", left, right)
        return left

    def parse_and(self):
        left = self.parse_unary()
        while self.peek() == "&":
            self.consume("&")
            right = self.parse_unary()
            left = ("AND", left, right)
        return left

    def parse_unary(self):
        tok = self.peek()
        if tok == "~":
            self.consume("~")
            return ("NOT", self.parse_unary())
        elif tok in ("!", "@"):
            q = "FORALL" if self.consume() == "!" else "EXISTS"
            var = self.consume()
            body = self.parse_unary()
            return (q, var, body)
        elif tok == "(":
            self.consume("(")
            expr = self.parse_iff()
            self.consume(")")
            return expr
        else:
            pred = self.consume()
            args = []
            if self.peek() == "(":
                self.consume("(")
                if self.peek() != ")":
                    args.append(self.consume())
                    while self.peek() == ",":
                        self.consume(",")
                        args.append(self.consume())
                self.consume(")")
            return ("PRED", pred, args)

    def eliminate_implications(self, node):
        op = node[0]
        if op == "PRED":
            return node
        if op == "NOT":
            return ("NOT", self.eliminate_implications(node[1]))
        if op in ("FORALL", "EXISTS"):
            return (op, node[1], self.eliminate_implications(node[2]))
        if op in ("AND", "OR"):
            return (
                op,
                self.eliminate_implications(node[1]),
                self.eliminate_implications(node[2]),
            )
        if op == "IMP":
            a = self.eliminate_implications(node[1])
            b = self.eliminate_implications(node[2])
            return ("OR", ("NOT", a), b)
        if op == "IFF":
            a = self.eliminate_implications(node[1])
            b = self.eliminate_implications(node[2])
            return ("AND", ("OR", ("NOT", a), b), ("OR", ("NOT", b), a))

    def move_not_inward(self, node):
        op = node[0]
        if op == "PRED":
            return node
        if op in ("AND", "OR"):
            return (
                op,
                self.move_not_inward(node[1]),
                self.move_not_inward(node[2]),
            )
        if op in ("FORALL", "EXISTS"):
            return (op, node[1], self.move_not_inward(node[2]))
        if op == "NOT":
            inner = node[1]
            iop = inner[0]
            if iop == "PRED":
                return node
            if iop == "NOT":
                return self.move_not_inward(inner[1])
            if iop == "AND":
                return (
                    "OR",
                    self.move_not_inward(("NOT", inner[1])),
                    self.move_not_inward(("NOT", inner[2])),
                )
            if iop == "OR":
                return (
                    "AND",
                    self.move_not_inward(("NOT", inner[1])),
                    self.move_not_inward(("NOT", inner[2])),
                )
            if iop == "FORALL":
                return (
                    "EXISTS",
                    inner[1],
                    self.move_not_inward(("NOT", inner[2])),
                )
            if iop == "EXISTS":
                return (
                    "FORALL",
                    inner[1],
                    self.move_not_inward(("NOT", inner[2])),
                )

    def standardize(self, node, env=None):
        if env is None:
            env = {}
        op = node[0]
        if op == "PRED":
            new_args = [env.get(arg, arg) for arg in node[2]]
            return ("PRED", node[1], new_args)
        if op == "NOT":
            return ("NOT", self.standardize(node[1], env))
        if op in ("AND", "OR"):
            return (
                op,
                self.standardize(node[1], env),
                self.standardize(node[2], env),
            )
        if op in ("FORALL", "EXISTS"):
            var = node[1]
            new_v = self.new_var(var)
            new_env = dict(env)
            new_env[var] = new_v
            return (op, new_v, self.standardize(node[2], new_env))

    def skolemize(self, node, univ_vars=None, skolem_map=None):
        if univ_vars is None:
            univ_vars = []
        if skolem_map is None:
            skolem_map = {}
        op = node[0]
        if op == "PRED":
            new_args = [skolem_map.get(arg, arg) for arg in node[2]]
            return ("PRED", node[1], new_args)
        if op == "NOT":
            return ("NOT", self.skolemize(node[1], univ_vars, skolem_map))
        if op in ("AND", "OR"):
            return (
                op,
                self.skolemize(node[1], univ_vars, skolem_map),
                self.skolemize(node[2], univ_vars, skolem_map),
            )
        if op == "FORALL":
            return self.skolemize(node[2], univ_vars + [node[1]], skolem_map)
        if op == "EXISTS":
            new_map = dict(skolem_map)
            new_map[node[1]] = self.new_skolem(univ_vars)
            return self.skolemize(node[2], univ_vars, new_map)

    def distribute_or(self, node):
        op = node[0]
        if op in ("PRED", "NOT"):
            return node
        if op == "AND":
            return (
                "AND",
                self.distribute_or(node[1]),
                self.distribute_or(node[2]),
            )
        if op == "OR":
            a = self.distribute_or(node[1])
            b = self.distribute_or(node[2])
            if a[0] == "AND":
                return (
                    "AND",
                    self.distribute_or(("OR", a[1], b)),
                    self.distribute_or(("OR", a[2], b)),
                )
            if b[0] == "AND":
                return (
                    "AND",
                    self.distribute_or(("OR", a, b[1])),
                    self.distribute_or(("OR", a, b[2])),
                )
            return ("OR", a, b)

    def to_string(self, node):
        op = node[0]
        if op == "PRED":
            return (
                f"{node[1]}({', '.join(node[2])})" if node[2] else node[1]
            )
        if op == "NOT":
            return f"~{self.to_string(node[1])}"
        if op == "OR":
            return f"{self.to_string(node[1])} | {self.to_string(node[2])}"
        if op == "AND":
            left = self.to_string(node[1])
            right = self.to_string(node[2])
            if node[1][0] == "OR":
                left = f"({left})"
            if node[2][0] == "OR":
                right = f"({right})"
            return f"{left} & {right}"

    def convert(self, formula):
        ast = self.parse(self.tokenize(formula))
        ast = self.eliminate_implications(ast)
        ast = self.move_not_inward(ast)
        ast = self.standardize(ast)
        ast = self.skolemize(ast)
        ast = self.distribute_or(ast)
        return self.to_string(ast)


if __name__ == "__main__":
    print("FOL to CNF Converter")
    print("Syntax guide:")
    print(
        "  !x  = ForAll x      |  @x  = Exists x\n"
        "  ~   = NOT           |  &   = AND\n"
        "  |   = OR            |  ->  = IMPLIES\n"
        "  <-> = IFF (Biconditional)\n"
    )

    stmt = input("\nEnter FOL statement: ")
    converter = FOLtoCNF()
    try:
        cnf = converter.convert(stmt)
        print("\nCNF Output:", cnf)
    except Exception as e:
        print("Error parsing formula:", e)
