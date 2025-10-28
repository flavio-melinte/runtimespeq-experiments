from AssertionChecker import *

from case_studies.quantum_phase_estimation.quantum_phase_estimation import quantum_phase_estimation
qpe_mutant_dir = Path('.') / 'case_studies' / 'quantum_phase_estimation' / 'mutants'
sys.path.append(str(qpe_mutant_dir .resolve()))

n = 4
unitary = UnitaryGate(np.array(
    [[1.0, 0.0, 0.0, 0.0],
     [0.0, 1.0, 0.0, 0.0],
     [0.0, 0.0, 1.0, 0.0],
     [0.0, 0.0, 0.0, np.exp((1j*np.pi)/8)]])) 
eigenstate = Statevector(np.array([0.0, 0.0, 0.0, 1.0]))
m = eigenstate.num_qubits
solution = '1000' # (0001 but reversed)

assertions = [
    Assertion(None, range(n,n+m), 1), # Rule 1
    Assertion(None, range(n,n+m), 2), # Rule 1
    Assertion(None, range(n,n+m), 3), # Rule 1
    Assertion(None, range(n,n+m), 4), # Rule 1
    Assertion(None, range(0,n), 1), # Rule 2
    Assertion(PLUS(n), range(0,n), 2), # Rule 3
    Assertion(None, range(0,n), 3), # Rule 4
    Assertion(None, range(0,n), 4), # Rule 5
]

def verify_qpe(qpe):
    results = check_assertions(qpe, assertions)

    for i in range(0, 8):
        print(results[i])

    rule_outcomes = [
        '1'*m in results[0] and results[0] == results[1] == results[2] == results[3],
        '0'*n in results[4] and results[4]['0'*n] == sum(results[4].values()),
        '0'*n in results[5] and results[5]['0'*n] == sum(results[5].values()),
        assert_uniform(results[6], n),
        assert_most_frequent(results[7], solution)
    ]

    for i in range(0, len(rule_outcomes)):
        print(f"Rule {i+1}: {rule_outcomes[i]}")

    return rule_outcomes

qpe = quantum_phase_estimation(n, unitary, eigenstate)
print(qpe)

print("original:")
verify_qpe(qpe)

passed_equivalent = [0]*5
passed_all_equivalent = 0
for i in range(0, 5):
    print(f"\nem{i}")
    module = importlib.import_module(f"quantum_phase_estimation_em{i}")
    outcomes = verify_qpe(module.quantum_phase_estimation(n, unitary, eigenstate))
    for i in range(0, len(outcomes)):
        if outcomes[i]:
            passed_equivalent[i] += 1
    if outcomes == [True]*len(outcomes):
        passed_all_equivalent += 1

passed_non_equivalent = [0]*5
passed_all_non_equivalent = 0
for i in range(0, 10):
    print(f"\nm{i}")
    module = importlib.import_module(f"quantum_phase_estimation_m{i}")
    outcomes = verify_qpe(module.quantum_phase_estimation(n, unitary, eigenstate))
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
