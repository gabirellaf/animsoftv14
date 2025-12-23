#!/usr/bin/env python3
"""Simple test to verify primitives are loading correctly"""

import sys
sys.path.insert(0, '/Users/gabiflores/animsoftv14/Character/CharacterWindow')

from testing_playgrounds.brushes.primitives.cube_primitive import create_cube
from testing_playgrounds.brushes.primitives.cylinder_primitive import create_cylinder
from testing_playgrounds.brushes.primitives.pyramid_primitive import create_pyramid

print("Testing primitive creation...")
print()

cube = create_cube("TestCube")
print(f"Cube created:")
print(f"  Vertices shape: {cube.vertices.shape}")
print(f"  Indices shape: {cube.indices.shape}")
print(f"  Vertex count: {len(cube.vertices) // 3}")
print(f"  Triangle count: {len(cube.indices) // 3}")
print()

cylinder = create_cylinder("TestCylinder")
print(f"Cylinder created:")
print(f"  Vertices shape: {cylinder.vertices.shape}")
print(f"  Indices shape: {cylinder.indices.shape}")
print(f"  Vertex count: {len(cylinder.vertices) // 3}")
print(f"  Triangle count: {len(cylinder.indices) // 3}")
print()

pyramid = create_pyramid("TestPyramid")
print(f"Pyramid created:")
print(f"  Vertices shape: {pyramid.vertices.shape}")
print(f"  Indices shape: {pyramid.indices.shape}")
print(f"  Vertex count: {len(pyramid.vertices) // 3}")
print(f"  Triangle count: {len(pyramid.indices) // 3}")
print()

print("All primitives loaded successfully!")
