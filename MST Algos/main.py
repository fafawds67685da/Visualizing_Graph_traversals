import pygame
import sys
import random
import heapq
from collections import defaultdict

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1400, 900
NODE_RADIUS = 25
TOP_PANEL_HEIGHT = 200
BUTTON_WIDTH, BUTTON_HEIGHT = 150, 50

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

# Create screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Kruskal vs Prim MST Comparison")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)
large_font = pygame.font.Font(None, 48)
input_font = pygame.font.Font(None, 32)

class Graph:
    def __init__(self, nodes, edges):
        self.nodes = nodes  # List of (x, y) positions
        self.edges = edges  # List of (node1, node2, weight)
        self.num_nodes = len(nodes)
    
    def get_sorted_edges(self):
        """Return edges sorted by weight for Kruskal"""
        return sorted(self.edges, key=lambda x: x[2])

class UnionFind:
    """Disjoint Set Union for Kruskal's algorithm"""
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
    
    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]
    
    def union(self, x, y):
        px, py = self.find(x), self.find(y)
        if px == py:
            return False
        if self.rank[px] < self.rank[py]:
            px, py = py, px
        self.parent[py] = px
        if self.rank[px] == self.rank[py]:
            self.rank[px] += 1
        return True

def generate_random_graph(num_nodes):
    """Generate a simple random connected graph with clean layout"""
    nodes = []
    margin = 100
    graph_width = (WIDTH - 2 * margin) // 2
    
    # Generate node positions in a GRID or CIRCLE layout for simplicity
    if num_nodes <= 6:
        # Grid layout for small graphs
        cols = min(3, num_nodes)
        rows = (num_nodes + cols - 1) // cols
        
        center_x = margin + graph_width // 2
        center_y = (TOP_PANEL_HEIGHT + HEIGHT - 100) // 2
        spacing_x = 150
        spacing_y = 150
        
        start_x = center_x - (cols - 1) * spacing_x // 2
        start_y = center_y - (rows - 1) * spacing_y // 2
        
        for i in range(num_nodes):
            row = i // cols
            col = i % cols
            x = start_x + col * spacing_x
            y = start_y + row * spacing_y
            nodes.append((x, y))
    else:
        # Circular layout for larger graphs
        center_x = margin + graph_width // 2
        center_y = (TOP_PANEL_HEIGHT + HEIGHT - 100) // 2
        radius = min(graph_width, HEIGHT - TOP_PANEL_HEIGHT - 200) // 3
        
        for i in range(num_nodes):
            angle = 2 * 3.14159 * i / num_nodes
            x = int(center_x + radius * 1.5 * pygame.math.Vector2(1, 0).rotate_rad(angle).x)
            y = int(center_y + radius * pygame.math.Vector2(0, 1).rotate_rad(angle).y)
            nodes.append((x, y))
    
    # Generate SIMPLE edges - fewer edges for cleaner visualization
    edges = []
    
    # Create a basic spanning tree (star or line)
    if num_nodes <= 5:
        # Line graph for very small graphs
        for i in range(num_nodes - 1):
            weight = random.randint(1, 15)
            edges.append((i, i + 1, weight))
    else:
        # Star or partial star for medium graphs
        for i in range(1, num_nodes):
            weight = random.randint(1, 15)
            edges.append((0, i, weight))
    
    # Add a FEW extra edges for interesting choices (not too many!)
    max_extra = min(3, num_nodes // 2)  # Much fewer extra edges
    num_extra = random.randint(1, max_extra)
    
    attempts = 0
    while len(edges) < num_nodes - 1 + num_extra and attempts < 50:
        n1 = random.randint(0, num_nodes - 1)
        n2 = random.randint(0, num_nodes - 1)
        if n1 != n2:
            # Check if edge already exists
            exists = any((min(n1, n2) == min(e[0], e[1]) and 
                         max(n1, n2) == max(e[0], e[1])) for e in edges)
            if not exists:
                weight = random.randint(1, 15)
                edges.append((n1, n2, weight))
        attempts += 1
    
    return Graph(nodes, edges)

def generate_custom_graph(num_nodes, edge_list):
    """Generate graph from custom edge list"""
    nodes = []
    margin = 100
    graph_width = (WIDTH - 2 * margin) // 2
    
    # Generate node positions in a circle for better visibility
    center_x = margin + graph_width // 2
    center_y = (TOP_PANEL_HEIGHT + HEIGHT - 100) // 2
    radius = min(graph_width, HEIGHT - TOP_PANEL_HEIGHT - 200) // 3
    
    for i in range(num_nodes):
        angle = 2 * 3.14159 * i / num_nodes
        x = int(center_x + radius * (1.5 if num_nodes > 8 else 1) * pygame.math.Vector2(1, 0).rotate_rad(angle).x)
        y = int(center_y + radius * pygame.math.Vector2(0, 1).rotate_rad(angle).y)
        nodes.append((x, y))
    
    return Graph(nodes, edge_list)

def kruskal_algorithm(graph):
    """Kruskal's algorithm - returns edges in order they're added"""
    sorted_edges = graph.get_sorted_edges()
    uf = UnionFind(graph.num_nodes)
    
    mst_edges = []
    edge_order = []  # Track order of consideration
    
    for edge in sorted_edges:
        u, v, weight = edge
        edge_order.append((edge, False))  # Mark as considered but not added
        
        if uf.union(u, v):
            mst_edges.append(edge)
            edge_order[-1] = (edge, True)  # Mark as added to MST
            
        if len(mst_edges) == graph.num_nodes - 1:
            break
    
    total_weight = sum(e[2] for e in mst_edges)
    return edge_order, mst_edges, total_weight

def prim_algorithm(graph, start_node=0):
    """Prim's algorithm - returns edges in order they're added"""
    visited = {start_node}
    edges_available = []
    
    # Add all edges from start node
    for u, v, weight in graph.edges:
        if u == start_node:
            heapq.heappush(edges_available, (weight, u, v))
        elif v == start_node:
            heapq.heappush(edges_available, (weight, v, u))
    
    mst_edges = []
    edge_order = []
    
    while edges_available and len(visited) < graph.num_nodes:
        weight, u, v = heapq.heappop(edges_available)
        
        if v in visited:
            edge_order.append(((u, v, weight), False))  # Rejected
            continue
        
        # Add edge to MST
        visited.add(v)
        mst_edges.append((u, v, weight))
        edge_order.append(((u, v, weight), True))  # Accepted
        
        # Add new edges from newly visited node
        for u2, v2, w2 in graph.edges:
            if u2 == v and v2 not in visited:
                heapq.heappush(edges_available, (w2, u2, v2))
            elif v2 == v and u2 not in visited:
                heapq.heappush(edges_available, (w2, v2, u2))
    
    total_weight = sum(e[2] for e in mst_edges)
    return edge_order, mst_edges, total_weight

def draw_graph(nodes, edges, mst_edges, current_edges, x_offset, title, finished, total_weight, current_edge=None, rejected_edges=None):
    """Draw graph with MST edges highlighted"""
    # Draw title
    title_surface = font.render(title, True, WHITE)
    screen.blit(title_surface, (x_offset + 250, TOP_PANEL_HEIGHT + 20))
    
    # Draw total weight when finished
    if finished:
        weight_text = f"Total Weight: {total_weight}"
        weight_surface = small_font.render(weight_text, True, GREEN)
        screen.blit(weight_surface, (x_offset + 250, TOP_PANEL_HEIGHT + 60))
    
    # Draw all edges (gray)
    for u, v, weight in edges:
        x1, y1 = nodes[u]
        x2, y2 = nodes[v]
        
        # Offset coordinates
        x1_off = x1 + x_offset
        x2_off = x2 + x_offset
        
        pygame.draw.line(screen, GRAY, (x1_off, y1), (x2_off, y2), 2)
        
        # Draw weight
        mid_x = (x1_off + x2_off) // 2
        mid_y = (y1 + y2) // 2
        weight_surface = small_font.render(str(weight), True, LIGHT_GRAY)
        
        # Background for weight text
        text_rect = weight_surface.get_rect(center=(mid_x, mid_y))
        pygame.draw.rect(screen, BLACK, text_rect.inflate(10, 5))
        screen.blit(weight_surface, text_rect)
    
    # Draw rejected edges (red X)
    if rejected_edges:
        for edge in rejected_edges:
            u, v, weight = edge
            x1, y1 = nodes[u]
            x2, y2 = nodes[v]
            x1_off = x1 + x_offset
            x2_off = x2 + x_offset
            
            pygame.draw.line(screen, RED, (x1_off, y1), (x2_off, y2), 3)
            # Draw X in the middle
            mid_x = (x1_off + x2_off) // 2
            mid_y = (y1 + y2) // 2
            size = 10
            pygame.draw.line(screen, RED, (mid_x - size, mid_y - size), (mid_x + size, mid_y + size), 3)
            pygame.draw.line(screen, RED, (mid_x + size, mid_y - size), (mid_x - size, mid_y + size), 3)
    
    # Draw current edge being considered (YELLOW/ORANGE)
    if current_edge:
        edge, accepted = current_edge
        u, v, weight = edge
        x1, y1 = nodes[u]
        x2, y2 = nodes[v]
        x1_off = x1 + x_offset
        x2_off = x2 + x_offset
        
        color = ORANGE if not accepted else YELLOW
        pygame.draw.line(screen, color, (x1_off, y1), (x2_off, y2), 5)
    
    # Draw MST edges (green for completed, blue for in-progress)
    for edge in current_edges:
        u, v, weight = edge
        x1, y1 = nodes[u]
        x2, y2 = nodes[v]
        x1_off = x1 + x_offset
        x2_off = x2 + x_offset
        
        color = GREEN if finished else BLUE
        pygame.draw.line(screen, color, (x1_off, y1), (x2_off, y2), 4)
        
        # Draw weight for MST edges
        mid_x = (x1_off + x2_off) // 2
        mid_y = (y1 + y2) // 2
        weight_surface = small_font.render(str(weight), True, WHITE)
        text_rect = weight_surface.get_rect(center=(mid_x, mid_y))
        pygame.draw.rect(screen, BLACK, text_rect.inflate(10, 5))
        screen.blit(weight_surface, text_rect)
    
    # Draw nodes
    for i, (x, y) in enumerate(nodes):
        x_off = x + x_offset
        
        # Check if node is in MST
        in_mst = False
        for u, v, _ in current_edges:
            if u == i or v == i:
                in_mst = True
                break
        
        color = GREEN if (in_mst and finished) else (CYAN if in_mst else WHITE)
        pygame.draw.circle(screen, color, (x_off, y), NODE_RADIUS)
        pygame.draw.circle(screen, BLACK, (x_off, y), NODE_RADIUS - 3)
        
        # Draw node label
        label = small_font.render(str(i), True, WHITE)
        label_rect = label.get_rect(center=(x_off, y))
        screen.blit(label, label_rect)

def draw_top_stats(algo_name, x_pos, time_elapsed, edges_processed, finished, color):
    """Draw statistics at the top"""
    # Algorithm name
    name_surface = font.render(algo_name, True, WHITE)
    screen.blit(name_surface, (x_pos, 20))
    
    # Timer
    time_color = YELLOW if finished else CYAN
    timer_text = f"⏱️ {time_elapsed:.2f}s"
    time_surface = large_font.render(timer_text, True, time_color)
    screen.blit(time_surface, (x_pos, 60))
    
    # Edge counter
    counter_color = color if not finished else LIGHT_GRAY
    counter_text = f"📊 {edges_processed}"
    counter_surface = large_font.render(counter_text, True, counter_color)
    screen.blit(counter_surface, (x_pos, 115))
    
    # Status
    if finished:
        status_surface = small_font.render("✓ COMPLETE", True, GREEN)
        screen.blit(status_surface, (x_pos, 170))

def draw_button(x, y, width, height, text, color, hover=False):
    """Draw a button"""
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
    """Initial screen to choose graph generation mode"""
    running = True
    mode = None  # 'random' or 'custom'
    
    # Input fields
    num_nodes_input = ""
    edge_input = ""
    input_active = "nodes"  # 'nodes' or 'edges'
    
    error_message = ""
    success_message = ""
    
    mouse_pos = (0, 0)
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        screen.fill(BLACK)
        
        # Title
        title = large_font.render("MST Visualization Setup", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))
        
        # Instructions
        inst1 = font.render("Choose Graph Generation Mode:", True, CYAN)
        screen.blit(inst1, (WIDTH // 2 - inst1.get_width() // 2, 150))
        
        # Mode buttons
        random_btn = pygame.Rect(WIDTH // 2 - 320, 220, 280, 80)
        custom_btn = pygame.Rect(WIDTH // 2 + 40, 220, 280, 80)
        
        # Draw mode buttons
        random_hover = random_btn.collidepoint(mouse_pos)
        custom_hover = custom_btn.collidepoint(mouse_pos)
        
        pygame.draw.rect(screen, GREEN if random_hover else BLUE, random_btn, border_radius=10)
        pygame.draw.rect(screen, WHITE, random_btn, 3, border_radius=10)
        
        pygame.draw.rect(screen, GREEN if custom_hover else PURPLE, custom_btn, border_radius=10)
        pygame.draw.rect(screen, WHITE, custom_btn, 3, border_radius=10)
        
        random_text1 = font.render("Random Graph", True, WHITE)
        random_text2 = small_font.render("Auto-generate", True, LIGHT_GRAY)
        screen.blit(random_text1, (random_btn.centerx - random_text1.get_width() // 2, random_btn.centery - 20))
        screen.blit(random_text2, (random_btn.centerx - random_text2.get_width() // 2, random_btn.centery + 10))
        
        custom_text1 = font.render("Custom Graph", True, WHITE)
        custom_text2 = small_font.render("Enter edges", True, LIGHT_GRAY)
        screen.blit(custom_text1, (custom_btn.centerx - custom_text1.get_width() // 2, custom_btn.centery - 20))
        screen.blit(custom_text2, (custom_btn.centerx - custom_text2.get_width() // 2, custom_btn.centery + 10))
        
        # Input section
        if mode == 'random':
            # Number of nodes input
            input_label = font.render("Enter number of nodes (4-20):", True, WHITE)
            screen.blit(input_label, (WIDTH // 2 - input_label.get_width() // 2, 350))
            
            input_box = pygame.Rect(WIDTH // 2 - 100, 400, 200, 50)
            pygame.draw.rect(screen, WHITE if input_active == "nodes" else GRAY, input_box, 2)
            
            input_text = input_font.render(num_nodes_input, True, WHITE)
            screen.blit(input_text, (input_box.x + 10, input_box.y + 10))
            
            # Start button
            start_btn = pygame.Rect(WIDTH // 2 - 75, 480, 150, 50)
            start_hover = start_btn.collidepoint(mouse_pos)
            pygame.draw.rect(screen, GREEN if start_hover else BLUE, start_btn, border_radius=5)
            pygame.draw.rect(screen, WHITE, start_btn, 2, border_radius=5)
            start_text = font.render("START", True, WHITE)
            screen.blit(start_text, (start_btn.centerx - start_text.get_width() // 2, start_btn.centery - start_text.get_height() // 2))
            
        elif mode == 'custom':
            # Number of nodes
            nodes_label = font.render("Number of nodes:", True, WHITE)
            screen.blit(nodes_label, (WIDTH // 2 - 300, 350))
            
            nodes_box = pygame.Rect(WIDTH // 2 - 300, 390, 150, 40)
            pygame.draw.rect(screen, CYAN if input_active == "nodes" else GRAY, nodes_box, 2)
            nodes_text = input_font.render(num_nodes_input, True, WHITE)
            screen.blit(nodes_text, (nodes_box.x + 10, nodes_box.y + 5))
            
            # Edges input
            edges_label = font.render("Edges (format: 0 1 5, 1 2 3, ...):", True, WHITE)
            screen.blit(edges_label, (WIDTH // 2 - 300, 450))
            
            edges_info = small_font.render("Format: node1 node2 weight, separated by commas", True, LIGHT_GRAY)
            screen.blit(edges_info, (WIDTH // 2 - 300, 480))
            
            edges_box = pygame.Rect(WIDTH // 2 - 300, 510, 600, 40)
            pygame.draw.rect(screen, CYAN if input_active == "edges" else GRAY, edges_box, 2)
            edges_text = small_font.render(edge_input[:50], True, WHITE)  # Limit display
            screen.blit(edges_text, (edges_box.x + 10, edges_box.y + 8))
            
            # Example
            example_text = small_font.render("Example: 0 1 5, 1 2 3, 0 2 7", True, YELLOW)
            screen.blit(example_text, (WIDTH // 2 - 300, 560))
            
            # Start button
            start_btn = pygame.Rect(WIDTH // 2 - 75, 610, 150, 50)
            start_hover = start_btn.collidepoint(mouse_pos)
            pygame.draw.rect(screen, GREEN if start_hover else BLUE, start_btn, border_radius=5)
            pygame.draw.rect(screen, WHITE, start_btn, 2, border_radius=5)
            start_text = font.render("START", True, WHITE)
            screen.blit(start_text, (start_btn.centerx - start_text.get_width() // 2, start_btn.centery - start_text.get_height() // 2))
        
        # Error/Success messages
        if error_message:
            error_surf = small_font.render(error_message, True, RED)
            screen.blit(error_surf, (WIDTH // 2 - error_surf.get_width() // 2, HEIGHT - 100))
        
        if success_message:
            success_surf = small_font.render(success_message, True, GREEN)
            screen.blit(success_surf, (WIDTH // 2 - success_surf.get_width() // 2, HEIGHT - 100))
        
        # Back button
        if mode:
            back_btn = pygame.Rect(50, HEIGHT - 80, 100, 40)
            back_hover = back_btn.collidepoint(mouse_pos)
            pygame.draw.rect(screen, ORANGE if back_hover else RED, back_btn, border_radius=5)
            pygame.draw.rect(screen, WHITE, back_btn, 2, border_radius=5)
            back_text = small_font.render("BACK", True, WHITE)
            screen.blit(back_text, (back_btn.centerx - back_text.get_width() // 2, back_btn.centery - back_text.get_height() // 2))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if mode is None:
                    if random_btn.collidepoint(mouse_pos):
                        mode = 'random'
                        error_message = ""
                    elif custom_btn.collidepoint(mouse_pos):
                        mode = 'custom'
                        error_message = ""
                
                elif mode == 'random':
                    if input_box.collidepoint(mouse_pos):
                        input_active = "nodes"
                    elif start_btn.collidepoint(mouse_pos) and num_nodes_input:
                        try:
                            n = int(num_nodes_input)
                            if 4 <= n <= 20:
                                return generate_random_graph(n)
                            else:
                                error_message = "Please enter a number between 4 and 20"
                        except:
                            error_message = "Invalid number"
                    elif 'back_btn' in locals() and back_btn.collidepoint(mouse_pos):
                        mode = None
                        num_nodes_input = ""
                        edge_input = ""
                        error_message = ""
                
                elif mode == 'custom':
                    if nodes_box.collidepoint(mouse_pos):
                        input_active = "nodes"
                    elif edges_box.collidepoint(mouse_pos):
                        input_active = "edges"
                    elif start_btn.collidepoint(mouse_pos) and num_nodes_input and edge_input:
                        try:
                            n = int(num_nodes_input)
                            if n < 2:
                                error_message = "Need at least 2 nodes"
                                continue
                            
                            # Parse edges
                            edge_list = []
                            edge_strings = edge_input.split(',')
                            for e_str in edge_strings:
                                parts = e_str.strip().split()
                                if len(parts) == 3:
                                    u, v, w = int(parts[0]), int(parts[1]), int(parts[2])
                                    if 0 <= u < n and 0 <= v < n and u != v:
                                        edge_list.append((u, v, w))
                                    else:
                                        error_message = f"Invalid edge: {e_str}"
                                        break
                            else:
                                if edge_list:
                                    return generate_custom_graph(n, edge_list)
                                else:
                                    error_message = "Please enter at least one valid edge"
                        except Exception as ex:
                            error_message = f"Invalid input format"
                    elif 'back_btn' in locals() and back_btn.collidepoint(mouse_pos):
                        mode = None
                        num_nodes_input = ""
                        edge_input = ""
                        error_message = ""
            
            elif event.type == pygame.KEYDOWN:
                if mode == 'random' and input_active == "nodes":
                    if event.key == pygame.K_RETURN and num_nodes_input:
                        try:
                            n = int(num_nodes_input)
                            if 4 <= n <= 20:
                                return generate_random_graph(n)
                            else:
                                error_message = "Please enter a number between 4 and 20"
                        except:
                            error_message = "Invalid number"
                    elif event.key == pygame.K_BACKSPACE:
                        num_nodes_input = num_nodes_input[:-1]
                        error_message = ""
                    elif event.unicode.isdigit() and len(num_nodes_input) < 2:
                        num_nodes_input += event.unicode
                        error_message = ""
                
                elif mode == 'custom':
                    if input_active == "nodes":
                        if event.key == pygame.K_TAB:
                            input_active = "edges"
                        elif event.key == pygame.K_BACKSPACE:
                            num_nodes_input = num_nodes_input[:-1]
                            error_message = ""
                        elif event.unicode.isdigit() and len(num_nodes_input) < 3:
                            num_nodes_input += event.unicode
                            error_message = ""
                    
                    elif input_active == "edges":
                        if event.key == pygame.K_TAB:
                            input_active = "nodes"
                        elif event.key == pygame.K_BACKSPACE:
                            edge_input = edge_input[:-1]
                            error_message = ""
                        elif event.key == pygame.K_RETURN and num_nodes_input and edge_input:
                            try:
                                n = int(num_nodes_input)
                                edge_list = []
                                edge_strings = edge_input.split(',')
                                for e_str in edge_strings:
                                    parts = e_str.strip().split()
                                    if len(parts) == 3:
                                        u, v, w = int(parts[0]), int(parts[1]), int(parts[2])
                                        if 0 <= u < n and 0 <= v < n and u != v:
                                            edge_list.append((u, v, w))
                                if edge_list:
                                    return generate_custom_graph(n, edge_list)
                                else:
                                    error_message = "No valid edges entered"
                            except:
                                error_message = "Invalid edge format"
                        elif len(edge_input) < 200:
                            edge_input += event.unicode
                            error_message = ""
        
        pygame.display.flip()
        clock.tick(60)

def main():
    # Get graph from input screen
    graph = input_screen()
    
    kruskal_order, kruskal_mst_edges, kruskal_weight = kruskal_algorithm(graph)
    prim_order, prim_mst_edges, prim_weight = prim_algorithm(graph)
    
    running = True
    animating = False
    current_step = 0
    max_steps = max(len(kruskal_order), len(prim_order))
    
    # Timing
    start_time = 0
    kruskal_finish_time = 0
    prim_finish_time = 0
    
    # Track completion
    all_finished = False
    show_instruction = True
    
    # Mouse hover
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
                    # Return to input screen
                    graph = input_screen()
                    kruskal_order, kruskal_mst_edges, kruskal_weight = kruskal_algorithm(graph)
                    prim_order, prim_mst_edges, prim_weight = prim_algorithm(graph)
                    current_step = 0
                    max_steps = max(len(kruskal_order), len(prim_order))
                    animating = False
                    show_instruction = True
                    kruskal_finish_time = 0
                    prim_finish_time = 0
                    all_finished = False
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                exit_rect = pygame.Rect(WIDTH - BUTTON_WIDTH - 20, 20, BUTTON_WIDTH, BUTTON_HEIGHT)
                if exit_rect.collidepoint(mouse_pos):
                    running = False
        
        screen.fill(BLACK)
        
        # Calculate current progress
        kruskal_current = min(current_step, len(kruskal_order))
        prim_current = min(current_step, len(prim_order))
        
        # Calculate timing
        if start_time > 0:
            current_time = pygame.time.get_ticks() / 1000.0
            
            if kruskal_current >= len(kruskal_order) and kruskal_finish_time == 0 and animating:
                kruskal_finish_time = current_time
            if prim_current >= len(prim_order) and prim_finish_time == 0 and animating:
                prim_finish_time = current_time
            
            kruskal_time = (kruskal_finish_time - start_time) if kruskal_finish_time > 0 else (current_time - start_time)
            prim_time = (prim_finish_time - start_time) if prim_finish_time > 0 else (current_time - start_time)
        else:
            kruskal_time = 0
            prim_time = 0
        
        # Check completion
        if kruskal_current >= len(kruskal_order) and prim_current >= len(prim_order):
            all_finished = True
        
        # Draw separator
        pygame.draw.line(screen, LIGHT_GRAY, (0, TOP_PANEL_HEIGHT), (WIDTH, TOP_PANEL_HEIGHT), 2)
        pygame.draw.line(screen, LIGHT_GRAY, (WIDTH // 2, TOP_PANEL_HEIGHT), (WIDTH // 2, HEIGHT), 2)
        
        # Draw top statistics
        draw_top_stats("Kruskal's Algorithm", 50, kruskal_time, kruskal_current, 
                      kruskal_current >= len(kruskal_order), BLUE)
        draw_top_stats("Prim's Algorithm", WIDTH // 2 + 50, prim_time, prim_current, 
                      prim_current >= len(prim_order), GREEN)
        
        # Get current MST edges
        kruskal_edges_now = [e[0] for e in kruskal_order[:kruskal_current] if e[1]]
        prim_edges_now = [e[0] for e in prim_order[:prim_current] if e[1]]
        
        # Get rejected edges
        kruskal_rejected = [e[0] for e in kruskal_order[:kruskal_current] if not e[1]]
        prim_rejected = [e[0] for e in prim_order[:prim_current] if not e[1]]
        
        # Get current edge being considered
        kruskal_current_edge = kruskal_order[kruskal_current - 1] if kruskal_current > 0 and kruskal_current <= len(kruskal_order) else None
        prim_current_edge = prim_order[prim_current - 1] if prim_current > 0 and prim_current <= len(prim_order) else None
        
        # Draw graphs
        draw_graph(graph.nodes, graph.edges, kruskal_mst_edges, kruskal_edges_now, 0, 
                  "Kruskal's Algorithm", kruskal_current >= len(kruskal_order), 
                  kruskal_weight, kruskal_current_edge, kruskal_rejected)
        
        draw_graph(graph.nodes, graph.edges, prim_mst_edges, prim_edges_now, WIDTH // 2, 
                  "Prim's Algorithm", prim_current >= len(prim_order), 
                  prim_weight, prim_current_edge, prim_rejected)
        
        # Draw EXIT button
        exit_rect = pygame.Rect(WIDTH - BUTTON_WIDTH - 20, 20, BUTTON_WIDTH, BUTTON_HEIGHT)
        draw_button(exit_rect.x, exit_rect.y, BUTTON_WIDTH, BUTTON_HEIGHT, 
                   "EXIT", RED, exit_rect.collidepoint(mouse_pos))
        
        # Draw instructions
        if show_instruction:
            instruction = small_font.render("Press SPACE to start | Press R for new graph | Press ESC or EXIT to quit", True, WHITE)
            screen.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, HEIGHT - 30))
        
        # Draw comparison when finished
        if all_finished:
            stats_y = HEIGHT - 100
            
            # Determine winner
            if kruskal_finish_time < prim_finish_time:
                winner_text = f"🏆 Kruskal's was faster! Time: {(kruskal_finish_time - start_time):.3f}s"
            else:
                winner_text = f"🏆 Prim's was faster! Time: {(prim_finish_time - start_time):.3f}s"
            
            winner_surface = small_font.render(winner_text, True, GREEN)
            screen.blit(winner_surface, (WIDTH // 2 - winner_surface.get_width() // 2, stats_y))
            
            # Show MST weights (should be same)
            weight_text = f"MST Weight: {kruskal_weight} | Both algorithms found optimal solution!"
            weight_surface = small_font.render(weight_text, True, CYAN)
            screen.blit(weight_surface, (WIDTH // 2 - weight_surface.get_width() // 2, stats_y + 35))
        
        pygame.display.flip()
        
        if animating and current_step < max_steps:
            current_step += 1
            clock.tick(5)  # Slower for better visualization
        elif current_step >= max_steps:
            animating = False
        else:
            clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()