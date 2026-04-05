import numpy as np
from matplotlib import pyplot as plt
from qiskit import *

#two-gate operator for exp[i(α σx σx + β σy σy + γ σz σz)]
def N(α,β,γ,circ,q1,q2):
    circ.rz(-0.5*np.pi,q2)
    circ.cx(q2,q1)
    circ.rz(0.5*np.pi-2*γ,q1)
    circ.ry(2.0*α-0.5*np.pi,q2)
    circ.cx(q1,q2)
    circ.ry(0.5*np.pi-2.0*β,q2)
    circ.cx(q2,q1)
    circ.rz(0.5*np.pi,q1)

from qiskit.circuit import Parameter
tau = Parameter('τ')
Nt = 75
tau_range = np.linspace(0,10,Nt)

Jx = 0.5
Jy = -0.45
Jz = 0.25

qr = QuantumRegister(2,'q')
cr = ClassicalRegister(2,'c')

timecirc = QuantumCircuit(qr,cr)

#initial states from text
timecirc.u(np.pi/6,np.pi/3,0,0)
timecirc.u(3*np.pi/5,4*np.pi/3,0,1)


N(Jx*tau/4.0,Jy*tau/4.0,Jz*tau/4.0,timecirc,0,1)

timecirc.measure(qr,[1,0])
timecirc.draw('mpl')

from qiskit.primitives import StatevectorSampler

sampler = StatevectorSampler()

nshots = 8192

pub = (timecirc, tau_range)

job = sampler.run([pub], shots=nshots)
resultz = job.result()[0]

Sz1 = np.zeros(Nt)
Sz2 = np.zeros(Nt)

for n in range(0,Nt):
    simcounts = resultz.data.c.get_counts(n)
    states = list(simcounts.keys())
    for j in range(0,len(states)):
        state = states[j]
        if (state[0]=='0'):
            Sz1[n] = Sz1[n] + 0.5*simcounts[state]/nshots
        else:
            Sz1[n] = Sz1[n] - 0.5*simcounts[state]/nshots

        if (state[1]=='0'):
            Sz2[n] = Sz2[n] + 0.5*simcounts[state]/nshots
        else:
            Sz2[n] = Sz2[n] - 0.5*simcounts[state]/nshots

A = (Sz1+Sz2).copy()

from qiskit.circuit import Parameter
tau = Parameter('τ')
Nt = 75
tau_range = np.linspace(0,10,Nt)

Jx = 0.5
Jy = 0.5
Jz = 0.25

qr = QuantumRegister(2,'q')
cr = ClassicalRegister(2,'c')

timecirc = QuantumCircuit(qr,cr)

#initial states from text
timecirc.u(np.pi/6,np.pi/3,0,0)
timecirc.u(3*np.pi/5,4*np.pi/3,0,1)


N(Jx*tau/4.0,Jy*tau/4.0,Jz*tau/4.0,timecirc,0,1)

timecirc.measure(qr,[1,0])
timecirc.draw('mpl')

from qiskit.primitives import StatevectorSampler

sampler = StatevectorSampler()

nshots = 8192

pub = (timecirc, tau_range)

job = sampler.run([pub], shots=nshots)
resultz = job.result()[0]

Sz1 = np.zeros(Nt)
Sz2 = np.zeros(Nt)

for n in range(0,Nt):
    simcounts = resultz.data.c.get_counts(n)
    states = list(simcounts.keys())
    for j in range(0,len(states)):
        state = states[j]
        if (state[0]=='0'):
            Sz1[n] = Sz1[n] + 0.5*simcounts[state]/nshots
        else:
            Sz1[n] = Sz1[n] - 0.5*simcounts[state]/nshots

        if (state[1]=='0'):
            Sz2[n] = Sz2[n] + 0.5*simcounts[state]/nshots
        else:
            Sz2[n] = Sz2[n] - 0.5*simcounts[state]/nshots

B = (Sz1+Sz2).copy()

plt.plot(tau_range, B,'o--', label=r'$J_{x} = J_{y}$')
plt.plot(tau_range, A,'o--', label=r'$J_{x} \neq J_{y}$')
plt.xlabel('Jt')
plt.ylabel(r'$\langle S_{1}^{z} + S_{2}^{z}\rangle $')
plt.legend()
plt.show()