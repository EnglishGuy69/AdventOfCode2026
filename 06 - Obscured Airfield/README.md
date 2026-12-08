

    2 3 3 3 2
    3 1     3
    3       3
    3       3
    2 3 3 3 2

Part 1 Approach:
The order we solve this is:
- Start with one corner e.g. [0,0]
- Run along the top edge first, looking for edge pieces (3 connections) or the other corner (2 connections).
- Move to row 2, and take advantage of the edges in column 0 - only choose from edge pieces to complete column 0. All other locations have at least two populated neighbors, so we:
  - Find the neighbors of the current position
  - Get the list of possible solution for the current position from that neighbor
  - Look at each possible solution and check how many neighbors are in the connections for those possible solutions. Only solutions who have 2+ neighbors should be selected.

I used https://www.desmos.com/calculator/mhq4hsncnh?lang=en to visualize the coordinates. This exposed that the size of the dots does not change.


