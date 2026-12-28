# Ssohrab's Arcade

A responsive dark-neon arcade website with browser-playable adaptations of the Python projects you uploaded.

## Run locally
1. Extract the ZIP.
2. Open `index.html` in a browser. For best results, use a local static server (VS Code Live Server is fine).
3. Open a game card and press Start.

## Included browser editions
Dinosaur Dash, Flappy Bird, Snake, Space Shooter, Rock Paper Scissors (CPU/local 2P), Tic Tac Toe, single-player and two-player car/bike racers, Pac-Man-style maze, a basic local chessboard, Subway Surfers-inspired 2D runner, and Calculator.

These are JavaScript/browser adaptations based on your Python projects, not a Python interpreter in the browser. Some mechanics and visuals are simplified compared with the desktop originals. In particular, the chess adaptation is a basic local board with piece movement rather than a full tournament-rules chess engine; the Subway Surfers edition is a 2D runner, not the original Ursina 3D scene.

## Original Python source
Your uploaded `.py` files are preserved in `python-source/`. Pygame, Tkinter, Turtle, and Ursina desktop programs do not run directly in a normal browser. To deploy the original Python code as web games, each needs a browser port or a separately hosted Python-compatible runtime.

## Add a new browser game
1. Put its browser files in a new folder under `games/`.
2. Add a record in `games.js` with `title`, `description`, `category`, `icon`, and a URL such as `games/my-game/index.html`.

## Free hosting with GitHub Pages
1. Create a GitHub repository named `ssohrabs-arcade`.
2. Upload the contents of this folder to the repository root.
3. Go to **Settings → Pages**.
4. Choose **Deploy from a branch**, select `main` and `/ (root)`, then Save.
5. GitHub Pages will publish a URL similar to `https://YOUR-USERNAME.github.io/ssohrabs-arcade/`.

Only give your GitHub account write access. This is a static site: visitors can play and browse but cannot securely upload games. Keep passwords and API keys out of the project.
