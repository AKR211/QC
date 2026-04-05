import numpy as np
from matplotlib import pyplot as plt
from qiskit import *

from qiskit.circuit import Parameter
tau = Parameter('τ')
Nt = 75
qr = QuantumRegister(3,'q')
cr = ClassicalRegister(3,'c')

timecirc = QuantumCircuit(qr,cr)

#no initial unitary transformation since |ψ(0)> = |+>

timecirc.u(2*tau,np.pi,0,qr) #apply exp(-iHt/ħ)
timecirc.barrier(qr)
timecirc.ry(-np.pi/2,2) #rotation to measure <Sx>

timecirc.rz(-np.pi/2,1)
timecirc.ry(-np.pi/2,1) #rotation to measure <Sy>
timecirc.barrier(qr)
#no rotation needed to measure <Sz>

timecirc.measure(qr,cr)
fig = timecirc.draw('mpl')

fig.suptitle(f'depth = {timecirc.depth()} width = {timecirc.width()}')

tau_range = np.linspace(0, 2*np.pi, Nt)

from qiskit.primitives import StatevectorSampler

sampler = StatevectorSampler()

nshots = 8192

pub = (timecirc, tau_range)

job = sampler.run([pub], shots=nshots)
result = job.result()[0]

Sx = np.zeros(Nt)
Sy = np.zeros(Nt)
Sz = np.zeros(Nt)

for n in range(0,Nt):
    simcounts = result.data.c.get_counts(n)
    states = list(simcounts.keys())
    for j in range(0,len(states)):
        state = states[j]
        if (state[0]=='0'):
            Sx[n] = Sx[n] + 0.5*simcounts[state]/nshots
        else:
            Sx[n] = Sx[n] - 0.5*simcounts[state]/nshots

        if (state[1]=='0'):
            Sy[n] = Sy[n] + 0.5*simcounts[state]/nshots
        else:
            Sy[n] = Sy[n] - 0.5*simcounts[state]/nshots

        if (state[2]=='0'):
            Sz[n] = Sz[n] + 0.5*simcounts[state]/nshots
        else:
            Sz[n] = Sz[n] - 0.5*simcounts[state]/nshots

plt.plot(tau_range,Sx,'ko',label=r'$\langle S_{x} \rangle $')
plt.plot(tau_range,Sy,'ro',label=r'$\langle S_{y} \rangle $')
plt.plot(tau_range,Sz,'bo',label=r'$\langle S_{z} \rangle $')
plt.plot(tau_range,0.5*np.sin(2*tau_range),'r-')
plt.plot(tau_range,0*tau_range,'k-')
plt.plot(tau_range,0.5*np.cos(2*tau_range),'b-')
plt.xlabel(r'$\omega t$')
plt.ylabel(r'$\langle S_{\alpha} \rangle$')
plt.legend()
plt.show()