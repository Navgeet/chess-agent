"""
Chess Agent with Calculation-Based Chain of Thought

This agent generates human-like chess calculation using techniques from a 2400-rated player:
1. Find Candidate Moves (checks, captures, threats first)
2. Calculate Forcing Moves First
3. Find the defense, break the defense
"""

import chess
import chess.pgn
import argparse
import io
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from enum import Enum


class MoveType(Enum):
    """Types of moves for prioritization"""
    CHECK = "check"
    CAPTURE = "capture"
    THREAT = "threat"
    POSITIONAL = "positional"


@dataclass
class CandidateMove:
    """Represents a candidate move with metadata"""
    move: chess.Move
    move_type: List[MoveType]
    forcing_level: int  # How forcing the move is (0-10)
    san: str  # Standard Algebraic Notation

    def is_forcing(self) -> bool:
        """Check if this is a forcing move"""
        return MoveType.CHECK in self.move_type or MoveType.CAPTURE in self.move_type


@dataclass
class CalculationNode:
    """A node in the calculation tree"""
    move: chess.Move
    san: str
    position: chess.Board
    evaluation: str  # Human-readable evaluation
    depth: int
    is_forcing: bool
    opponent_defenses: List['CalculationNode'] = None

    def __post_init__(self):
        if self.opponent_defenses is None:
            self.opponent_defenses = []


class ChessCalculator:
    """
    Generates chain of thought for chess positions using calculation techniques.
    """

    def __init__(self, max_depth: int = 3):
        self.max_depth = max_depth
        self.calculation_tree: List[CalculationNode] = []
        self.thought_process: List[str] = []

    def analyze_position(self, board: chess.Board) -> str:
        """
        Main entry point: analyze a position and generate chain of thought.

        Args:
            board: The chess position to analyze

        Returns:
            A human-readable chain of thought explanation
        """
        self.calculation_tree = []
        self.thought_process = []

        # Step 1: Find candidate moves
        self._log_thought("=== FINDING CANDIDATE MOVES ===")
        candidates = self._find_candidate_moves(board)

        if not candidates:
            self._log_thought("No legal moves available - position is checkmate or stalemate")
            return "\n".join(self.thought_process)

        # Log candidate moves
        self._log_thought(f"Found {len(candidates)} candidate moves:")
        for i, candidate in enumerate(candidates, 1):
            types = ", ".join([t.value for t in candidate.move_type])
            self._log_thought(f"  {i}. {candidate.san} ({types})")

        # Step 2: Calculate forcing moves first
        self._log_thought("\n=== CALCULATING FORCING MOVES FIRST ===")
        forcing_moves = [c for c in candidates if c.is_forcing()]
        if forcing_moves:
            self._log_thought(f"Prioritizing {len(forcing_moves)} forcing moves")

        # Step 3: Deep calculation for each candidate
        best_move = None
        best_evaluation = None

        for candidate in candidates:
            self._log_thought(f"\n--- Analyzing {candidate.san} ---")

            # Create new board for calculation
            test_board = board.copy()
            test_board.push(candidate.move)

            # Calculate this line
            calc_node = self._calculate_line(
                test_board,
                candidate.move,
                candidate.san,
                depth=1,
                is_forcing=candidate.is_forcing()
            )

            self.calculation_tree.append(calc_node)

            # Evaluate
            if best_move is None or self._is_better_move(calc_node, best_evaluation):
                best_move = candidate
                best_evaluation = calc_node

        # Step 4: Final decision
        self._log_thought(f"\n=== CONCLUSION ===")
        self._log_thought(f"Best move: {best_move.san}")
        self._log_thought(f"Reasoning: {best_evaluation.evaluation}")

        return "\n".join(self.thought_process)

    def _find_candidate_moves(self, board: chess.Board) -> List[CandidateMove]:
        """
        Find candidate moves, prioritizing checks, captures, and threats.
        """
        candidates = []

        for move in board.legal_moves:
            move_types = []
            forcing_level = 0

            # Check if it's a check
            test_board = board.copy()
            test_board.push(move)
            if test_board.is_check():
                move_types.append(MoveType.CHECK)
                forcing_level += 5

            # Check if it's a capture
            if board.is_capture(move):
                move_types.append(MoveType.CAPTURE)
                forcing_level += 3

                # Higher value for capturing higher value pieces
                captured_piece = board.piece_at(move.to_square)
                if captured_piece:
                    forcing_level += self._piece_value(captured_piece.piece_type) // 100

            # Check if it creates a threat
            if self._creates_threat(board, move):
                move_types.append(MoveType.THREAT)
                forcing_level += 2

            # If no special properties, it's positional
            if not move_types:
                move_types.append(MoveType.POSITIONAL)

            candidates.append(CandidateMove(
                move=move,
                move_type=move_types,
                forcing_level=forcing_level,
                san=board.san(move)
            ))

        # Sort by forcing level (forcing moves first)
        candidates.sort(key=lambda c: c.forcing_level, reverse=True)

        # Limit to top candidates to avoid analysis paralysis
        return candidates[:10]

    def _calculate_line(
        self,
        board: chess.Board,
        move: chess.Move,
        san: str,
        depth: int,
        is_forcing: bool
    ) -> CalculationNode:
        """
        Calculate a line deeply, implementing "find the defense, break the defense".
        """
        # Evaluate current position
        evaluation = self._evaluate_position(board)

        node = CalculationNode(
            move=move,
            san=san,
            position=board.copy(),
            evaluation=evaluation,
            depth=depth,
            is_forcing=is_forcing
        )

        self._log_thought(f"  {'  ' * depth}After {san}, evaluation: {evaluation}")
        
        # Don't calculate deeper if we've reached max depth or game is over
        if depth >= self.max_depth or board.is_game_over():
            return node

        # Find opponent's best defense
        self._log_thought(f"  {'  ' * depth}After {san}, looking for opponent's defense...")
        opponent_moves = self._find_candidate_moves(board)

        if opponent_moves:
            # Find the best defensive move
            best_defense = opponent_moves[0]  # Start with first candidate

            self._log_thought(
                f"  {'  ' * depth}Opponent's best defense: {best_defense.san}"
            )

            # Calculate opponent's defense
            defense_board = board.copy()
            defense_board.push(best_defense.move)

            # Now try to break the defense
            self._log_thought(f"  {'  ' * depth}Finding way to break the defense...")

            defense_node = self._calculate_line(
                defense_board,
                best_defense.move,
                best_defense.san,
                depth + 1,
                best_defense.is_forcing()
            )

            node.opponent_defenses.append(defense_node)

        return node

    def _creates_threat(self, board: chess.Board, move: chess.Move) -> bool:
        """
        Check if a move creates a significant threat.
        """
        test_board = board.copy()
        test_board.push(move)

        # Check if we're now attacking valuable pieces
        for square in chess.SQUARES:
            piece = test_board.piece_at(square)
            if piece and piece.color != test_board.turn:
                if test_board.is_attacked_by(test_board.turn, square):
                    # We're attacking an opponent piece
                    if piece.piece_type in [chess.QUEEN, chess.ROOK, chess.KNIGHT, chess.BISHOP]:
                        return True

        return False

    def _evaluate_position(self, board: chess.Board) -> str:
        """
        Evaluate position and return human-readable assessment.
        """
        if board.is_checkmate():
            return "Checkmate!"

        if board.is_stalemate():
            return "Stalemate"

        if board.is_check():
            return "King in check - forcing move"

        # Simple material count
        material = self._count_material(board)

        if material > 300:
            return f"Material advantage (+{material/100:.1f})"
        elif material < -300:
            return f"Material disadvantage ({material/100:.1f})"
        else:
            return "Approximately equal material"

    def _count_material(self, board: chess.Board) -> int:
        """Count material balance (positive = white ahead)"""
        material = 0

        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece:
                value = self._piece_value(piece.piece_type)
                material += value if piece.color == chess.WHITE else -value

        return material

    def _piece_value(self, piece_type: chess.PieceType) -> int:
        """Standard piece values"""
        values = {
            chess.PAWN: 100,
            chess.KNIGHT: 300,
            chess.BISHOP: 300,
            chess.ROOK: 500,
            chess.QUEEN: 900,
            chess.KING: 0
        }
        return values.get(piece_type, 0)

    def _is_better_move(self, node: CalculationNode, current_best: Optional[CalculationNode]) -> bool:
        """Determine if a move is better than the current best"""
        if current_best is None:
            return True

        # Checkmate is always best
        if "Checkmate" in node.evaluation:
            return True

        # Prefer forcing moves
        if node.is_forcing and not current_best.is_forcing:
            return True

        # Simple heuristic: prefer material advantage
        return "advantage" in node.evaluation.lower()

    def _log_thought(self, thought: str):
        """Add a thought to the chain of thought"""
        self.thought_process.append(thought)


def load_position_from_pgn(pgn_text: str) -> chess.Board:
    """
    Load a chess position from PGN text.

    Args:
        pgn_text: PGN string (can be a file path or PGN text)

    Returns:
        chess.Board at the final position in the PGN
    """
    # Try to read as file first
    try:
        with open(pgn_text, 'r') as f:
            pgn_content = f.read()
    except (FileNotFoundError, OSError):
        # Treat as PGN text directly
        pgn_content = pgn_text

    pgn_io = io.StringIO(pgn_content)
    game = chess.pgn.read_game(pgn_io)

    if game is None:
        raise ValueError("Invalid PGN format")

    # Get the final position by playing through all moves
    board = game.board()
    for move in game.mainline_moves():
        board.push(move)

    return board


def main():
    """Main entry point with command line argument support"""
    parser = argparse.ArgumentParser(
        description='Chess calculation agent that generates chain of thought for a position',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Using FEN notation
  python chess_agent.py --fen "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

  # Using PGN file
  python chess_agent.py --pgn game.pgn

  # Using PGN text
  python chess_agent.py --pgn "1. e4 e5 2. Nf3 Nc6"

  # Adjust calculation depth
  python chess_agent.py --fen "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5Q2/PPPP1PPP/RNB1K1NR w KQkq - 4 4" --depth 3
        """
    )

    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument(
        '--fen',
        type=str,
        help='Chess position in FEN (Forsyth-Edwards Notation) format'
    )
    group.add_argument(
        '--pgn',
        type=str,
        help='PGN file path or PGN text. Position will be taken from the end of the game.'
    )

    parser.add_argument(
        '--depth',
        type=int,
        default=2,
        help='Maximum calculation depth (default: 2)'
    )

    args = parser.parse_args()

    # Load position
    if args.fen:
        try:
            board = chess.Board(args.fen)
        except ValueError as e:
            print(f"Error: Invalid FEN string - {e}")
            return 1
    elif args.pgn:
        try:
            board = load_position_from_pgn(args.pgn)
        except Exception as e:
            print(f"Error: Invalid PGN - {e}")
            return 1
    else:
        # Default example position: Scholar's Mate setup
        print("No position provided. Using example position (Scholar's Mate setup)...\n")
        board = chess.Board()
        board.push_san("e4")
        board.push_san("e5")
        board.push_san("Bc4")
        board.push_san("Nc6")
        board.push_san("Qh5")
        board.push_san("Nf6")

    print("Position:")
    print(board)
    print(f"\nFEN: {board.fen()}")
    print(f"Turn: {'White' if board.turn == chess.WHITE else 'Black'}")

    print("\n" + "="*60)
    print("CALCULATING BEST MOVE")
    print("="*60 + "\n")

    calculator = ChessCalculator(max_depth=args.depth)
    thought_process = calculator.analyze_position(board)

    print(thought_process)
    return 0


if __name__ == "__main__":
    exit(main())
