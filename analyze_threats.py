#!/usr/bin/env python3
"""
Script to analyze a chess PGN and print pieces that are under threat at each position.
"""

import chess
import chess.pgn
import sys
from typing import Dict, List, Set
import argparse


def get_attackers(board: chess.Board, square: chess.Square) -> Set[chess.Square]:
    """Get all squares that are attacking a given square."""
    return board.attackers(not board.piece_at(square).color, square) if board.piece_at(square) else set()


def get_defenders(board: chess.Board, square: chess.Square) -> Set[chess.Square]:
    """Get all squares that are defending a given square."""
    return board.attackers(board.piece_at(square).color, square) if board.piece_at(square) else set()


def analyze_threats(board: chess.Board) -> Dict[str, List[Dict]]:
    """
    Analyze all pieces under threat on the board.
    Returns a dictionary with 'white' and 'black' keys, each containing a list of threatened pieces.
    """
    threats = {'white': [], 'black': []}

    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece is None:
            continue

        # Get attackers and defenders
        attackers = get_attackers(board, square)
        defenders = get_defenders(board, square)

        # A piece is under threat if it has attackers
        if attackers:
            color = 'white' if piece.color == chess.WHITE else 'black'
            square_name = chess.square_name(square)

            attacker_squares = [chess.square_name(sq) for sq in attackers]
            defender_squares = [chess.square_name(sq) for sq in defenders]

            threat_info = {
                'piece': piece.symbol(),
                'square': square_name,
                'attackers': attacker_squares,
                'defenders': defender_squares,
                'num_attackers': len(attackers),
                'num_defenders': len(defenders),
                'is_hanging': len(attackers) > len(defenders)
            }
            threats[color].append(threat_info)

    return threats


def print_threats(board: chess.Board, move_number: int = None, move: str = None):
    """Print all pieces under threat in the current position."""
    threats = analyze_threats(board)

    # Print header
    if move_number is not None and move is not None:
        print(f"\n{'='*70}")
        print(f"Position after move {move_number}: {move}")
        print(f"{'='*70}")
    else:
        print(f"\n{'='*70}")
        print("Current Position Analysis")
        print(f"{'='*70}")

    print(f"\nFEN: {board.fen()}")
    print()

    # Print the board
    print(board)
    print()

    # Print white's threatened pieces
    if threats['white']:
        print("WHITE pieces under threat:")
        print("-" * 70)
        for threat in threats['white']:
            status = "HANGING" if threat['is_hanging'] else "defended"
            print(f"  {threat['piece']} on {threat['square']} [{status}]")
            print(f"    Attacked by: {', '.join(threat['attackers'])} ({threat['num_attackers']})")
            print(f"    Defended by: {', '.join(threat['defenders'])} ({threat['num_defenders']})")
            print()
    else:
        print("WHITE pieces under threat: None\n")

    # Print black's threatened pieces
    if threats['black']:
        print("BLACK pieces under threat:")
        print("-" * 70)
        for threat in threats['black']:
            status = "HANGING" if threat['is_hanging'] else "defended"
            print(f"  {threat['piece']} on {threat['square']} [{status}]")
            print(f"    Attacked by: {', '.join(threat['attackers'])} ({threat['num_attackers']})")
            print(f"    Defended by: {', '.join(threat['defenders'])} ({threat['num_defenders']})")
            print()
    else:
        print("BLACK pieces under threat: None\n")


def analyze_pgn_file(pgn_file: str, show_all_moves: bool = False):
    """Analyze a PGN file and show threatened pieces."""
    with open(pgn_file) as f:
        game = chess.pgn.read_game(f)

        if game is None:
            print("Error: Could not read PGN file")
            return

        # Print game info
        print("\n" + "="*70)
        print("GAME INFORMATION")
        print("="*70)
        print(f"White: {game.headers.get('White', 'Unknown')}")
        print(f"Black: {game.headers.get('Black', 'Unknown')}")
        print(f"Result: {game.headers.get('Result', 'Unknown')}")
        print(f"Date: {game.headers.get('Date', 'Unknown')}")

        board = game.board()
        move_number = 0

        # Analyze starting position if requested
        if show_all_moves:
            print_threats(board, 0, "Starting position")

        # Iterate through all moves
        for move in game.mainline_moves():
            move_number += 1
            move_san = board.san(move)
            board.push(move)

            if show_all_moves:
                print_threats(board, move_number, move_san)

        # Always show final position
        if not show_all_moves:
            print_threats(board, move_number, "Final position")


def analyze_fen(fen: str):
    """Analyze a position from FEN string."""
    try:
        board = chess.Board(fen)
        print_threats(board)
    except ValueError as e:
        print(f"Error: Invalid FEN string - {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Analyze chess positions and show pieces under threat",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s game.pgn                    # Show threats in final position
  %(prog)s game.pgn --all              # Show threats at every move
  %(prog)s --fen "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        """
    )

    parser.add_argument('pgn_file', nargs='?', help='PGN file to analyze')
    parser.add_argument('--all', action='store_true', help='Show threats at every move (not just final position)')
    parser.add_argument('--fen', type=str, help='Analyze a specific FEN position instead of a PGN file')

    args = parser.parse_args()

    if args.fen:
        analyze_fen(args.fen)
    elif args.pgn_file:
        analyze_pgn_file(args.pgn_file, args.all)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
