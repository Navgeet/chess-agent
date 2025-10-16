# Chess Agent with Calculation-Based Chain of Thought

A chess agent that generates human-like calculation chains of thought based on techniques from a 2400-rated player.

## Calculation Techniques

The agent implements these key principles:

1. **Find Candidate Moves** - Identifies the most promising moves, prioritizing:
   - Checks
   - Captures
   - Threats (attacks on valuable pieces)

2. **Calculate Forcing Moves First** - Analyzes moves with limited opponent responses first, as they're easier to calculate and save time

3. **Find the Defense, Break the Defense** - For each candidate move, identifies the opponent's best defense and finds ways to break it

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from chess_agent import ChessCalculator
import chess

# Create a position
board = chess.Board()
# ... set up your position ...

# Analyze the position
calculator = ChessCalculator(max_depth=3)
thought_process = calculator.analyze_position(board)

print(thought_process)
```

## Example

Run the example:

```bash
python chess_agent.py
```

This will analyze a sample position and output the complete chain of thought, including:
- Candidate move identification
- Move prioritization (forcing moves first)
- Deep calculation with opponent defenses
- Final decision with reasoning

## Features

- **Candidate Move Finder**: Automatically identifies checks, captures, and threats
- **Forcing Move Prioritization**: Analyzes forcing moves before positional moves
- **Defense Analysis**: For each candidate, finds opponent's best defense
- **Human-Readable Output**: Generates natural language explanations of the calculation process
- **Adjustable Depth**: Control how deep the agent calculates

## Architecture

- `CandidateMove`: Represents a candidate move with type and forcing level
- `CalculationNode`: Node in the calculation tree with position evaluation
- `ChessCalculator`: Main engine that generates chain of thought

## Future Improvements

- Integration with chess engines for more accurate evaluation
- Pattern recognition for common tactical motifs
- Opening book knowledge
- Endgame tablebase integration
- More sophisticated position evaluation
