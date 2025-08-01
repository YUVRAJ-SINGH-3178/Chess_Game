import pygame
import chess
import chess.svg
import io

class Game:
    """
    The main class for the chess game.
    Handles the game loop, drawing, events, and game logic for Player vs Player.
    """
    def __init__(self):
        # --- Pygame Initialization ---
        pygame.init()
        pygame.font.init()

        # --- Screen and UI Dimensions ---
        self.square_size = 80
        self.board_size = 8 * self.square_size
        self.ui_width = 320
        self.width = self.board_size + self.ui_width
        self.height = self.board_size
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Chess")

        # --- Colors and Fonts ---
        self.colors = {
            # New board colors
            "light_square": (181, 203, 230),  # Light blue
            "dark_square": (105, 128, 150),   # Dark blue-grey
            "highlight": (186, 202, 68, 150),
            "ui_background": (43, 41, 38),
            "text": (230, 230, 230),
            "button": (60, 58, 54),
            "button_hover": (80, 78, 74),
            "button_accent": (118, 150, 86),
            "piece_white": "#ffffff", # White pieces
            "piece_black": "#000000", # Black pieces
        }
        self.font_small = pygame.font.SysFont("sans-serif", 22)
        self.font_medium = pygame.font.SysFont("sans-serif", 28, bold=True)
        self.font_large = pygame.font.SysFont("sans-serif", 42, bold=True)
        self.font_credit = pygame.font.SysFont("monospace", 16)

        # --- Game State ---
        self.board = chess.Board()
        self.selected_square = None
        self.legal_moves = []
        self.game_over = False
        self.status_message = ""
        self.game_mode = 'pvp' # Always Player vs Player
        self.move_history = [] # Added for move history

        # --- Timers (Blitz: 5 minutes + 3-second increment) ---
        self.time_white = 300
        self.time_black = 300
        self.increment = 3
        self.clock = pygame.time.Clock()
        self.last_update_time = pygame.time.get_ticks()

    def run(self):
        """The main game loop."""
        running = True
        while running:
            current_time = pygame.time.get_ticks()
            delta_time = (current_time - self.last_update_time) / 1000.0
            self.last_update_time = current_time

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(pygame.mouse.get_pos())

            if not self.game_over:
                self.update_timer(delta_time)

            self.draw()
            self.clock.tick(60)

        pygame.quit()

    def handle_click(self, pos):
        """Handles all mouse clicks."""
        # Handle clicks on the board
        if pos[0] < self.board_size:
            if self.game_over: return
            col = pos[0] // self.square_size
            row = pos[1] // self.square_size
            square = chess.square(col, 7 - row)

            if self.selected_square is not None:
                move = chess.Move(self.selected_square, square)
                # Handle pawn promotion
                if self.board.piece_at(self.selected_square) and self.board.piece_at(self.selected_square).piece_type == chess.PAWN:
                    if chess.square_rank(square) in [0, 7]:
                        move = chess.Move(self.selected_square, square, promotion=chess.QUEEN)

                if move in self.board.legal_moves:
                    self.make_move(move)
                elif self.board.piece_at(square) and self.board.piece_at(square).color == self.board.turn:
                    self.selected_square = square
                    self.legal_moves = [m.to_square for m in self.board.legal_moves if m.from_square == square]
                else:
                    self.selected_square = None
                    self.legal_moves = []
            elif self.board.piece_at(square) and self.board.piece_at(square).color == self.board.turn:
                self.selected_square = square
                self.legal_moves = [m.to_square for m in self.board.legal_moves if m.from_square == square]

        # Handle clicks on the UI
        else:
            # New Game button
            reset_button = pygame.Rect(self.board_size + 20, self.height - 80, self.ui_width - 40, 50)
            if reset_button.collidepoint(pos):
                self.reset_game()

    def make_move(self, move):
        """Makes a move on the board and updates state."""
        if self.board.turn == chess.WHITE:
            self.time_white += self.increment
        else:
            self.time_black += self.increment
        
        self.move_history.append(self.board.san(move)) # Added move to history
        self.board.push(move)
        self.selected_square = None
        self.legal_moves = []
        self.check_game_over()

    def update_timer(self, delta_time):
        """Updates the player timers."""
        if self.board.turn == chess.WHITE:
            self.time_white -= delta_time
            if self.time_white <= 0:
                self.time_white = 0
                self.game_over = True
                self.status_message = "Black wins on time!"
        else:
            self.time_black -= delta_time
            if self.time_black <= 0:
                self.time_black = 0
                self.game_over = True
                self.status_message = "White wins on time!"

    def check_game_over(self):
        """Checks for checkmate, stalemate, and other draw conditions."""
        if self.board.is_checkmate():
            self.game_over = True
            winner = "White" if self.board.turn == chess.BLACK else "Black"
            self.status_message = f"Checkmate! {winner} wins."
        elif self.board.is_stalemate() or self.board.is_insufficient_material() or self.board.is_seventyfive_moves() or self.board.is_fivefold_repetition():
            self.game_over = True
            self.status_message = "Draw!"
            
    def reset_game(self):
        """Re-ssets the game to the initial state."""
        self.board.reset()
        self.selected_square = None
        self.legal_moves = []
        self.game_over = False
        self.status_message = ""
        self.time_white = 300
        self.time_black = 300
        self.last_update_time = pygame.time.get_ticks()
        self.move_history = [] # Reset move history

    def draw(self):
        """Draws all elements to the screen."""
        self.draw_board()
        self.draw_pieces()
        self.draw_highlights()
        self.draw_ui()
        pygame.display.flip()

    def draw_board(self):
        """Draws the chessboard squares."""
        for r in range(8):
            for c in range(8):
                color = self.colors["light_square"] if (r + c) % 2 == 0 else self.colors["dark_square"]
                pygame.draw.rect(self.screen, color, (c * self.square_size, r * self.square_size, self.square_size, self.square_size))

    def draw_pieces(self):
        """Draws the chess pieces on the board."""
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece:
                piece_color = self.colors["piece_white"] if piece.color == chess.WHITE else self.colors["piece_black"]
                
                # Get the SVG string without the style attribute
                piece_svg_str = chess.svg.piece(piece, size=self.square_size)
                
                # Modify the SVG string to change the fill color
                if piece.color == chess.WHITE:
                    piece_svg_str = piece_svg_str.replace('fill="#fff"', f'fill="{self.colors["piece_white"]}"')
                else:
                    piece_svg_str = piece_svg_str.replace('fill="#000"', f'fill="{self.colors["piece_black"]}"')
                    
                piece_svg = piece_svg_str.encode("UTF-8")
                piece_image = pygame.image.load(io.BytesIO(piece_svg))
                col = chess.square_file(square)
                row = 7 - chess.square_rank(square)
                self.screen.blit(piece_image, (col * self.square_size, row * self.square_size))

    def draw_highlights(self):
        """Highlights the selected piece and its legal moves."""
        if self.selected_square is not None:
            col = chess.square_file(self.selected_square)
            row = 7 - chess.square_rank(self.selected_square)
            highlight_surface = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
            highlight_surface.fill(self.colors["highlight"])
            self.screen.blit(highlight_surface, (col * self.square_size, row * self.square_size))

            for move_sq in self.legal_moves:
                col = chess.square_file(move_sq)
                row = 7 - chess.square_rank(move_sq)
                center_pos = (col * self.square_size + self.square_size // 2, row * self.square_size + self.square_size // 2)
                if self.board.piece_at(move_sq) is None:
                    pygame.draw.circle(self.screen, self.colors["highlight"], center_pos, self.square_size // 6)
                else:
                    pygame.draw.circle(self.screen, self.colors["highlight"], center_pos, self.square_size // 2 - 2, 5)

    def draw_captured_pieces(self, color, y_start):
        """Draws the captured pieces for a given color."""
        captured_pieces = []
        initial_pieces = {chess.PAWN: 8, chess.ROOK: 2, chess.KNIGHT: 2, chess.BISHOP: 2, chess.QUEEN: 1}
        for piece_type in initial_pieces:
            count_on_board = len(self.board.pieces(piece_type, color))
            captured_count = initial_pieces[piece_type] - count_on_board
            for _ in range(captured_count):
                captured_pieces.append(chess.Piece(piece_type, color))
            
        x_offset = self.board_size + 20
        piece_size = 25
        row_height = 30
        
        # New logic to handle multiple lines of captured pieces
        max_pieces_per_row = 10
        for i, piece in enumerate(captured_pieces):
            piece_color = self.colors["piece_white"] if piece.color == chess.WHITE else self.colors["piece_black"]

            # Get the SVG string without the style attribute
            piece_svg_str = chess.svg.piece(piece, size=piece_size)
            
            # Modify the SVG string to change the fill color
            if piece.color == chess.WHITE:
                piece_svg_str = piece_svg_str.replace('fill="#fff"', f'fill="{self.colors["piece_white"]}"')
            else:
                piece_svg_str = piece_svg_str.replace('fill="#000"', f'fill="{self.colors["piece_black"]}"')

            piece_svg = piece_svg_str.encode("UTF-8")
            piece_image = pygame.image.load(io.BytesIO(piece_svg))
            # Calculate position based on row and column
            col = i % max_pieces_per_row
            row = i // max_pieces_per_row
            self.screen.blit(piece_image, (x_offset + (col * (piece_size + 5)), y_start + (row * row_height)))


    def draw_move_history(self, y_start, height):
        """Draws the list of moves made in the game within a fixed-size window."""
        history_x = self.board_size + 20
        line_spacing = 25

        title_text = self.font_medium.render("Move History", True, self.colors["text"])
        self.screen.blit(title_text, (history_x, y_start))
        
        # Calculate how many moves can be displayed in the allocated space
        max_moves_to_display = (height - line_spacing) // line_spacing * 2 # 2 columns
        
        # Display the most recent moves if the history is too long
        display_history = self.move_history[-max_moves_to_display:]

        column1_x = history_x
        column2_x = history_x + 100

        # Draw the moves
        for i, move_san in enumerate(display_history):
            original_index = len(self.move_history) - len(display_history) + i
            if original_index % 2 == 0:  # White's move
                move_number = original_index // 2 + 1
                text = self.font_small.render(f"{move_number}. {move_san}", True, self.colors["text"])
                self.screen.blit(text, (column1_x, y_start + line_spacing + (original_index // 2) * line_spacing))
            else:  # Black's move
                text = self.font_small.render(f"{move_san}", True, self.colors["text"])
                self.screen.blit(text, (column2_x, y_start + line_spacing + (original_index // 2) * line_spacing))


    def draw_ui(self):
        """Draws the entire user interface panel."""
        # Background
        pygame.draw.rect(self.screen, self.colors["ui_background"], (self.board_size, 0, self.ui_width, self.height))
        
        # Define Y positions for a clean, top-to-bottom layout
        y_pos = 20
        
        # Black Timer & Captured Pieces
        time_b_str = f"{int(self.time_black // 60):02}:{int(self.time_black % 60):02}"
        timer_b_text = self.font_large.render(time_b_str, True, self.colors["text"])
        self.screen.blit(timer_b_text, (self.board_size + 20, y_pos))
        y_pos += timer_b_text.get_height() + 10
        self.draw_captured_pieces(chess.BLACK, y_pos)
        y_pos += 60 # Space for captured pieces

        # Game Status
        status_str = ""
        if self.game_over:
            status_str = "Game Over"
        elif self.board.turn == chess.WHITE:
            status_str = "White's Turn"
        else:
            status_str = "Black's Turn"
            
        status_text = self.font_medium.render(status_str, True, self.colors["text"])
        self.screen.blit(status_text, (self.board_size + (self.ui_width - status_text.get_width()) // 2, y_pos + 10))
        y_pos += status_text.get_height() + 20
        
        if self.status_message:
            msg_text = self.font_small.render(self.status_message, True, self.colors["text"])
            self.screen.blit(msg_text, (self.board_size + (self.ui_width - msg_text.get_width()) // 2, y_pos))
            y_pos += msg_text.get_height() + 20

        # Move History
        history_y_start = y_pos
        history_height = self.height - y_pos - 180 # Reserve space for buttons and white player info
        self.draw_move_history(history_y_start, history_height)

        # White Timer & Captured Pieces
        time_w_str = f"{int(self.time_white // 60):02}:{int(self.time_white % 60):02}"
        timer_w_text = self.font_large.render(time_w_str, True, self.colors["text"])
        self.screen.blit(timer_w_text, (self.board_size + 20, self.height - 150))
        self.draw_captured_pieces(chess.WHITE, self.height - 110)

        # Display Credits above the New Game button for visibility
        credit1_text = self.font_credit.render("Made by: Yuvraj Singh", True, self.colors["text"])
        credit1_x = self.board_size + (self.ui_width - credit1_text.get_width()) // 2
        self.screen.blit(credit1_text, (credit1_x, self.height - 95))

        credit2_text = self.font_credit.render("GitHub: YUVRAJ-SINGH_3178", True, self.colors["text"])
        credit2_x = self.board_size + (self.ui_width - credit2_text.get_width()) // 2
        self.screen.blit(credit2_text, (credit2_x, self.height - 75))

        # New Game Button
        reset_button = pygame.Rect(self.board_size + 20, self.height - 50, self.ui_width - 40, 50)
        color_reset = self.colors["button_hover"] if reset_button.collidepoint(pygame.mouse.get_pos()) else self.colors["button"]
        pygame.draw.rect(self.screen, color_reset, reset_button, border_radius=5)
        reset_text = self.font_medium.render("New Game", True, self.colors["text"])
        self.screen.blit(reset_text, (reset_button.x + (reset_button.width - reset_text.get_width()) // 2, reset_button.y + (reset_button.height - reset_text.get_height()) // 2))

if __name__ == "__main__":
    game = Game()
    game.run()
