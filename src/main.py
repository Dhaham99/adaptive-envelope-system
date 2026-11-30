import math

# Panel centre coordinates
panel_center = (2.0, 3.0)

# Attractor point coordinates
attractor = (5.0, 7.0)

# Difference between the two points
dx = attractor[0] - panel_center[0]
dy = attractor[1] - panel_center[1]

# Calculate distance
distance = math.sqrt(dx**2 + dy**2)

print("Panel centre:", panel_center)
print("Attractor:", attractor)
print("Distance:", distance)
