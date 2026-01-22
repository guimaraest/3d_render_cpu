# CPU-Based 3D Engine

A simple 3D rendering engine built from scratch in Python to learn about 3d graphics and linear algebra.

## Demo

![Demo](demo/gif.gif)

## How to Run

*   Python 3.9+
*   Install dependencies: `pip install -r requirements.txt`
*   Run the engine: `python main.py`
*   Use AWSD to move, ESC to quit

## What i studied while making this project

*   **Linear Algebra:** Intuitive understanding of vectors and matrices as linear transformations, and how to apply them in 3d.
*   **Rendering Pipeline:** How the 3d pipelines works, creating the 3d feel from simple triangles.
*   **Projection:** Implementation of perspective and orthographic camera projections.
*   **Coordinate Systems:** Management of model, world, view, and screen coordinate spaces in homogeneous coordinates (x, y, z, 1).
*   **Camera Control:** Camera matrix transform, to make the camera move you actually apply the opposite transform to every vector in the scene.

## Architecture

The engine follows a basic rendering pipeline:

1.  **Model Loading:** `.obj` files are parsed to extract vertex data.
2.  **Vertex Processing:** Model vertices are transformed from model space to world space and then to camera (view) space using matrix multiplication.
3.  **Projection:** Camera-space vertices are projected into 2D screen coordinates using a perspective projection matrix.
4.  **Rasterization:** The 2D vertices are used to draw lines (wireframe) and filled polygons on the screen.

The project files are:

*   `main.py`: Initializes Pygame, manages the main application loop, and handles user input for camera control.
*   `engine.py`: Contains the core logic for managing scene objects (nodes), the camera, and applying transformations.
*   `render.py`: Responsible for the rendering pipeline, processing vertices, and drawing the final 2D projection to the screen buffer.
*   `game.py`: Game built as a demo with the engine, showcasing how it can be used (this code is a bit messier, ive improved a lot since writing it)

## Scope & Limitations

I made this project to learn and experiment with 3d and lin algebra. It is a CPU-only renderer so its too slow and laggy for any practical applications, it doesnt handle physics.

Features intentionally out of scope include:

*   GPU usage
*   Existing 3d libaries & engines (like opengl)
*   Advanced lighting and shading
*   Texturing
*   Performance optimizations

## Tech Stack

*   Python
*   Pygame (for windowing, input, and 2D drawing)
*   NumPy (for matrix and vector mathematics)
