import pygame
import sys
import random
import heapq
from collections import defaultdict

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1400, 800
NODE_RADIUS = 15
TOP_PANEL_HEIGHT = 12
BUTTON_WIDTH, BUTTON_HEIGHT = 100, 35

# Colors
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
BLUE = (66, 135, 245)
GREEN = (76, 175, 80)
RED = (244, 67, 54)
YELLOW = (255, 235, 59)
CYAN = (0, 255, 255)
GRAY = (60, 60, 60)
LIGHT_GRAY = (150, 150, 150)
ORANGE = (255, 152, 0)
PURPLE = (156, 39, 176)
PINK = (233, 30, 99)

# Create screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dijkstra vs Bellman-Ford vs Floyd-Warshall")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)
small_font = pygame.font.Font(None, 20)
large_font = pygame.font.Font(None, 42)
input_font = pygame.font.Font(None, 28)

class Graph:
    def __init__(self, nodes, edges, directed=False):
        self.nodes = nodes
        self.edges = edges
        self.num_nodes = len(nodes)
        self.directed = directed
        
        self.adj = defaultdict(list)
        for u, v, w in edges:
            self.adj[u].append((v, w))
            if not directed:
                self.adj[v].append((u, w))

def generate_random_graph(num_nodes, directed=False, allow_negative=False):
    nodes = []
    margin = 40
    graph_width = (WIDTH - 2 * margin) // 3
    
    # Calculate grid dimensions for simple dot pattern
    cols = int((num_nodes ** 0.5) + 0.5)
    rows = (num_nodes + cols - 1) // cols
    
    # Center the graph
    center_x = margin + graph_width // 2
    center_y = (TOP_PANEL_HEIGHT + HEIGHT - 40) // 2
    
    # Spacing between nodes
    spacing_x = min(graph_width - 80, 180) // max(cols - 1, 1) if cols > 1 else 0
    spacing_y = min((HEIGHT - TOP_PANEL_HEIGHT - 100), 400) // max(rows - 1, 1) if rows > 1 else 0
    
    # Calculate starting position to center the grid
    start_x = center_x - ((cols - 1) * spacing_x) // 2
    start_y = center_y - ((rows - 1) * spacing_y) // 2
    
    # Create nodes in grid pattern
    for i in range(num_nodes):
        row = i // cols
        col = i % cols
        x = start_x + col * spacing_x
        y = start_y + row * spacing_y
        nodes.append((x, y))
    
    edges = []
    
    # Connect adjacent nodes horizontally
    for i in range(num_nodes):
        row = i // cols
        col = i % cols
        
        # Right neighbor
        if col < cols - 1 and i + 1 < num_nodes:
            weight = random.randint(1, 8) if not allow_negative else random.randint(-2, 8)
            edges.append((i, i + 1, weight))
        
        # Bottom neighbor
        if row < rows - 1 and i + cols < num_nodes:
            weight = random.randint(1, 8) if not allow_negative else random.randint(-2, 8)
            edges.append((i, i + cols, weight))
    
    # Add some diagonal connections for variety
    num_diagonals = min(2, num_nodes // 3)
    added = 0
    attempts = 0
    while added < num_diagonals and attempts < 30:
        i = random.randint(0, num_nodes - 1)
        row = i // cols
        col = i % cols
        
        # Try diagonal connections
        diag_targets = []
        if col < cols - 1 and row < rows - 1 and i + cols + 1 < num_nodes:
            diag_targets.append(i + cols + 1)  # Bottom-right
        if col > 0 and row < rows - 1 and i + cols - 1 >= 0:
            diag_targets.append(i + cols - 1)  # Bottom-left
        
        if diag_targets:
            target = random.choice(diag_targets)
            exists = any((i == e[0] and target == e[1]) or 
                        (not directed and target == e[0] and i == e[1]) for e in edges)
            if not exists:
                weight = random.randint(2, 10) if not allow_negative else random.randint(-2, 10)
                edges.append((i, target, weight))
                added += 1
        
        attempts += 1
    
    return Graph(nodes, edges, directed)

def dijkstra(graph, start, end):
    dist = {i: float('inf') for i in range(graph.num_nodes)}
    dist[start] = 0
    parent = {i: None for i in range(graph.num_nodes)}
    visited = set()
    order = []
    
    pq = [(0, start)]
    
    while pq:
        d, u = heapq.heappop(pq)
        
        if u in visited:
            continue
        
        visited.add(u)
        order.append(u)
        
        if u == end:
            break
        
        for v, w in graph.adj[u]:
            if v not in visited and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                parent[v] = u
                heapq.heappush(pq, (dist[v], v))
    
    path = []
    if dist[end] != float('inf'):
        curr = end
        while curr is not None:
            path.append(curr)
            curr = parent[curr]
        path.reverse()
    
    return order, path, dist[end]

def bellman_ford(graph, start, end):
    dist = {i: float('inf') for i in range(graph.num_nodes)}
    dist[start] = 0
    parent = {i: None for i in range(graph.num_nodes)}
    order = []
    
    for iteration in range(graph.num_nodes - 1):
        updated = False
        for u, v, w in graph.edges:
            if u not in order and dist[u] != float('inf'):
                order.append(u)
            
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                parent[v] = u
                updated = True
                if v not in order:
                    order.append(v)
            
            if not graph.directed:
                if dist[v] + w < dist[u]:
                    dist[u] = dist[v] + w
                    parent[u] = v
                    updated = True
                    if u not in order:
                        order.append(u)
        
        if not updated:
            break
    
    path = []
    if dist[end] != float('inf'):
        curr = end
        while curr is not None:
            path.append(curr)
            curr = parent[curr]
        path.reverse()
    
    return order, path, dist[end]

def floyd_warshall(graph, start, end):
    n = graph.num_nodes
    dist = [[float('inf')] * n for _ in range(n)]
    parent = [[None] * n for _ in range(n)]
    order = []
    
    for i in range(n):
        dist[i][i] = 0
    
    for u, v, w in graph.edges:
        dist[u][v] = w
        parent[u][v] = u
        if not graph.directed:
            dist[v][u] = w
            parent[v][u] = v
    
    for k in range(n):
        order.append(k)
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
                    parent[i][j] = parent[k][j]
    
    path = []
    if dist[start][end] != float('inf'):
        curr = end
        while curr != start:
            path.append(curr)
            curr = parent[start][curr]
            if curr is None:
                path = []
                break
        path.append(start)
        path.reverse()
    
    return order, path, dist[start][end]

def draw_graph(graph, x_offset, y_offset, visited_nodes, path, current_node, title, finished, distance):
    title_surface = small_font.render(title, True, WHITE)
    screen.blit(title_surface, (x_offset + 100, y_offset - 35))
    
    if finished:
        if distance == float('inf'):
            dist_text = "No path"
            color = RED
        else:
            dist_text = f"Dist: {distance}"
            color = GREEN
        dist_surface = small_font.render(dist_text, True, color)
        screen.blit(dist_surface, (x_offset + 100, y_offset - 15))
    
    for u, v, w in graph.edges:
        x1, y1 = graph.nodes[u]
        x2, y2 = graph.nodes[v]
        x1_off, y1_off = x1 + x_offset, y1 + y_offset
        x2_off, y2_off = x2 + x_offset, y2 + y_offset
        
        in_path = False
        for i in range(len(path) - 1):
            if (path[i] == u and path[i+1] == v) or (not graph.directed and path[i] == v and path[i+1] == u):
                in_path = True
                break
        
        color = GREEN if in_path else GRAY
        thickness = 3 if in_path else 1
        
        pygame.draw.line(screen, color, (x1_off, y1_off), (x2_off, y2_off), thickness)
        
        if graph.directed:
            dx, dy = x2_off - x1_off, y2_off - y1_off
            length = (dx**2 + dy**2) ** 0.5
            if length > 0:
                dx, dy = dx / length, dy / length
                arrow_x = x2_off - dx * NODE_RADIUS - dx * 8
                arrow_y = y2_off - dy * NODE_RADIUS - dy * 8
                perp_x, perp_y = -dy, dx
                
                pygame.draw.polygon(screen, color, [
                    (arrow_x, arrow_y),
                    (arrow_x - dx * 8 + perp_x * 4, arrow_y - dy * 8 + perp_y * 4),
                    (arrow_x - dx * 8 - perp_x * 4, arrow_y - dy * 8 - perp_y * 4)
                ])
        
        mid_x = (x1_off + x2_off) // 2
        mid_y = (y1_off + y2_off) // 2
        weight_color = WHITE if in_path else LIGHT_GRAY
        weight_surface = small_font.render(str(w), True, weight_color)
        text_rect = weight_surface.get_rect(center=(mid_x, mid_y))
        pygame.draw.rect(screen, BLACK, text_rect.inflate(6, 3))
        screen.blit(weight_surface, text_rect)
    
    for i, (x, y) in enumerate(graph.nodes):
        x_off, y_off = x + x_offset, y + y_offset
        
        if i == current_node and not finished:
            color = YELLOW
        elif i in path and finished:
            color = GREEN
        elif i in visited_nodes:
            color = CYAN
        else:
            color = WHITE
        
        pygame.draw.circle(screen, color, (x_off, y_off), NODE_RADIUS)
        pygame.draw.circle(screen, BLACK, (x_off, y_off), NODE_RADIUS - 2)
        
        label = small_font.render(str(i), True, BLACK if color in [YELLOW, CYAN, WHITE] else WHITE)
        label_rect = label.get_rect(center=(x_off, y_off))
        screen.blit(label, label_rect)

def draw_top_stats(algo_name, x_pos, time_elapsed, nodes_processed, finished, color):
    name_surface = small_font.render(algo_name, True, WHITE)
    screen.blit(name_surface, (x_pos, 10))
    
    time_color = YELLOW if finished else CYAN
    timer_text = f"⏱️ {time_elapsed:.2f}s"
    time_surface = font.render(timer_text, True, time_color)
    screen.blit(time_surface, (x_pos, 32))
    
    counter_color = color if not finished else LIGHT_GRAY
    counter_text = f"📊 {nodes_processed}"
    counter_surface = font.render(counter_text, True, counter_color)
    screen.blit(counter_surface, (x_pos, 65))
    
    if finished:
        status_surface = small_font.render("✓ DONE", True, GREEN)
        screen.blit(status_surface, (x_pos, 95))

def draw_button(x, y, width, height, text, color, hover=False):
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

def input_screen():
    running = True
    
    num_nodes_input = ""
    start_node_input = ""
    end_node_input = ""
    directed = False
    allow_negative = False
    
    input_active = "nodes"
    error_message = ""
    
    mouse_pos = (0, 0)
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        screen.fill(BLACK)
        
        title = large_font.render("Shortest Path Visualization Setup", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))
        
        nodes_label = font.render("Number of nodes (4-12):", True, WHITE)
        screen.blit(nodes_label, (WIDTH // 2 - 300, 150))
        
        nodes_box = pygame.Rect(WIDTH // 2 + 50, 145, 100, 40)
        pygame.draw.rect(screen, CYAN if input_active == "nodes" else GRAY, nodes_box, 2)
        nodes_text = input_font.render(num_nodes_input, True, WHITE)
        screen.blit(nodes_text, (nodes_box.x + 10, nodes_box.y + 8))
        
        start_label = font.render("Start node:", True, WHITE)
        screen.blit(start_label, (WIDTH // 2 - 300, 220))
        
        start_box = pygame.Rect(WIDTH // 2 + 50, 215, 100, 40)
        pygame.draw.rect(screen, CYAN if input_active == "start" else GRAY, start_box, 2)
        start_text = input_font.render(start_node_input, True, WHITE)
        screen.blit(start_text, (start_box.x + 10, start_box.y + 8))
        
        end_label = font.render("End node:", True, WHITE)
        screen.blit(end_label, (WIDTH // 2 - 300, 290))
        
        end_box = pygame.Rect(WIDTH // 2 + 50, 285, 100, 40)
        pygame.draw.rect(screen, CYAN if input_active == "end" else GRAY, end_box, 2)
        end_text = input_font.render(end_node_input, True, WHITE)
        screen.blit(end_text, (end_box.x + 10, end_box.y + 8))
        
        directed_box = pygame.Rect(WIDTH // 2 - 300, 370, 30, 30)
        pygame.draw.rect(screen, CYAN if directed else GRAY, directed_box, 2)
        if directed:
            pygame.draw.line(screen, GREEN, (directed_box.x + 5, directed_box.y + 15), 
                           (directed_box.x + 12, directed_box.y + 22), 3)
            pygame.draw.line(screen, GREEN, (directed_box.x + 12, directed_box.y + 22), 
                           (directed_box.x + 25, directed_box.y + 8), 3)
        
        directed_label = font.render("Directed graph", True, WHITE)
        screen.blit(directed_label, (WIDTH // 2 - 255, 372))
        
        negative_box = pygame.Rect(WIDTH // 2 - 300, 420, 30, 30)
        pygame.draw.rect(screen, CYAN if allow_negative else GRAY, negative_box, 2)
        if allow_negative:
            pygame.draw.line(screen, GREEN, (negative_box.x + 5, negative_box.y + 15), 
                           (negative_box.x + 12, negative_box.y + 22), 3)
            pygame.draw.line(screen, GREEN, (negative_box.x + 12, negative_box.y + 22), 
                           (negative_box.x + 25, negative_box.y + 8), 3)
        
        negative_label = font.render("Allow negative weights", True, WHITE)
        screen.blit(negative_label, (WIDTH // 2 - 255, 422))
        
        negative_info = small_font.render("(Dijkstra cannot handle negative weights)", True, ORANGE)
        screen.blit(negative_info, (WIDTH // 2 - 255, 455))
        
        start_btn = pygame.Rect(WIDTH // 2 - 75, 520, 150, 50)
        start_hover = start_btn.collidepoint(mouse_pos)
        pygame.draw.rect(screen, GREEN if start_hover else BLUE, start_btn, border_radius=5)
        pygame.draw.rect(screen, WHITE, start_btn, 2, border_radius=5)
        start_btn_text = font.render("START", True, WHITE)
        screen.blit(start_btn_text, (start_btn.centerx - start_btn_text.get_width() // 2, 
                                     start_btn.centery - start_btn_text.get_height() // 2))
        
        if error_message:
            error_surf = small_font.render(error_message, True, RED)
            screen.blit(error_surf, (WIDTH // 2 - error_surf.get_width() // 2, 600))
        
        inst = small_font.render("Click TAB to switch fields | Click checkboxes to toggle", True, LIGHT_GRAY)
        screen.blit(inst, (WIDTH // 2 - inst.get_width() // 2, HEIGHT - 50))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if nodes_box.collidepoint(mouse_pos):
                    input_active = "nodes"
                elif start_box.collidepoint(mouse_pos):
                    input_active = "start"
                elif end_box.collidepoint(mouse_pos):
                    input_active = "end"
                elif directed_box.collidepoint(mouse_pos):
                    directed = not directed
                elif negative_box.collidepoint(mouse_pos):
                    allow_negative = not allow_negative
                elif start_btn.collidepoint(mouse_pos):
                    try:
                        n = int(num_nodes_input)
                        s = int(start_node_input)
                        e = int(end_node_input)
                        
                        if not (4 <= n <= 12):
                            error_message = "Nodes must be between 4 and 12"
                        elif not (0 <= s < n and 0 <= e < n):
                            error_message = f"Start/End must be between 0 and {n-1}"
                        elif s == e:
                            error_message = "Start and End must be different"
                        else:
                            return generate_random_graph(n, directed, allow_negative), s, e
                    except:
                        error_message = "Please fill all fields with valid numbers"
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_TAB:
                    if input_active == "nodes":
                        input_active = "start"
                    elif input_active == "start":
                        input_active = "end"
                    else:
                        input_active = "nodes"
                
                elif event.key == pygame.K_BACKSPACE:
                    if input_active == "nodes":
                        num_nodes_input = num_nodes_input[:-1]
                    elif input_active == "start":
                        start_node_input = start_node_input[:-1]
                    elif input_active == "end":
                        end_node_input = end_node_input[:-1]
                    error_message = ""
                
                elif event.key == pygame.K_RETURN:
                    try:
                        n = int(num_nodes_input)
                        s = int(start_node_input)
                        e = int(end_node_input)
                        
                        if not (4 <= n <= 12):
                            error_message = "Nodes must be between 4 and 12"
                        elif not (0 <= s < n and 0 <= e < n):
                            error_message = f"Start/End must be between 0 and {n-1}"
                        elif s == e:
                            error_message = "Start and End must be different"
                        else:
                            return generate_random_graph(n, directed, allow_negative), s, e
                    except:
                        error_message = "Please fill all fields with valid numbers"
                
                elif event.unicode.isdigit():
                    if input_active == "nodes" and len(num_nodes_input) < 2:
                        num_nodes_input += event.unicode
                    elif input_active == "start" and len(start_node_input) < 2:
                        start_node_input += event.unicode
                    elif input_active == "end" and len(end_node_input) < 2:
                        end_node_input += event.unicode
                    error_message = ""
        
        pygame.display.flip()
        clock.tick(60)

def main():
    graph, start_node, end_node = input_screen()
    
    dijkstra_order, dijkstra_path, dijkstra_dist = dijkstra(graph, start_node, end_node)
    bellman_order, bellman_path, bellman_dist = bellman_ford(graph, start_node, end_node)
    floyd_order, floyd_path, floyd_dist = floyd_warshall(graph, start_node, end_node)
    
    n = graph.num_nodes
    e = len(graph.edges)
    
    dijkstra_complexity = e * (n ** 0.5)
    bellman_complexity = n * e * 1.5
    floyd_complexity = (n ** 3) * 2
    
    base_time = 0.15
    dijkstra_delay = base_time
    bellman_delay = base_time * (bellman_complexity / dijkstra_complexity)
    floyd_delay = base_time * (floyd_complexity / dijkstra_complexity)
    
    running = True
    animating = False
    current_step = 0
    max_steps = max(len(dijkstra_order), len(bellman_order), len(floyd_order))
    
    start_time = 0
    dijkstra_time = 0
    bellman_time = 0
    floyd_time = 0
    dijkstra_finished = False
    bellman_finished = False
    floyd_finished = False
    
    all_finished = False
    show_instruction = True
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
                    graph, start_node, end_node = input_screen()
                    dijkstra_order, dijkstra_path, dijkstra_dist = dijkstra(graph, start_node, end_node)
                    bellman_order, bellman_path, bellman_dist = bellman_ford(graph, start_node, end_node)
                    floyd_order, floyd_path, floyd_dist = floyd_warshall(graph, start_node, end_node)
                    
                    n = graph.num_nodes
                    e = len(graph.edges)
                    dijkstra_complexity = e * (n ** 0.5)
                    bellman_complexity = n * e * 1.5
                    floyd_complexity = (n ** 3) * 2
                    dijkstra_delay = base_time
                    bellman_delay = base_time * (bellman_complexity / dijkstra_complexity)
                    floyd_delay = base_time * (floyd_complexity / dijkstra_complexity)
                    
                    current_step = 0
                    max_steps = max(len(dijkstra_order), len(bellman_order), len(floyd_order))
                    animating = False
                    show_instruction = True
                    dijkstra_time = 0
                    bellman_time = 0
                    floyd_time = 0
                    dijkstra_finished = False
                    bellman_finished = False
                    floyd_finished = False
                    all_finished = False
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                exit_rect = pygame.Rect(WIDTH - BUTTON_WIDTH - 20, 15, BUTTON_WIDTH, BUTTON_HEIGHT)
                if exit_rect.collidepoint(mouse_pos):
                    running = False
        
        screen.fill(BLACK)
        
        dijkstra_current = min(current_step, len(dijkstra_order))
        bellman_current = min(int(current_step * (bellman_delay / dijkstra_delay)), len(bellman_order))
        floyd_current = min(int(current_step * (floyd_delay / dijkstra_delay)), len(floyd_order))
        
        if animating and start_time > 0:
            if dijkstra_current < len(dijkstra_order):
                dijkstra_time += dijkstra_delay / 60.0
            elif not dijkstra_finished:
                dijkstra_finished = True
            
            if bellman_current < len(bellman_order):
                bellman_time += bellman_delay / 60.0
            elif not bellman_finished:
                bellman_finished = True
            
            if floyd_current < len(floyd_order):
                floyd_time += floyd_delay / 60.0
            elif not floyd_finished:
                floyd_finished = True
        
        if (dijkstra_current >= len(dijkstra_order) and 
            bellman_current >= len(bellman_order) and 
            floyd_current >= len(floyd_order)):
            all_finished = True
        
        pygame.draw.line(screen, LIGHT_GRAY, (0, TOP_PANEL_HEIGHT), (WIDTH, TOP_PANEL_HEIGHT), 2)
        pygame.draw.line(screen, LIGHT_GRAY, (WIDTH // 3, TOP_PANEL_HEIGHT), (WIDTH // 3, HEIGHT), 2)
        pygame.draw.line(screen, LIGHT_GRAY, (2 * WIDTH // 3, TOP_PANEL_HEIGHT), (2 * WIDTH // 3, HEIGHT), 2)
        
        col_width = WIDTH // 3
        draw_top_stats("Dijkstra", 50, dijkstra_time, dijkstra_current, 
                      dijkstra_current >= len(dijkstra_order), BLUE)
        draw_top_stats("Bellman-Ford", col_width + 30, bellman_time, bellman_current, 
                      bellman_current >= len(bellman_order), PURPLE)
        draw_top_stats("Floyd-Warshall", 2 * col_width + 15, floyd_time, floyd_current, 
                      floyd_current >= len(floyd_order), ORANGE)
        
        dijkstra_visited = dijkstra_order[:dijkstra_current]
        bellman_visited = bellman_order[:bellman_current]
        floyd_visited = floyd_order[:floyd_current]
        
        dijkstra_curr_node = dijkstra_order[dijkstra_current - 1] if dijkstra_current > 0 and dijkstra_current <= len(dijkstra_order) else None
        bellman_curr_node = bellman_order[bellman_current - 1] if bellman_current > 0 and bellman_current <= len(bellman_order) else None
        floyd_curr_node = floyd_order[floyd_current - 1] if floyd_current > 0 and floyd_current <= len(floyd_order) else None
        
        graph_y = TOP_PANEL_HEIGHT + 20
        
        draw_graph(graph, 10, graph_y, dijkstra_visited, 
                  dijkstra_path if dijkstra_current >= len(dijkstra_order) else [],
                  dijkstra_curr_node, "Dijkstra", 
                  dijkstra_current >= len(dijkstra_order), dijkstra_dist)
        
        draw_graph(graph, WIDTH // 3 + 10, graph_y, bellman_visited, 
                  bellman_path if bellman_current >= len(bellman_order) else [],
                  bellman_curr_node, "Bellman-Ford",
                  bellman_current >= len(bellman_order), bellman_dist)
        
        draw_graph(graph, 2 * WIDTH // 3 + 10, graph_y, floyd_visited, 
                  floyd_path if floyd_current >= len(floyd_order) else [],
                  floyd_curr_node, "Floyd-Warshall",
                  floyd_current >= len(floyd_order), floyd_dist)
        
        exit_rect = pygame.Rect(WIDTH - BUTTON_WIDTH - 20, 15, BUTTON_WIDTH, BUTTON_HEIGHT)
        draw_button(exit_rect.x, exit_rect.y, BUTTON_WIDTH, BUTTON_HEIGHT, 
                   "EXIT", RED, exit_rect.collidepoint(mouse_pos))
        
        if show_instruction:
            instruction = small_font.render("Press SPACE to start | Press R for new graph | Press ESC or EXIT to quit", True, WHITE)
            screen.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, HEIGHT - 20))
        
        if all_finished:
            stats_y = HEIGHT - 50
            
            times = [
                ("Dijkstra", dijkstra_time),
                ("Bellman-Ford", bellman_time),
                ("Floyd-Warshall", floyd_time)
            ]
            times_sorted = sorted(times, key=lambda x: x[1])
            fastest = times_sorted[0]
            
            winner_text = f"🏆 {fastest[0]} was fastest! Time: {fastest[1]:.2f}s"
            winner_surface = small_font.render(winner_text, True, GREEN)
            screen.blit(winner_surface, (WIDTH // 2 - winner_surface.get_width() // 2, stats_y))
            
            if dijkstra_dist == bellman_dist == floyd_dist:
                paths_text = f"All found same shortest distance: {dijkstra_dist}"
                color = CYAN
            else:
                paths_text = f"Distances: D={dijkstra_dist} | B={bellman_dist} | F={floyd_dist}"
                color = YELLOW
            
            paths_surface = small_font.render(paths_text, True, color)
            screen.blit(paths_surface, (WIDTH // 2 - paths_surface.get_width() // 2, stats_y + 22))
        
        pygame.display.flip()
        
        if animating and current_step < max_steps * 3:
            current_step += 1
            clock.tick(60)
        elif current_step >= max_steps * 3:
            animating = False
        else:
            clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()