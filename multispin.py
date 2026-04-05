import numpy as np
import matplotlib.pyplot as plt

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

def N_block(alpha, beta, gamma):
    qc = QuantumCircuit(2)

    # ZZ term
    qc.cx(0,1)
    qc.rz(2*gamma,1)
    qc.cx(0,1)

    # XX term
    qc.h([0,1])
    qc.cx(0,1)
    qc.rz(2*alpha,1)
    qc.cx(0,1)
    qc.h([0,1])

    # YY term
    qc.rx(np.pi/2, [0,1])
    qc.cx(0,1)
    qc.rz(2*beta,1)
    qc.cx(0,1)
    qc.rx(-np.pi/2, [0,1])

    return qc.to_instruction()


def trotter_3spin(Jx, Jy, Jz, dt, steps):
    qc = QuantumCircuit(3)

    alpha = Jx * dt / 4
    beta  = Jy * dt / 4
    gamma = Jz * dt / 4

    N = N_block(alpha, beta, gamma)

    # Initial state (generic superposition)
    qc.u(np.pi/6, np.pi/3, 0, 0)
    qc.u(3*np.pi/5, 2*np.pi/3, 0, 1)
    qc.u(-np.pi/5, 4*np.pi/3, 0, 2)

    # Lie–Trotter evolution
    for _ in range(steps):
        qc.append(N, [0,1])
        qc.append(N, [1,2])

    qc.measure_all()
    return qc

def compute_sz(counts, N=3):
    total = sum(counts.values())
    sz = np.zeros(N)

    for bitstring, c in counts.items():
        bits = bitstring[::-1]
        for i in range(N):
            sz[i] += c * (1 if bits[i]=='0' else -1)

    return sz / total


backend = AerSimulator()

Jx, Jy, Jz = 0.5, -0.45, 0.25
dt = 0.2
n_times = 40

all_sz = []

for t in range(n_times):
    qc = trotter_3spin(Jx, Jy, Jz, dt, t)

    tqc = transpile(qc, backend)
    result = backend.run(tqc, shots=4096).result()
    counts = result.get_counts()

    sz = compute_sz(counts)
    all_sz.append(sz)

data = np.array(all_sz)

plt.figure(figsize=(7,4))
plt.plot(data[:,0], 'o', label='⟨Sz₁⟩')
plt.plot(data[:,1], 'o', label='⟨Sz₂⟩')
plt.plot(data[:,2], 'o', label='⟨Sz₃⟩')

plt.xlabel('time step')
plt.ylabel('⟨Sz⟩')
plt.title('3-spin dynamics (Lie–Trotter)')
plt.legend()
plt.grid()
plt.show()