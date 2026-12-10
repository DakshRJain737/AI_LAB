import itertools
import re


def check_entailment(kb, query):
    all_text = " ".join(kb) + " " + query
    tokens = set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", all_text))
    keywords = {"and", "or", "not", "True", "False"}
    symbols = sorted(list(tokens - keywords))

    truth_assignments = itertools.product([True, False], repeat=len(symbols))

    for assignment in truth_assignments:
        env = dict(zip(symbols, assignment))

        kb_is_true = all(eval(rule, {}, env) for rule in kb)

        if kb_is_true:
            query_is_true = eval(query, {}, env)
            if not query_is_true:
                return "Not Entailed"

    return "Entailed"


def run_from_input():
    n = int(input("Enter number of statements in Knowledge Base (KB): "))
    kb = []
    print(
        "Enter KB rules using Python operators ('and', 'or', 'not') and '(not A or B)' for 'If A then B':"
    )
    for i in range(n):
        rule = input(f"Rule {i+1}: ")
        kb.append(rule)

    query = input("Enter the Query (P?): ")
    result = check_entailment(kb, query)
    print("\nOutput:", result)


if __name__ == "__main__":
    run_from_input()
