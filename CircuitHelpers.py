import numpy as np
from collections.abc import Iterable
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import ClassicalRegister, Instruction
from qiskit.circuit.library import HGate, XGate

def get_sublist(list, first, last):
    newList = []

    if first < 0:
        first = 0
    if last > len(list):
        last = len(list)
    if first >= last:
        return []

    for i in range(first, last):
        newList.append(list[i])

    return newList

def is_barrier(instruction):
    return instruction.operation.name == "barrier"

def get_step_indices(circuit):
    step_indices = [0]
    for i in range(0, len(circuit.data)):
        if is_barrier(circuit.data[i]):
            step_indices.append(i)
    return step_indices

def append_circuit(circuit1, circuit2):
    for instruction in circuit2.data:
        circuit1.append(instruction)
    return circuit1

