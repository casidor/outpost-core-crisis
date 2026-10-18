FIELD_WIDTH = 20
FIELD_HEIGHT = 15
TILE_TYPES = {
    "ground": 0,
    "rock": 1
}

def build_field():
    field = []
    for y in range(FIELD_HEIGHT):
        row = []
        for x in range(FIELD_WIDTH):
            if x == 0 or y == 0 or x == FIELD_WIDTH - 1 or y == FIELD_HEIGHT - 1:
                row.append(TILE_TYPES["rock"])
            else:
                row.append(TILE_TYPES["ground"])
        field.append(row)
    return field