from AssertionChecker import *

qpe_variant_dir = Path('.') / 'case_studies' / 'quantum_phase_estimation' / 'variants'
sys.path.append(str(qpe_variant_dir.resolve()))

n = 4
unitary = UnitaryGate(np.array(
    [[1.0, 0.0, 0.0, 0.0],
     [0.0, 1.0, 0.0, 0.0],
     [0.0, 0.0, 1.0, 0.0],
     [0.0, 0.0, 0.0, np.exp((1j*np.pi)/8)]])) 
eigenstate = Statevector(np.array([0.0, 0.0, 0.0, 1.0]))
m = eigenstate.num_qubits
solution = '1000' # (0001 but reversed)

assertions_v0 = [
    Assertion(None, range(n,n+m), 1), # Rule 1
    Assertion(None, range(n,n+m), 2), # Rule 1
    Assertion(None, range(n,n+m), 3), # Rule 1
    Assertion(None, range(n,n+m), 4), # Rule 1
    Assertion(None, range(0,n), 1), # Rule 2
    Assertion(None, range(0,n), 2), # Rule 3
    Assertion(None, range(0,n), 3), # Rule 4
    Assertion(None, range(0,n), 4), # Rule 5
]

assertions_v1 = [
    Assertion(None, range(0,m), 1), # Rule 1
    Assertion(None, range(0,m), 2), # Rule 1
    Assertion(None, range(0,m), 3), # Rule 1
    Assertion(None, range(0,m), 4), # Rule 1
    Assertion(None, range(m,n+m), 1), # Rule 2
    Assertion(PLUS(n), range(m,n+m), 2), # Rule 3
    Assertion(None, range(m,n+m), 3), # Rule 4
    Assertion(None, range(m,n+m), 4), # Rule 5
]

assertions_v2 = [
    Assertion(None, range(n,n+m), 1), # Rule 1
    Assertion(None, range(n,n+m), 2), # Rule 1
    Assertion(None, range(n,n+m), 3), # Rule 1
    Assertion(None, range(n,n+m), 4), # Rule 1
    Assertion(None, range(0,n), 1), # Rule 2
    Assertion(PLUS(n), range(0,n), 2), # Rule 3
    Assertion(None, range(0,n), n + 2), # Rule 4
    Assertion(None, range(0,n), n + 3), # Rule 5
]

assertions_v3 = [
    Assertion(None, range(0,m), 1), # Rule 1
    Assertion(None, range(0,m), 2), # Rule 1
    Assertion(None, range(0,m), 3), # Rule 1
    Assertion(None, range(0,m), 4), # Rule 1
    Assertion(None, range(m,n+m), 1), # Rule 2
    Assertion(None, range(m,n+m), 2), # Rule 3
    Assertion(None, range(m,n+m), n + 2), # Rule 4
    Assertion(None, range(m,n+m), n + 3), # Rule 5
]

assertions = [assertions_v0, assertions_v1, assertions_v2, assertions_v3]

def verify_qpe(qpe, variant):
    results = check_assertions(qpe, assertions[variant])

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

passed_variants = [0]*5
passed_all_variants = 0
for i in range(0, 4):
    print(f"\nv{i}")
    module = importlib.import_module(f"quantum_phase_estimation_v{i}")
    qpe = module.quantum_phase_estimation(n, unitary, eigenstate)
    print(qpe)
    outcomes = verify_qpe(qpe, i)
    for i in range(0, len(outcomes)):
        if outcomes[i]:
            passed_variants[i] += 1
    if outcomes == [True]*len(outcomes):
        passed_all_variants += 1

print("\n\nPassing rates for variants:")
for i in range(0, len(passed_variants)):
    print(f"Rule {i+1}: {passed_variants[i]}/4")
print(f"All rules: {passed_all_variants}/4")

