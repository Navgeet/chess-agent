I want to build an agent that can generate a chain of thought given a chess position. The approach should be calculation based. Example: https://www.reddit.com/r/chess/comments/1dwdfq3/chess_calculation_techniques_from_a_2400_who/

here's the text:
1. Find Candidate Moves

The first thing to do when calculating is find candidate moves. Candidates moves are your shortlist of the most promising moves in the position. Once you have your list, you calculate each move until you find the best one, or a winning move. Candidate moves are essential to organise your approach and save time. Sometimes when I'm being loose and not using Candidate Moves, I find that I've spent 20 minutes thinking and I still have no idea what to do because my thoughts are all over the place.

If all of your candidate moves are unsatisfactory, you should return to the drawing board to find more candidate moves. Often you can use what you have learnt in analysing the first set of candidate moves to find better candidate moves. Repeat this process until you've found a good move.

2. Consider Checks, Captures, and Threats (Attacks)

For the simple reason that they often tend be great moves, and are easier to calculate as they are more forcing. This is also the easiest way to avoid blunders - always calculate your opponents checks, captures and threats after your planned move. Just do it - I guarantee you elo gains unless your a master already.

3. Calculate Forcing Moves First

Calculating takes a lot of time so it's important that we be as efficient as possible. Forcing moves are moves where your opponent only has limited options, which makes them much easier to calculate. By calculating forcing moves first, you can save time because if the forcing move is good you won’t need to calculate moves which branch out into lots of possibilities. This is also why Checks, Captures, Threats should always be candidate moves.

4. Practice Visualisation

Key to calculating deeper. In a game situation, we can’t move the chess pieces when calculating, so we need to use our visualisation. Get into the habit of imagining the pieces moving in your head, and holding positions in your head to evaluate. Stop moving pieces around freely when you're analysing and get using those visualisation muscles! It's brain gym time!

5. Find the defence, break the defence

I learnt this from the Indian team at the World U16 Chess Olympiad (some really great guys!) and it stuck with me. When calculating your own candidate move, find your opponent's defence to it. And then once you’ve found the defence, find a way to break that defence. This is how brilliant ideas are found, and also blunders are avoided.



