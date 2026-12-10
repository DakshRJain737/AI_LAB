import re


def parse_predicate(term):
    match = re.match(r"(\w+)\((\w+)\)", term.strip())
    if match:
        return match.group(1), match.group(2)
    raise ValueError(
        f"Invalid format: '{term}'. Use format Predicate(x) or Predicate(Name)"
    )


def substitute(term, var, constant):
    pred, arg = parse_predicate(term)
    return f"{pred}({constant})" if arg == var else term


def forward_chaining(rules, initial_facts, query):
    print("\n" + "=" * 50)
    print("STEP-BY-STEP FORWARD CHAINING")
    print("=" * 50)

    kb = set(initial_facts)
    print(f"Initial KB Facts: {sorted(list(kb))}")

    constants = {parse_predicate(f)[1] for f in kb}
    iteration = 1

    while True:
        new_facts_added = False
        print(f"\n--- Iteration {iteration} ---")

        for premises, conclusion in rules:
            for const in constants:
                grounded_premises = [
                    substitute(p, "x", const) for p in premises
                ]
                grounded_conclusion = substitute(conclusion, "x", const)

                if all(p in kb for p in grounded_premises):
                    if grounded_conclusion not in kb:
                        kb.add(grounded_conclusion)
                        new_facts_added = True
                        print(
                            f"[Rule Fired] {' ^ '.join(grounded_premises)} => {grounded_conclusion}"
                        )
                        print(f"   -> Added '{grounded_conclusion}' to KB")

                        if grounded_conclusion == query:
                            print(
                                f"\n[Match Found] Conclusion '{grounded_conclusion}' matches Query '{query}'!"
                            )
                            return True

        if not new_facts_added:
            print("No new facts could be added in this pass.")
            break
        iteration += 1

    return query in kb


def backward_chaining(rules, kb, goal, depth=0):
    indent = "  " * depth
    print(f"{indent}Checking Goal: {goal}")

    if goal in kb:
        print(f"{indent}  -> '{goal}' is a known fact in KB. (Return True)")
        return True

    goal_pred, goal_const = parse_predicate(goal)

    for premises, conclusion in rules:
        conc_pred, conc_var = parse_predicate(conclusion)

        if conc_pred == goal_pred:
            grounded_premises = [
                substitute(p, conc_var, goal_const) for p in premises
            ]
            print(
                f"{indent}  -> Found matching rule: {' ^ '.join(grounded_premises)} => {goal}"
            )

            all_true = True
            for premise in grounded_premises:
                if not backward_chaining(rules, kb, premise, depth + 2):
                    print(
                        f"{indent}  -> Premise '{premise}' failed. Trying next rule..."
                    )
                    all_true = False
                    break

            if all_true:
                print(
                    f"{indent}  -> All premises for '{goal}' are True! (Return True)"
                )
                return True

    print(f"{indent}  -> Cannot prove '{goal}'. (Return False)")
    return False


if __name__ == "__main__":
    print("=== FIRST-ORDER LOGIC INFERENCE ENGINE ===")
    print("Note: Use 'x' as the variable in rules (e.g., Infection(x))\n")

    num_rules = int(input("Enter number of rules: "))
    rules = []
    print("Format for rules -> Premises separated by '&', then '=> Conclusion'")
    print("Example: Fever(x) & Cough(x) => Flu(x)\n")

    for i in range(num_rules):
        rule_str = input(f"Enter Rule {i+1}: ")
        lhs, rhs = rule_str.split("=>")
        premises = [p.strip() for p in lhs.split("&")]
        conclusion = rhs.strip()
        rules.append((premises, conclusion))

    num_facts = int(input("\nEnter number of known facts: "))
    facts = []
    print("Example: Infection(Ravi)\n")
    for i in range(num_facts):
        fact = input(f"Enter Fact {i+1}: ").strip()
        facts.append(fact)

    query = input("\nEnter Query to prove (e.g., Flu(Ravi)): ").strip()

    fc_result = forward_chaining(rules, facts, query)

    print("\n" + "=" * 50)
    print("STEP-BY-STEP BACKWARD CHAINING")
    print("=" * 50)
    bc_result = backward_chaining(rules, set(facts), query)

    print("\n" + "=" * 50)
    print("FINAL CONCLUSION")
    print("=" * 50)
    print(f"Query: {query}")
    print(f"Forward Chaining Result : {'PROVED (True)' if fc_result else 'DISPROVED (False)'}")
    print(f"Backward Chaining Result: {'PROVED (True)' if bc_result else 'DISPROVED (False)'}")

