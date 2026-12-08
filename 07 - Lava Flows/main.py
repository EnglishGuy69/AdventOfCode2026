from typing import Optional
from enum import Enum

class StepNotFound(Exception):
    pass

class Node:
    def __init__(self, instructions_set: InstructionsSet, name: str):
        self.instructions_set = instructions_set
        self.name = name
        self.child_relationships: list[InstructionStep] = []
        self.parent_relationships: list[InstructionStep] = []
        self.position: Optional[tuple[int, int]] = None

    def set_position(self, position: tuple[int, int]):
        self.position = position
        self.refresh_relationships()

    def refresh_relationships(self):
        for child in self.child_relationships:
            child.on_parent_node_changed(self)

        for parent in self.parent_relationships:
            parent.on_child_node_changed(self)

    def __str__(self):
        return f'{self.name} ({self.position or "-"})'

class InstructionsSet:
    def __init__(self):
        self.instructions: list[InstructionStep] = []
        self.nodes: list[Node] = []

    def find_node(self, name: str) -> Optional[Node]:
        for node in self.nodes:
            if node.name == name:
                return node
        return None

    # def find_steps(self, step_name: str) -> list[InstructionStep]:
    #     matches = [i for i in self.instructions if i.step_name == step_name]
    #     if not matches:
    #         return []
    #
    #     return matches
    #
    # def find_referenced_steps(self, step_name: str) -> list[InstructionStep]:
    #     matches = [i for i in self.instructions if i.references_step(step_name)]
    #     if not matches:
    #         return []
    #
    #     return matches

    # def get_position_from(self, step_name: str) -> tuple[int,int]:
    #     possible_steps = self.find_steps(step_name)
    #
    #     dead_ends: list[InstructionStep] = []
    #     found_position: Optional[tuple[int,int]] = None
    #     for step in possible_steps:
    #         p = step.get_position()
    #         if p is not None:
    #             if found_position is not None:
    #                 assert found_position == p
    #             found_position = p
    #         else:
    #             dead_ends.append(step)
    #
    #     if found_position is not None:
    #         for step in dead_ends:
    #             if step.cached_position is None:
    #                 step._set_position(found_position)
    #
    #     return found_position


# ################## Base Class: InstructionStep ##################
class InstructionStep:
    def __init__(self, instructions_set: InstructionsSet, step_name: str):
        self.child_nodes: list[Node] = []
        self.parent_node: Node

        instructions_set.instructions.append(self)

        node = instructions_set.find_node(step_name)
        if node is None:
            node = Node(instructions_set, step_name)
            instructions_set.nodes.append(node)
        node.child_relationships.append(self)
        self.parent_node = node

        for child_node_name in self.get_child_node_names():
            child_node = instructions_set.find_node(child_node_name)
            if child_node is None:
                child_node = Node(instructions_set, child_node_name)
                instructions_set.nodes.append(child_node)
            self.child_nodes.append(child_node)
            child_node.parent_relationships.append(self)

        self.instructions_set = instructions_set
        self.step_name = step_name.strip().upper()
        self.cached_position: Optional[tuple[int,int]] = None

    def is_solvable(self) -> bool:
        raise NotImplementedError

    def on_child_node_changed(self, child_node: Node):
        return

    def on_parent_node_changed(self, child_node: Node):
        return

    def get_child_node_names(self) -> list[str]:
        return []

    def get_child_nodes(self) -> list[Node]:
        return []

    # def _get_position(self) -> Optional[tuple[int,int]]:
    #     raise NotImplementedError()
    #
    # def _set_position(self, position: tuple[int,int]) -> None:
    #     raise NotImplementedError()
    #
    # def references_step(self, step_name: str) -> bool:
    #     return False
    #
    # @property
    # def parents(self) -> list[InstructionStep]:
    #     return self.instructions_set.find_referenced_steps(self.step_name)
    #
    # @property
    # def children(self) -> list[InstructionStep]:
    #     return []
    #
    # def infer_from_parent(self) -> bool:
    #     parents = self.parents
    #     for parent in parents:
    #         if parent.cached_position is None:
    #             parent.infer_from_parent()
    #             if parent.cached_position is not None:
    #                 parent.propagate_down()
    #         else:
    #             parent.propagate_down()
    #
    # def propagate_down(self) -> bool:
    #     return False
    #
    # def get_position(self) -> tuple[int,int]:
    #     if self.cached_position is not None:
    #         return self.cached_position
    #
    #     possible_steps = self.instructions_set.find_steps(self.step_name)
    #
    #     dead_ends = []
    #     found_position:Optional[tuple[int,int]] = None
    #     for step in possible_steps:
    #         p = step._get_position()
    #         if p is not None:
    #             assert found_position is None
    #             found_position = p
    #         else:
    #             dead_ends.append(step)
    #
    #     if found_position is not None:
    #         for step in dead_ends:
    #             step._set_position(found_position)
    #         self.cached_position = found_position
    #
    #     return found_position
    #
    def __str__(self):
        return f'{self.step_name} ({self.cached_position or "-"})'

# ################## Is At ##################
class IsAtInstruction(InstructionStep):
    def __init__(self, instructions_set: InstructionsSet, step_name: str, x: int, y: int) -> None:
        super().__init__(instructions_set, step_name)
        self.x = x
        self.y = y
        self.cached_position = self.x, self.y
        self.parent_node.set_position((x,y))

    def is_solvable(self) -> bool:
        if self.x is not None and self.y is not None and self.cached_position is None:
            return True
        else:
            return False

# ################## Is Relative to other step ##################
class IsRelativeInstruction(InstructionStep):
    def __init__(self,
                 instructions_set: InstructionsSet,
                 step_name: str,
                 dx: int,
                 dy: int,
                 other_step: str) -> None:
        self.dx = dx
        self.dy = dy
        self.other_step = other_step
        super().__init__(instructions_set, step_name)

    def is_solvable(self) -> bool:
        assert len(self.child_nodes) == 1

        if self.cached_position is not None:
            return False

        for node in self.child_nodes:
            if node.position is not None:
                return True

        if self.parent_node is not None and self.parent_node.position is not None:
            return True

        return False

    def on_child_node_changed(self, child_node: Node):
        assert child_node.name == self.other_step
        if self.parent_node.position is None and child_node.position is not None:
            x,y = child_node.position
            x1,y1 = x+self.dx, y+self.dy
            self.parent_node.set_position((x1,y1))
            self.cached_position = (x1,y1)

    def on_parent_node_changed(self, parent_node: Node):
        assert parent_node.name == self.step_name

        x, y = parent_node.position
        self.cached_position = (x, y)
        child_node = self.instructions_set.find_node(self.other_step)
        if child_node and child_node.position is None and parent_node.position is not None:
            x1,y1 = x-self.dx, y-self.dy
            child_node.set_position((x1,y1))

    def get_child_node_names(self) -> list[str]:
        return [self.other_step]

    # def propagate_down(self) -> bool:
    #     if self.cached_position is not None:
    #         children = self.children
    #         for child in children:
    #             x,y = self.cached_position
    #             x1,y1 = x-self.dx, y-self.dy
    #             child._set_position((x1,y1))
    #             child.propagate_down()

    # @property
    # def children(self) -> list[InstructionStep]:
    #     return self.instructions_set.find_steps(self.other_step)

    # def references_step(self, step_name: str) -> bool:
    #     return self.other_step == step_name

    # def _get_position(self) -> Optional[tuple[int,int]]:
    #     position = self.instructions_set.get_position_from(self.other_step)
    #     if position is not None:
    #         x, y = position
    #     else:
    #         return None
    #
    #     position = x+self.dx, y+self.dy
    #     self.cached_position = position
    #     return position

    # def _set_position(self, position: tuple[int,int]) -> None:
    #     return

class IsBetweenInstruction(InstructionStep):
    def __init__(self,
                 instructions_set: InstructionsSet,
                 step_name: str,
                 step_1: str,
                 step_2: str) -> None:
        self.step_1 = step_1
        self.step_2 = step_2
        super().__init__(instructions_set, step_name)
        self.node_1 = self.instructions_set.find_node(self.step_1)
        self.node_2 = self.instructions_set.find_node(self.step_2)
        assert self.node_1 is not None
        assert self.node_2 is not None

    def is_solvable(self) -> bool:
        if self.cached_position:
            return False

        if self.node_1.position is not None and self.node_2.position is not None:
            return True
        elif self.node_1.position is not None and self.parent_node.position is not None:
            return True
        elif self.node_2.position is not None and self.parent_node.position is not None:
            return True
        else:
            return False

    def on_child_node_changed(self, child_node: Node):
        # If either child now has a position and the other child already had a position...update parent...
        if ((child_node.name == self.step_1 and
             self.node_2.position is not None and
             self.parent_node.position is None)
            or
            (child_node.name == self.step_2 and
             self.node_1.position is not None and
             self.parent_node.position is None)):
                x1, y1 = self.node_1.position
                x2, y2 = self.node_2.position
                px, py = (int((x1+x2)/2), int((y1+y2)/2))
                parent_position = (px, py)
                self.parent_node.set_position(parent_position)
                self.cached_position = parent_position

    def on_parent_node_changed(self, parent_node: Node):
        # If children are already set, skip
        if self.node_1.position is not None and self.node_2.position is not None:
            return False

        x, y = parent_node.position
        self.cached_position = (x, y)
        if self.node_1.position is not None and parent_node.position is not None:
            x1, y1 = self.node_1.position
            x2, y2 = (int(2*x-x1), int(2*y-y1))
            p2 = (x2, y2)
            self.node_2.set_position(p2)
        elif self.node_2.position is not None and parent_node.position is not None:
            x2, y2 = self.node_2.position
            x1, y1 = (int(2*x-x2), int(2*y-y2))
            p1 = (x1, y1)
            self.node_1.set_position(p1)

    def get_child_node_names(self) -> list[str]:
        return [self.step_1, self.step_2]

    # def propagate_down(self) -> bool:
    #     if self.cached_position is None:
    #         return False
    #
    #     all_children = self.children
    #     step_1_children = [c for c in all_children if c.step_name == self.step_1]
    #     step_2_children = [c for c in all_children if c.step_name == self.step_2]
    #
    #     step_1_positions = [p.cached_position for p in step_1_children if p.cached_position is not None]
    #     step_1_position: Optional[tuple[int,int]] = step_1_positions[0] if len(step_1_positions) > 0 else None
    #
    #     step_2_positions = [p.cached_position for p in step_2_children if p.cached_position is not None]
    #     step_2_position: Optional[tuple[int,int]] = step_2_positions[0] if len(step_2_positions) > 0 else None
    #
    #     if step_1_position is not None and step_2_position is not None:
    #         return True
    #
    #     if step_1_position is not None and step_2_position is None:
    #         x,y = self.cached_position
    #         x1,y1 = step_1_position
    #         step_2_position = (2*x-x1, 2*y-y1)
    #
    #         for c2 in step_2_children:
    #             if c2.cached_position is None:
    #                 c2._set_position(step_2_position)
    #                 c2.propagate_down()
    #
    #     elif step_2_position is not None and step_1_position is None:
    #         x,y = self.cached_position
    #         x2,y2 = step_2_position
    #         step_1_position = (2*x-x2, 2*y-y2)
    #
    #         for c1 in step_1_children:
    #             if c1.cached_position is None:
    #                 c1._set_position(step_1_position)
    #                 c1.propagate_down()

    # @property
    # def children(self) -> list[InstructionStep]:
    #     return self.instructions_set.find_steps(self.step_1) + self.instructions_set.find_steps(self.step_2)
    #
    # def references_step(self, step_name: str) -> bool:
    #     return step_name in [self.step_1, self.step_2]
    #
    # def _get_position(self) -> Optional[tuple[int,int]]:
    #     pos1 = self.instructions_set.get_position_from(self.step_1)
    #     pos2 = self.instructions_set.get_position_from(self.step_2)
    #
    #     if pos1 is None or pos2 is None:
    #         return None
    #
    #     x1, y1 = pos1
    #     x2, y2 = pos2
    #
    #     position = int((x1+x2)/2), int((y1+y2)/2)
    #     self.cached_position = position
    #     return position
    #
    # def _set_position(self, position: tuple[int,int]) -> None:
    #     if self.cached_position is not None:
    #         assert self.cached_position == position
    #         return
    #
    #     pos1 = self.instructions_set.get_position_from(self.step_1)
    #     pos2 = self.instructions_set.get_position_from(self.step_2)
    #
    #     if pos1 is not None and pos2 is not None:
    #         assert ((pos1[0]+pos2[0])/2, (pos1[1]+pos2[1])/2) == position
    #
    #     # position = (pos1 + pos2) /2
    #     # pos1 = position*2 - pos2 etc.
    #     if pos1 is None and pos2 is not None:
    #         step1s = self.instructions_set.find_step(self.step_1)
    #         pos1 = (position[0]*2-pos2[0], position[1]*2-pos2[1])
    #         for step1 in step1s:
    #             step1._set_position(pos1)
    #     elif pos2 is None and pos1 is not None:
    #         step2s = self.instructions_set.find_step(self.step_2)
    #         pos2 = (position[0]*2-pos1[0], position[1]*2-pos1[1])
    #         for step2 in step2s:
    #             step2._set_position(pos2)

class Solution:
    def __init__(self, filename: str):
        self.expected_answer_1 = None
        self.instruction_set = InstructionsSet()
        self.instructions: list[InstructionStep] = []

        with open(filename, "r") as f:
            for row in f.readlines():
                if row.find('#Answer:') >= 0:
                    answer = row.split('#Answer:')[-1].strip()
                    self.expected_answer_1 = tuple([int(x) for x in answer.split(',')])
                    continue

                if row.find('is at') >= 0:
                    step_name, arguments = row.strip().split('is at')
                    step_name = step_name.strip()
                    x,y = [int(n) for n in arguments.split(',')]
                    self.instructions.append(IsAtInstruction(self.instruction_set,
                                                             step_name=step_name,
                                                             x=int(x),
                                                             y=int(y)))
                elif row.find('is between') >= 0:
                    step_name, arguments = row.strip().split('is between')
                    step_name = step_name.strip()
                    step_1, step_2 = arguments.split(' and ')
                    self.instructions.append(IsBetweenInstruction(self.instruction_set,
                                                                  step_name=step_name,
                                                                  step_1=step_1.strip(),
                                                                  step_2=step_2.strip()))
                elif row.find('is') >= 0:
                    step_name, arguments = row.strip().split('is')
                    step_name = step_name.strip()
                    deltas, other_step = arguments.split(' from ')
                    deltas = [int(n) for n in deltas.split(',')]
                    self.instructions.append(IsRelativeInstruction(self.instruction_set,
                                                                   step_name=step_name,
                                                                   dx=int(deltas[0]),
                                                                   dy=int(deltas[1]),
                                                                   other_step=other_step))
                else:
                    raise ValueError('Invalid instruction format')
        pass

    def populate_nodes(self):
        populated_nodes = [n for n in self.instruction_set.nodes if n.position is not None]
        for n in populated_nodes:
            n.refresh_relationships()

        unpopulated_nodes = [n for n in self.instruction_set.nodes if n.position is None]


    def solve_1(self):
        self.populate_nodes()
        shovel = self.instruction_set.find_node('SHOVEL')
        self.search_nodes(shovel)
        if self.expected_answer_1 is not None:
            assert self.expected_answer_1 == shovel.position
        return shovel.position

    # def propagate_up(self, step: InstructionStep):
    #     _ = step._get_position()
    #     parents = self.instruction_set.find_referenced_steps(step.step_name)
    #     for parent in parents:
    #         self.propagate_up(parent)

    def search_nodes(self, node: Node, searched: Optional[list[Node]]=None) -> Optional[Node]:
        if searched is None:
            searched = []

        if node in searched:
            return None

        if node.position is not None:
            node.refresh_relationships()

        searched.append(node)

        child_relationships = node.child_relationships
        for child_relationship in child_relationships:
            child_nodes = child_relationship.child_nodes
            for child_node in child_nodes:
                self.search_nodes(child_node,searched)

        parent_relationships = node.parent_relationships
        for parent_relationship in parent_relationships:
            self.search_nodes(parent_relationship.parent_node,searched)

    def solve_2(self):
        '''
        !!!!! Solve 2 does NOT WORK. I could not get the solution today. See cheat_part_2.py for the actual solution
        to both Part 1 and Part 2 using the z3 library. The approach I used - to work up and down from the known
        locations (e.g. A is at 123,456) and then inferring children based on the parent or thaving two of the three
        numbers did not appear to work. Based on the z3 library, it appears there is enough information in the
        data set, but I could not find it.
        :return:
        '''
        populated_nodes = [n for n in self.instruction_set.nodes if n.position is not None]
        self.populate_nodes()

        solvable = [i for i in self.instructions if i.is_solvable()]

        x = self.instruction_set.find_node('X')
        populated_nodes = [n for n in self.instruction_set.nodes if n.position is not None]
        self.search_nodes(x)
        populated_nodes = [n for n in self.instruction_set.nodes if n.position is not None]

        return None   # Did not find the solution today :-(

if __name__ == '__main__':
    sol_test_1 = Solution("test-1.txt")
    ans_test_1 = sol_test_1.solve_1()
    print("Test 1 answer:", ans_test_1)

    sol = Solution("data-1.txt")
    ans1 = sol.solve_1()
    print("Answer 1:", ans1)

    ans2 = sol.solve_2()
    print("Answer 2:", ans2)
