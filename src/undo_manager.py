class UndoManager:
    def __init__(self):
        self.undo_stack = []
        self.redo_stack = []
        self.max_depth = 10  # Limit memory usage

    def push_state(self, state_bytes):
        self.undo_stack.append(state_bytes)
        if len(self.undo_stack) > self.max_depth:
            self.undo_stack.pop(0)
        self.redo_stack.clear() # New action clears redo

    def can_undo(self):
        return len(self.undo_stack) > 0

    def can_redo(self):
        return len(self.redo_stack) > 0

    def undo(self, current_state_bytes):
        if not self.can_undo():
            return None
        
        # Save current state to redo stack
        self.redo_stack.append(current_state_bytes)
        
        return self.undo_stack.pop()

    def redo(self, current_state_bytes):
        if not self.can_redo():
            return None
            
        # Save current state to undo stack
        self.undo_stack.append(current_state_bytes)
        
        return self.redo_stack.pop()
