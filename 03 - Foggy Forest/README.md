
```
C1      C2
#--------#
|        |
|        |
|        |
#--------#
C4      C3

```

```
         C2
C1       #
#               
         .       
                  #
        #         C3
        C4
```

Look for where C3.x >= C1.x and C3.y >= C1.y and (C1.x,C1.y) != (C3.x, C1.y)
i.e. top left, bottom right.

If we know C1 and C3 (where C3.y > C1.y), we can calculate the locations of
C2 and C4 - even if the square is lopsided.

dx = (C3.x - C1.x)/2
dy = (C3.y - C1.y)/2

CC = (C1.x+dx, C1.y+dy)  i.e. the center

C2 = (CC.x+dy)


Center = [x:(C3.x-C1.x)/2+min(C1.x,C3.x)][y:(C3.y-C1.y)/2+min(C1.y,C2.y)]


