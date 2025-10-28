from CircuitHelpers import *
import sys
import importlib
from pathlib import Path
from scipy import stats
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
from qiskit_aer.primitives import SamplerV2

shots = 30000

class Assertion:
    def __init__(self, rotation_circuit, qubits, step):
        if rotation_circuit is not None:
            self.rotation = rotation_circuit.to_instruction()
        else:
            self.rotation = None
        self.qubits = qubits
        self.step = step

class AssertionManager:
    def __init__(self, circuit):
        self.circuit = circuit
        self.step_indices = get_step_indices(circuit)
        self.assertion_registers = []

    def increase_step_indices(self, amount, starting_index):
        for i in range(starting_index, len(self.step_indices)):
            self.step_indices[i] = self.step_indices[i] + amount

    def get_splits_at_step(self, step):
        splits = []

        if len(self.step_indices) == 0 or step < 0:
            step_index = 0
        elif step >= len(self.step_indices):
            step_index = len(self.circuit.data)
        else:
            step_index = self.step_indices[step]

        split1 = self.circuit.copy()
        split1.data = get_sublist(self.circuit.data, 0, step_index)
        splits.append(split1)

        split2 = self.circuit.copy()
        split2.data = get_sublist(self.circuit.data, step_index, len(self.circuit.data))
        splits.append(split2)

        return splits

    def add_assertion(self, assertion):
        increase = 0
        splits = self.get_splits_at_step(assertion.step)

        assertion_register = ClassicalRegister(len(assertion.qubits))
        self.assertion_registers.append(assertion_register)
        splits[0].add_register(assertion_register)

        if assertion.rotation is None:
            splits[0].measure(assertion.qubits, assertion_register)
            increase += 1
        else:
            splits[0].append(assertion.rotation.inverse(), assertion.qubits)
            splits[0].measure(assertion.qubits, assertion_register)
            splits[0].append(assertion.rotation, assertion.qubits)
            increase += 3

        self.increase_step_indices(increase, assertion.step + 1)
        self.circuit = append_circuit(splits[0], splits[1])

    def add_assertions(self, assertions):
        for assertion in assertions:
            self.add_assertion(assertion)

    def check_assertions(self):
        sampler = SamplerV2()
        circuit_t = transpile(self.circuit, AerSimulator()) 
        job = sampler.run([circuit_t], shots=shots)
        result = job.result()
        data = []
        for areg in self.assertion_registers:
            counts = result[0].data[areg.name].get_counts()
            data.append(counts)
        return data

def assert_uniform(obs_dict, qubit_count):
    obs_dict_int = {}
    for key in obs_dict.keys(): # turn bit strings into ints
        new_key = int(key, 2)
        obs_dict_int[new_key] = obs_dict[key]
    obs_values = obs_dict_int.keys()

    f_obs = []
    for val in range(1<<qubit_count):
        f_obs.append(0.0 if val not in obs_values else obs_dict_int[val])

    chisquare = stats.chisquare(f_obs)
    return chisquare.pvalue > 0.05

def assert_most_frequent(dict, value):
    most_frequent = max(zip(dict.values(), dict.keys()))[1]
    return value == most_frequent

def check_assertion(circuit, assertion):
    checker = AssertionManager(circuit)
    checker.add_assertion(assertion)
    counts = checker.check_assertions()[0]
    return counts

def check_assertions(circuit, assertions):
    results = []
    for assertion in assertions:
        results.append(check_assertion(circuit, assertion))
    return results

def PLUS(n):
    plus = QuantumCircuit(n)
    plus.h(range(0,n))
    return plus

def MINUS(n):
    minus = QuantumCircuit(n)
    minus.x(range(0,n))
    minus.h(range(0,n))
    return minus

