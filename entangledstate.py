from qiskit import *
from qiskit.circuit import Parameter
import numpy as np
import matplotlib.pyplot as plt

phi = Parameter('ϕ')
Nphi = 100

phi_vals = np.linspace(0,np.pi,Nphi)

qr = QuantumRegister(2,'q')

circ = QuantumCircuit(qr)
circ.u(np.pi/2,phi,0,0)
circ.x(1)
circ.cx(0,1)
fig = circ.draw('mpl')

fig.suptitle(f'depth = {circ.depth()} width = {circ.width()}')

from qiskit.quantum_info import SparsePauliOp

XX = SparsePauliOp.from_list([("XX", 0.25)])
YY = SparsePauliOp.from_list([("YY", 0.25)])
ZZ = SparsePauliOp.from_list([("ZZ", 0.25)])

from qiskit.primitives import StatevectorEstimator

estimator = StatevectorEstimator()

pub1 = (
    circ,  # circuit
    [[XX], [YY], [ZZ]],  # Observables
    phi_vals,
)

job_result = estimator.run(pubs=[pub1]).result()

xx = job_result[0].data.evs[0]
yy = job_result[0].data.evs[1]
zz = job_result[0].data.evs[2]

plt.plot(phi_vals,xx,'ko',label='<SxSx>')
plt.plot(phi_vals,yy,'ro',label='<SySy>')
plt.plot(phi_vals,zz,'bo',label='<SzSz>')
plt.legend()
plt.xlabel(r'$\phi$')
plt.ylabel('correlation')
plt.show()

plt.plot(phi_vals,1.5+2*(xx+yy+zz),'ko')
plt.xlabel('$\phi$')
plt.ylabel('$S_{tot}^{2}$')
plt.show()