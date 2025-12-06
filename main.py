import pygame
import sys
from collections import deque
import random
import heapq

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1500, 900
MAZE_SIZE = 20  # Reduced to fit 4 mazes
CELL_SIZE = 15  # Slightly smaller cells
MARGIN = 30
MAZE_SPACING = 40  # Space between mazes
TOP_PANEL_HEIGHT = 200
BUTTON_WIDTH, BUTTON_HEIGHT = 100, 40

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

def astar(maze, start, end):
    """A* algorithm returning visited order and path"""
    rows, cols = len(maze), len(maze[0])
    
    def heuristic(pos):
        # Manhattan distance
        return abs(pos[0] - end[0]) + abs(pos[1] - end[1])
    
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {start: None}
    g_score = {start: 0}
    f_score = {start: heuristic(start)}
    order = []
    
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    
    while open_set:
        _, current = heapq.heappop(open_set)
        
        if current in order:
            continue
            
        order.append(current)
        
        if current == end:
            path = []
            curr = end
            while curr:
                path.append(curr)
                curr = came_from[curr]
            return order, path[::-1]
        
        x, y = current
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            neighbor = (nx, ny)
            
            if (0 <= nx < cols and 0 <= ny < rows and maze[ny][nx] == 0):
                tentative_g_score = g_score[current] + 1
                
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + heuristic(neighbor)
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))
    
    return order, []

def hill_climbing(maze, start, end):
    """Hill Climbing algorithm returning visited order and path (greedy best-first)
    
    Hill Climbing is a GREEDY algorithm that always moves to the neighbor that appears
    closest to the goal (based on heuristic). Unlike A*, it doesn't consider the cost
    to reach the current position, only the estimated distance to the goal.
    
    Key difference from other algorithms:
    - BFS: Explores all neighbors level by level (complete, finds shortest path)
    - DFS: Explores deeply in one direction before backtracking (complete, not optimal)
    - A*: Considers both path cost + heuristic (complete, optimal with good heuristic)
    - Hill Climbing: Only considers heuristic (greedy, fast but can get stuck in local optima)
    """
    rows, cols = len(maze), len(maze[0])
    
    def heuristic(pos):
        # Manhattan distance
        return abs(pos[0] - end[0]) + abs(pos[1] - end[1])
    
    open_set = []
    heapq.heappush(open_set, (heuristic(start), start))
    visited = set()
    parent = {start: None}
    order = []
    
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    
    while open_set:
        _, current = heapq.heappop(open_set)
        
        if current in visited:
            continue
            
        visited.add(current)
        order.append(current)
        
        if current == end:
            path = []
            curr = end
            while curr:
                path.append(curr)
                curr = parent[curr]
            return order, path[::-1]
        
        x, y = current
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            neighbor = (nx, ny)
            
            if (0 <= nx < cols and 0 <= ny < rows and 
                maze[ny][nx] == 0 and neighbor not in visited):
                if neighbor not in parent:
                    parent[neighbor] = current
                    heapq.heappush(open_set, (heuristic(neighbor), neighbor))
    
    return order, []

def draw_button(x, y, width, height, text, color, hover=False):
    """Draw a button and return its rect"""
    # Ensure color values are clamped to 0-255
    if hover:
        button_color = (min(255, color[0] + 30), min(255, color[1] + 30), min(255, color[2] + 30))
    else:
        button_color = color
    
    button_rect = pygame.Rect(x, y, width, height)
    pygame.draw.rect(screen, button_color, button_rect, border_radius=5)
    pygame.draw.rect(screen, WHITE, button_rect, 2, border_radius=5)
    
    text_surface = small_font.render(text, True, WHITE)
    text_x = x + (width - text_surface.get_width()) // 2
    text_y = y + (height - text_surface.get_height()) // 2
    screen.blit(text_surface, (text_x, text_y))
    
    return button_rect

def draw_maze(maze, x_offset, y_offset, visited_cells, path_cells, current_idx, title, finished, path_length):
    """Draw maze with visited cells and path"""
    # Draw title
    title_surface = small_font.render(title, True, WHITE)
    screen.blit(title_surface, (x_offset + MAZE_SIZE * CELL_SIZE // 2 - title_surface.get_width() // 2, y_offset - 30))
    
    # Draw path length when finished
    if finished and path_length > 0:
        path_surface = small_font.render(f"✓ Path: {path_length}", True, GREEN)
        screen.blit(path_surface, (x_offset, y_offset + MAZE_SIZE * CELL_SIZE + 10))
    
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

def draw_top_stats(algo_name, x_pos, time_elapsed, block_count, finished, color):
    """Draw live statistics at the top of screen"""
    # Algorithm name
    name_surface = font.render(algo_name, True, WHITE)
    screen.blit(name_surface, (x_pos, 20))
    
    # Timer - Large and prominent
    time_color = YELLOW if finished else CYAN
    timer_text = f"⏱️ {time_elapsed:.2f}s"
    time_surface = large_font.render(timer_text, True, time_color)
    screen.blit(time_surface, (x_pos, 60))
    
    # Block counter - Large and live
    counter_color = color if not finished else LIGHT_GRAY
    counter_text = f"📊 {block_count}"
    counter_surface = large_font.render(counter_text, True, counter_color)
    screen.blit(counter_surface, (x_pos, 115))
    
    # Status
    if finished:
        status_surface = small_font.render("✓ COMPLETE", True, GREEN)
        screen.blit(status_surface, (x_pos, 170))

def main():
    maze = generate_maze(MAZE_SIZE)
    start = (0, 0)
    end = (MAZE_SIZE-1, MAZE_SIZE-1)
    
    bfs_order, bfs_path = bfs(maze, start, end)
    dfs_order, dfs_path = dfs(maze, start, end)
    astar_order, astar_path = astar(maze, start, end)
    hill_order, hill_path = hill_climbing(maze, start, end)
    
    running = True
    animating = False
    current_step = 0
    max_steps = max(len(bfs_order), len(dfs_order), len(astar_order), len(hill_order))
    
    # Timing
    start_time = 0
    bfs_finish_time = 0
    dfs_finish_time = 0
    astar_finish_time = 0
    hill_finish_time = 0
    
    # Track completion state
    all_finished = False
    
    # Show instruction
    show_instruction = True
    
    # Mouse hover state
    mouse_pos = (0, 0)
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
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
                    astar_order, astar_path = astar(maze, start, end)
                    hill_order, hill_path = hill_climbing(maze, start, end)
                    current_step = 0
                    max_steps = max(len(bfs_order), len(dfs_order), len(astar_order), len(hill_order))
                    animating = False
                    show_instruction = True
                    bfs_finish_time = 0
                    dfs_finish_time = 0
                    astar_finish_time = 0
                    hill_finish_time = 0
                    all_finished = False
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Check button click
                exit_rect = pygame.Rect(WIDTH - BUTTON_WIDTH - 20, 20, BUTTON_WIDTH, BUTTON_HEIGHT)
                
                if exit_rect.collidepoint(mouse_pos):
                    running = False
        
        screen.fill(BLACK)
        
        # Calculate visited cells based on animation progress
        bfs_current = min(current_step, len(bfs_order))
        dfs_current = min(current_step, len(dfs_order))
        astar_current = min(current_step, len(astar_order))
        hill_current = min(current_step, len(hill_order))
        
        # Calculate REAL elapsed time based on actual clock time
        if start_time > 0:
            current_time = pygame.time.get_ticks() / 1000.0
            
            # Check if finished and record finish time
            if bfs_current >= len(bfs_order) and bfs_finish_time == 0 and animating:
                bfs_finish_time = current_time
            if dfs_current >= len(dfs_order) and dfs_finish_time == 0 and animating:
                dfs_finish_time = current_time
            if astar_current >= len(astar_order) and astar_finish_time == 0 and animating:
                astar_finish_time = current_time
            if hill_current >= len(hill_order) and hill_finish_time == 0 and animating:
                hill_finish_time = current_time
            
            # Use finish time if available, otherwise use current time (keeps updating until finished)
            bfs_time = (bfs_finish_time - start_time) if bfs_finish_time > 0 else (current_time - start_time)
            dfs_time = (dfs_finish_time - start_time) if dfs_finish_time > 0 else (current_time - start_time)
            astar_time = (astar_finish_time - start_time) if astar_finish_time > 0 else (current_time - start_time)
            hill_time = (hill_finish_time - start_time) if hill_finish_time > 0 else (current_time - start_time)
        else:
            bfs_time = 0
            dfs_time = 0
            astar_time = 0
            hill_time = 0
        
        # Check if all finished (keep this state permanently)
        if (bfs_current >= len(bfs_order) and dfs_current >= len(dfs_order) and 
            astar_current >= len(astar_order) and hill_current >= len(hill_order)):
            all_finished = True
        
        # Draw separator line between top panel and graphs
        pygame.draw.line(screen, LIGHT_GRAY, (0, TOP_PANEL_HEIGHT), (WIDTH, TOP_PANEL_HEIGHT), 2)
        
        # DRAW TOP STATISTICS - Live counters for all algorithms
        col_width = WIDTH // 4
        draw_top_stats("BFS", MARGIN, bfs_time, bfs_current, bfs_current >= len(bfs_order), BLUE)
        draw_top_stats("DFS", col_width + MARGIN, dfs_time, dfs_current, dfs_current >= len(dfs_order), BLUE)
        draw_top_stats("A*", 2 * col_width + MARGIN, astar_time, astar_current, astar_current >= len(astar_order), CYAN)
        draw_top_stats("Hill Climb", 3 * col_width + MARGIN, hill_time, hill_current, hill_current >= len(hill_order), GREEN)
        
        # Determine if paths should be shown
        bfs_show_path = [] if bfs_current < len(bfs_order) else bfs_path
        dfs_show_path = [] if dfs_current < len(dfs_order) else dfs_path
        astar_show_path = [] if astar_current < len(astar_order) else astar_path
        hill_show_path = [] if hill_current < len(hill_order) else hill_path
        
        # Calculate positions for mazes at BOTTOM with proper spacing
        maze_y_offset = TOP_PANEL_HEIGHT + 50
        maze_width = MAZE_SIZE * CELL_SIZE
        total_width = maze_width * 4 + MAZE_SPACING * 3
        start_x = (WIDTH - total_width) // 2
        
        # Draw all four mazes with equal spacing
        draw_maze(maze, start_x, maze_y_offset, bfs_order, bfs_show_path, bfs_current, 
                 "BFS", bfs_current >= len(bfs_order), len(bfs_path))
        
        draw_maze(maze, start_x + maze_width + MAZE_SPACING, maze_y_offset, 
                 dfs_order, dfs_show_path, dfs_current,
                 "DFS", dfs_current >= len(dfs_order), len(dfs_path))
        
        draw_maze(maze, start_x + 2 * (maze_width + MAZE_SPACING), maze_y_offset, 
                 astar_order, astar_show_path, astar_current,
                 "A*", astar_current >= len(astar_order), len(astar_path))
        
        draw_maze(maze, start_x + 3 * (maze_width + MAZE_SPACING), maze_y_offset, 
                 hill_order, hill_show_path, hill_current,
                 "Hill Climb", hill_current >= len(hill_order), len(hill_path))
        
        # Draw EXIT button at top right only
        exit_rect = pygame.Rect(WIDTH - BUTTON_WIDTH - 20, 20, BUTTON_WIDTH, BUTTON_HEIGHT)
        draw_button(exit_rect.x, exit_rect.y, BUTTON_WIDTH, BUTTON_HEIGHT, 
                   "EXIT", RED, exit_rect.collidepoint(mouse_pos))
        
        # Draw instructions
        if show_instruction:
            instruction = small_font.render("Press SPACE to start | Press R to reset | Press ESC or EXIT button to quit", True, WHITE)
            screen.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, HEIGHT - 30))
        # Draw instructions
        if show_instruction:
            instruction = font.render("Press SPACE to start | Press R to reset", True, WHITE)
            screen.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, HEIGHT - 30))
        
        # Draw comparison stats when all are finished - STAYS VISIBLE PERMANENTLY
        if all_finished:
            stats_y = HEIGHT - 120
            
            # Find fastest algorithm
            times = [
                ("BFS", bfs_finish_time),
                ("DFS", dfs_finish_time),
                ("A*", astar_finish_time),
                ("Hill Climb", hill_finish_time)
            ]
            times_sorted = sorted(times, key=lambda x: x[1])
            fastest = times_sorted[0]
            
            winner_text = small_font.render(f"🏆 {fastest[0]} was fastest! Time: {(fastest[1] - start_time):.3f}s", True, GREEN)
            screen.blit(winner_text, (WIDTH // 2 - winner_text.get_width() // 2, stats_y))
            
            # Efficiency summary
            efficiency = f"Visited - BFS: {len(bfs_order)} | DFS: {len(dfs_order)} | A*: {len(astar_order)} | Hill: {len(hill_order)}"
            eff_surface = small_font.render(efficiency, True, CYAN)
            screen.blit(eff_surface, (WIDTH // 2 - eff_surface.get_width() // 2, stats_y + 30))
            
            # Path lengths
            paths = f"Paths - BFS: {len(bfs_path)} | DFS: {len(dfs_path)} | A*: {len(astar_path)} | Hill: {len(hill_path)}"
            path_surface = small_font.render(paths, True, YELLOW)
            screen.blit(path_surface, (WIDTH // 2 - path_surface.get_width() // 2, stats_y + 60))
        
        # Draw legend
        legend_y = HEIGHT - 40
        legend_x = MARGIN
        pygame.draw.rect(screen, YELLOW, (legend_x, legend_y, 15, 15))
        legend_text = small_font.render("Start", True, WHITE)
        screen.blit(legend_text, (legend_x + 20, legend_y - 2))
        
        legend_x += 100
        pygame.draw.rect(screen, RED, (legend_x, legend_y, 15, 15))
        legend_text = small_font.render("End", True, WHITE)
        screen.blit(legend_text, (legend_x + 20, legend_y - 2))
        
        legend_x += 80
        pygame.draw.rect(screen, BLUE, (legend_x, legend_y, 15, 15))
        legend_text = small_font.render("Visited", True, WHITE)
        screen.blit(legend_text, (legend_x + 20, legend_y - 2))
        
        legend_x += 100
        pygame.draw.rect(screen, GREEN, (legend_x, legend_y, 15, 15))
        legend_text = small_font.render("Path", True, WHITE)
        screen.blit(legend_text, (legend_x + 20, legend_y - 2))
        
        legend_x += 80
        pygame.draw.rect(screen, GRAY, (legend_x, legend_y, 15, 15))
        legend_text = small_font.render("Wall", True, WHITE)
        screen.blit(legend_text, (legend_x + 20, legend_y - 2))
        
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