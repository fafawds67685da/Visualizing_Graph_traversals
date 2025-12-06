import pygame
import sys
from collections import deque
import random

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1400, 700
MAZE_SIZE = 30
CELL_SIZE = 20
MARGIN = 50

# Colors
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
BLUE = (66, 135, 245)
GREEN = (76, 175, 80)
RED = (244, 67, 54)
YELLOW = (255, 235, 59)
CYAN = (0, 255, 255)
GRAY = (60, 60, 60)
LIGHT_GRAY = (100, 100, 100)

# Create screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("BFS vs DFS Maze Traversal")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)
large_font = pygame.font.Font(None, 48)  # For timer display

def generate_maze(size):
    """Generate a simple maze with random walls"""
    maze = [[0 for _ in range(size)] for _ in range(size)]
    
    # Add random walls (30% density)
    for y in range(size):
        for x in range(size):
            if random.random() < 0.30:
                maze[y][x] = 1
    
    # Ensure start and end are clear
    maze[0][0] = 0
    maze[size-1][size-1] = 0
    
    # Clear some paths to ensure connectivity
    for i in range(0, size, 3):
        maze[i][0] = 0
        maze[0][i] = 0
        if i < size:
            maze[size-1][i] = 0
            maze[i][size-1] = 0
    
    return maze

def bfs(maze, start, end):
    """BFS algorithm returning visited order and path"""
    rows, cols = len(maze), len(maze[0])
    queue = deque([start])
    visited = {start}
    parent = {start: None}
    order = []
    
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    
    while queue:
        x, y = queue.popleft()
        order.append((x, y))  # Add to order when processing
        
        if (x, y) == end:
            path = []
            curr = end
            while curr:
                path.append(curr)
                curr = parent[curr]
            return order, path[::-1]
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if (0 <= nx < cols and 0 <= ny < rows and 
                maze[ny][nx] == 0 and (nx, ny) not in visited):
                visited.add((nx, ny))
                parent[(nx, ny)] = (x, y)
                queue.append((nx, ny))
    
    return order, []

def dfs(maze, start, end):
    """DFS algorithm returning visited order and path"""
    rows, cols = len(maze), len(maze[0])
    stack = [start]
    visited = set()
    parent = {start: None}
    order = []
    
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    
    while stack:
        x, y = stack.pop()
        
        if (x, y) in visited:
            continue
            
        visited.add((x, y))
        order.append((x, y))  # Add to order when processing
        
        if (x, y) == end:
            path = []
            curr = end
            while curr:
                path.append(curr)
                curr = parent[curr]
            return order, path[::-1]
        
        # Add in reverse order so rightmost is processed first (left-to-right priority)
        for dx, dy in reversed(directions):
            nx, ny = x + dx, y + dy
            if (0 <= nx < cols and 0 <= ny < rows and 
                maze[ny][nx] == 0 and (nx, ny) not in visited):
                if (nx, ny) not in parent:
                    parent[(nx, ny)] = (x, y)
                    stack.append((nx, ny))
    
    return order, []

def draw_maze(maze, x_offset, y_offset, visited_cells, path_cells, current_idx, title, time_elapsed, finished, path_length):
    """Draw maze with visited cells and path"""
    # Draw title
    title_surface = font.render(title, True, WHITE)
    screen.blit(title_surface, (x_offset + MAZE_SIZE * CELL_SIZE // 2 - title_surface.get_width() // 2, y_offset - 40))
    
    # ⏱️ REAL-TIME TIMER - Large, prominent display
    time_color = YELLOW if finished else CYAN
    timer_text = f"⏱️ {time_elapsed:.2f}s"
    time_surface = large_font.render(timer_text, True, time_color)
    screen.blit(time_surface, (x_offset, y_offset + MAZE_SIZE * CELL_SIZE + 10))
    
    # 📊 LIVE BLOCK COUNTER - Updates continuously
    counter_color = CYAN if not finished else LIGHT_GRAY
    counter_text = f"📊 Blocks: {current_idx}"
    counter_surface = font.render(counter_text, True, counter_color)
    screen.blit(counter_surface, (x_offset, y_offset + MAZE_SIZE * CELL_SIZE + 60))
    
    # Draw path length
    if finished and path_length > 0:
        path_surface = small_font.render(f"✓ Path Length: {path_length}", True, GREEN)
        screen.blit(path_surface, (x_offset, y_offset + MAZE_SIZE * CELL_SIZE + 100))
    
    if finished:
        done_surface = font.render("✓ COMPLETE", True, GREEN)
        screen.blit(done_surface, (x_offset, y_offset + MAZE_SIZE * CELL_SIZE + 130))
    
    # Draw maze
    for y in range(len(maze)):
        for x in range(len(maze[0])):
            rect = pygame.Rect(x_offset + x * CELL_SIZE, y_offset + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            
            if maze[y][x] == 1:
                pygame.draw.rect(screen, GRAY, rect)
            else:
                pygame.draw.rect(screen, BLACK, rect)
            
            # Draw visited cells
            if (x, y) in visited_cells[:current_idx]:
                pygame.draw.rect(screen, BLUE, rect)
            
            # Draw path
            if (x, y) in path_cells:
                pygame.draw.rect(screen, GREEN, rect)
            
            # Draw start
            if x == 0 and y == 0:
                pygame.draw.rect(screen, YELLOW, rect)
            
            # Draw end
            if x == len(maze[0])-1 and y == len(maze)-1:
                pygame.draw.rect(screen, RED, rect)
            
            # Draw grid
            pygame.draw.rect(screen, LIGHT_GRAY, rect, 1)

def main():
    maze = generate_maze(MAZE_SIZE)
    start = (0, 0)
    end = (MAZE_SIZE-1, MAZE_SIZE-1)
    
    bfs_order, bfs_path = bfs(maze, start, end)
    dfs_order, dfs_path = dfs(maze, start, end)
    
    running = True
    animating = False
    current_step = 0
    max_steps = max(len(bfs_order), len(dfs_order))
    
    # Timing
    start_time = 0
    bfs_finish_time = 0
    dfs_finish_time = 0
    
    # Track completion state
    both_finished = False
    
    # Show instruction
    show_instruction = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    animating = True
                    show_instruction = False
                    start_time = pygame.time.get_ticks() / 1000.0
                elif event.key == pygame.K_r:
                    maze = generate_maze(MAZE_SIZE)
                    bfs_order, bfs_path = bfs(maze, start, end)
                    dfs_order, dfs_path = dfs(maze, start, end)
                    current_step = 0
                    max_steps = max(len(bfs_order), len(dfs_order))
                    animating = False
                    show_instruction = True
                    bfs_finish_time = 0
                    dfs_finish_time = 0
                    both_finished = False
        
        screen.fill(BLACK)
        
        # Calculate visited cells based on animation progress
        bfs_current = min(current_step, len(bfs_order))
        dfs_current = min(current_step, len(dfs_order))
        
        # Calculate REAL elapsed time based on actual clock time
        if start_time > 0:
            current_time = pygame.time.get_ticks() / 1000.0
            
            # Check if finished and record finish time
            if bfs_current >= len(bfs_order) and bfs_finish_time == 0 and animating:
                bfs_finish_time = current_time
            if dfs_current >= len(dfs_order) and dfs_finish_time == 0 and animating:
                dfs_finish_time = current_time
            
            # Use finish time if available, otherwise use current time (keeps updating until finished)
            bfs_time = (bfs_finish_time - start_time) if bfs_finish_time > 0 else (current_time - start_time)
            dfs_time = (dfs_finish_time - start_time) if dfs_finish_time > 0 else (current_time - start_time)
        else:
            bfs_time = 0
            dfs_time = 0
        
        # Determine if paths should be shown
        bfs_show_path = [] if bfs_current < len(bfs_order) else bfs_path
        dfs_show_path = [] if dfs_current < len(dfs_order) else dfs_path
        
        # Check if both finished (keep this state permanently)
        if bfs_current >= len(bfs_order) and dfs_current >= len(dfs_order):
            both_finished = True
        
        # Draw BFS maze (left side)
        draw_maze(maze, MARGIN, MARGIN + 50, bfs_order, bfs_show_path, bfs_current, 
                 "BFS - Breadth-First Search",
                 bfs_time, bfs_current >= len(bfs_order), len(bfs_path))
        
        # Draw DFS maze (right side)
        draw_maze(maze, WIDTH // 2 + MARGIN, MARGIN + 50, dfs_order, dfs_show_path, dfs_current,
                 "DFS - Depth-First Search",
                 dfs_time, dfs_current >= len(dfs_order), len(dfs_path))
        
        # Draw instructions
        if show_instruction:
            instruction = small_font.render("Press SPACE to start | Press R to reset", True, WHITE)
            screen.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, 20))
        
        # Draw comparison stats when both are finished - STAYS VISIBLE PERMANENTLY
        if both_finished:
            stats_y = HEIGHT - 180  # Position at bottom, above legend
            title_stats = font.render("🏆 Comparison Results", True, WHITE)
            screen.blit(title_stats, (WIDTH // 2 - title_stats.get_width() // 2, stats_y))
            
            # Winner by time
            if bfs_finish_time < dfs_finish_time:
                winner_text = small_font.render(f"⚡ BFS was faster by {(dfs_finish_time - bfs_finish_time):.3f}s", True, GREEN)
            elif dfs_finish_time < bfs_finish_time:
                winner_text = small_font.render(f"⚡ DFS was faster by {(bfs_finish_time - dfs_finish_time):.3f}s", True, GREEN)
            else:
                winner_text = small_font.render("⚡ Both finished at the same time!", True, YELLOW)
            screen.blit(winner_text, (WIDTH // 2 - winner_text.get_width() // 2, stats_y + 40))
            
            # Efficiency comparison
            bfs_efficiency = f"BFS: {len(bfs_order)} visited, {len(bfs_path)} path"
            dfs_efficiency = f"DFS: {len(dfs_order)} visited, {len(dfs_path)} path"
            
            eff1 = small_font.render(bfs_efficiency, True, CYAN)
            eff2 = small_font.render(dfs_efficiency, True, CYAN)
            screen.blit(eff1, (WIDTH // 2 - eff1.get_width() // 2, stats_y + 70))
            screen.blit(eff2, (WIDTH // 2 - eff2.get_width() // 2, stats_y + 95))
            
            # Path quality
            if len(bfs_path) < len(dfs_path):
                quality = small_font.render("🎯 BFS found the shortest path!", True, GREEN)
            elif len(dfs_path) < len(bfs_path):
                quality = small_font.render("🎯 DFS found a shorter path!", True, GREEN)
            else:
                quality = small_font.render("🎯 Both found paths of equal length!", True, YELLOW)
            screen.blit(quality, (WIDTH // 2 - quality.get_width() // 2, stats_y + 125))
        
        # Draw legend
        legend_y = HEIGHT - 60
        pygame.draw.rect(screen, YELLOW, (MARGIN, legend_y, 20, 20))
        legend_text = small_font.render("Start", True, WHITE)
        screen.blit(legend_text, (MARGIN + 30, legend_y))
        
        pygame.draw.rect(screen, RED, (MARGIN + 120, legend_y, 20, 20))
        legend_text = small_font.render("End", True, WHITE)
        screen.blit(legend_text, (MARGIN + 150, legend_y))
        
        pygame.draw.rect(screen, BLUE, (MARGIN + 230, legend_y, 20, 20))
        legend_text = small_font.render("Visited", True, WHITE)
        screen.blit(legend_text, (MARGIN + 260, legend_y))
        
        pygame.draw.rect(screen, GREEN, (MARGIN + 360, legend_y, 20, 20))
        legend_text = small_font.render("Final Path", True, WHITE)
        screen.blit(legend_text, (MARGIN + 390, legend_y))
        
        pygame.display.flip()
        
        if animating and current_step < max_steps:
            current_step += 1
            clock.tick(30)  # Animation speed
        elif current_step >= max_steps:
            animating = False
        else:
            clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()