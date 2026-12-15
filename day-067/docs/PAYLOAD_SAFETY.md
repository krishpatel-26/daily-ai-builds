# Payload and safety boundaries

A robot's nominal payload rating is not the only loading limit. The center of gravity, maximum wrist moments, moment of inertia about each wrist axis, application accelerations, TCP location, gripper mounting, cable movement and emergency stop loads can limit allowable handling.

GripCheck screens a scalar mass condition and an approximate gravity moment. It cannot validate ISO robotic safeguarding, robot reach, payload inertia tensors, joint-by-joint torque, collisions, workspace access, or stopping performance.

Do not use the output to change production robot speeds, disable safety devices, choose a production gripper, or authorize a load. Follow the installed robot manufacturer's rated-load diagrams and qualified integrator's risk assessment.
