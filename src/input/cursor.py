class Cursor:
    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.x = cols // 2
        self.y = rows // 2

    def move(self, dx, dy):
        self.x = max(0, min(self.cols - 1, self.x + dx))
        self.y = max(0, min(self.rows - 1, self.y + dy))