import numpy as np

# Grid Size
N =50

# Jacobi Tolerance
tolerance = 1e-4

# Box Size
L = 10.0

# Particle Mass
particle_mass = 1.0

# Particle Charge
particle_charge = 1.0

# Time Step
dt = 0.01

# Max Time Steps
max_steps = 10000


## PID stuff
# Response speed (rad/s). Keep W * dt well below 1
W = 5.0

# Spring stiffness
kp = particle_mass * W**2

# Integral gain
ki = 0.1 * particle_mass * W**3

# Damping
kd = 2 * particle_mass * W
