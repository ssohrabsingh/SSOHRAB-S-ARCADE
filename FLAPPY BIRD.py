import tkinter as tk
import random

class FlappyBirdGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Flappy Bird (Tkinter)")
        self.root.resizable(False, False)

        # Game Canvas Settings
        self.canvas_width = 400
        self.canvas_height = 500
        self.canvas = tk.Canvas(root, width=self.canvas_width, height=self.canvas_height, bg="#70c5ce", highlightthickness=0)
        self.canvas.pack()

        # Game Constants & Variables
        self.gravity = 0.4
        self.flap_strength = -7
        self.pipe_speed = 3
        self.pipe_gap = 130
        self.pipe_width = 60
        
        self.bird_x = 100
        self.bird_y = 200
        self.bird_radius = 15
        self.bird_velocity = 0

        self.pipes = []
        self.score = 0
        self.game_running = False

        # Draw UI text placeholder
        self.score_text = self.canvas.create_text(self.canvas_width / 2, 40, text="Press SPACE to Start", font=("Arial", 20, "bold"), fill="white")
        
        # Create the bird graphic
        self.bird = self.canvas.create_oval(
            self.bird_x - self.bird_radius, self.bird_y - self.bird_radius,
            self.bird_x + self.bird_radius, self.bird_y + self.bird_radius,
            fill="#f7e112", outline="#d1b800", width=2
        )

        # Bind controls
        self.root.bind("<space>", self.flap)

    def start_game(self):
        # Clear existing pipes
        for pipe in self.pipes:
            self.canvas.delete(pipe['top_id'])
            self.canvas.delete(pipe['bottom_id'])
        self.pipes.clear()

        # Reset state
        self.bird_y = 200
        self.bird_velocity = 0
        self.score = 0
        self.game_running = True
        
        self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
        self.spawn_pipe()
        self.game_loop()

    def flap(self, event):
        if not self.game_running:
            self.start_game()
        else:
            self.bird_velocity = self.flap_strength

    def spawn_pipe(self):
        if not self.game_running:
            return
        
        # Determine random heights for top and bottom pipes
        min_height = 50
        max_height = self.canvas_height - self.pipe_gap - min_height
        top_height = random.randint(min_height, max_height)
        bottom_y = top_height + self.pipe_gap

        # Draw green pipes with dark green borders
        top_id = self.canvas.create_rectangle(
            self.canvas_width, 0,
            self.canvas_width + self.pipe_width, top_height,
            fill="#73bf2e", outline="#558c20", width=2
        )
        bottom_id = self.canvas.create_rectangle(
            self.canvas_width, bottom_y,
            self.canvas_width + self.pipe_width, self.canvas_height,
            fill="#73bf2e", outline="#558c20", width=2
        )

        self.pipes.append({
            'top_id': top_id,
            'bottom_id': bottom_id,
            'x': self.canvas_width,
            'passed': False
        })

        # Spawn a new pipe every 1.8 seconds (1800 ms)
        self.root.after(1800, self.spawn_pipe)

    def game_loop(self):
        if not self.game_running:
            return

        # 1. Apply gravity to the bird
        self.bird_velocity += self.gravity
        self.bird_y += self.bird_velocity
        
        # Keep bird coordinates updated on screen
        self.canvas.coords(
            self.bird, 
            self.bird_x - self.bird_radius, self.bird_y - self.bird_radius,
            self.bird_x + self.bird_radius, self.bird_y + self.bird_radius
        )

        # 2. Check ceiling/floor collisions
        if self.bird_y - self.bird_radius <= 0 or self.bird_y + self.bird_radius >= self.canvas_height:
            self.game_over()
            return

        # 3. Move and process pipes
        for pipe in self.pipes[:]:
            pipe['x'] -= self.pipe_speed
            self.canvas.move(pipe['top_id'], -self.pipe_speed, 0)
            self.canvas.move(pipe['bottom_id'], -self.pipe_speed, 0)

            # Get exact pipe boundaries for collision testing
            top_coords = self.canvas.coords(pipe['top_id'])
            bottom_coords = self.canvas.coords(pipe['bottom_id'])

            # Horizontal overlap check
            if top_coords[0] < (self.bird_x + self.bird_radius) and top_coords[2] > (self.bird_x - self.bird_radius):
                # Vertical overlap check (Top pipe or Bottom pipe)
                if (self.bird_y - self.bird_radius) < top_coords[3] or (self.bird_y + self.bird_radius) > bottom_coords[1]:
                    self.game_over()
                    return

            # Score tracking
            if not pipe['passed'] and pipe['x'] + self.pipe_width < self.bird_x:
                pipe['passed'] = True
                self.score += 1
                self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")

            # Delete off-screen pipes to preserve memory
            if pipe['x'] < -self.pipe_width:
                self.canvas.delete(pipe['top_id'])
                self.canvas.delete(pipe['bottom_id'])
                self.pipes.remove(pipe)

        # Run loop at roughly ~60 Frames Per Second (16ms delay)
        self.root.after(16, self.game_loop)

    def game_over(self):
        self.game_running = False
        self.canvas.itemconfig(self.score_text, text=f"Game Over! Score: {self.score}\nPress SPACE to Restart")

if __name__ == "__main__":
    window = tk.Tk()
    game = FlappyBirdGame(window)
    window.mainloop()
