from AssertionChecker import *

from case_studies.grovers_algorithm.grovers_algorithm import grovers_algorithm 
grover_mutant_dir = Path('.') / 'case_studies' / 'grovers_algorithm' / 'mutants'
sys.path.append(str(grover_mutant_dir.resolve()))

n = 5
oracle = QuantumCircuit(6)
oracle.mcx(list(range(5)), 5)
iterations = 4
solution = '11111'

assertions = [
    Assertion(None, range(0,n), 0), # Rule 1
    Assertion(PLUS(n), range(0,n), 1), # Rule 2
    Assertion(None, range(0,n), 3), # Rule 3
    Assertion(None, range(0,n), 5), # Rule 3
    Assertion(None, range(0,n), 7), # Rule 3
    Assertion(None, range(0,n), 9), # Rules 3 and 4
]

def verify_grover(grover):
    results = check_assertions(grover, assertions)

    for i in range(0, 6):
        print(results[i])

    rule_outcomes = [
        '0'*n in results[0] and results[0]['0'*n] == sum(results[0].values()),
        '0'*n in results[1] and results[1]['0'*n] == sum(results[1].values()),
        results[5][solution] > results[4][solution] > results[3][solution] > results[2][solution],
        assert_most_frequent(results[5], solution)
    ]

    for i in range(0, len(rule_outcomes)):
        print(f"Rule {i+1}: {rule_outcomes[i]}")

    return rule_outcomes

grover = grovers_algorithm(oracle, iterations)
print(grover)

print("original:")
verify_grover(grover)

passed_equivalent = [0]*4
passed_all_equivalent = 0
for i in range(0, 5):
    print(f"\nem{i}")
    module = importlib.import_module(f"grovers_algorithm_em{i}")
    outcomes = verify_grover(module.grovers_algorithm(oracle, iterations))
    for i in range(0, len(outcomes)):
        if outcomes[i]:
            passed_equivalent[i] += 1
    if outcomes == [True]*len(outcomes):
        passed_all_equivalent += 1

passed_non_equivalent = [0]*4
passed_all_non_equivalent = 0
for i in range(0, 10):
    print(f"\nm{i}")
    module = importlib.import_module(f"grovers_algorithm_m{i}")
    outcomes = verify_grover(module.grovers_algorithm(oracle, iterations))
    for i in range(0, len(outcomes)):
        if outcomes[i]:
            passed_non_equivalent[i] += 1
    if outcomes == [True]*len(outcomes):
        passed_all_non_equivalent += 1

print("\n\nPassing rates for equivalent mutants:")
for i in range(0, len(passed_equivalent)):
    print(f"Rule {i+1}: {passed_equivalent[i]}/5")
print(f"All rules: {passed_all_equivalent}/5")

print("\n\nPassing rates for non-equivalent mutants:")
for i in range(0, len(passed_non_equivalent)):
    print(f"Rule {i+1}: {passed_non_equivalent[i]}/10")
print(f"All rules: {passed_all_non_equivalent}/10")
