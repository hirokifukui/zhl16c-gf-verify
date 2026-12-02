"""Common profile grid (air, square profiles): depths 18-60 m step 3, bottom times, GF pairs; descent 18 m/min."""
DEPTHS = list(range(18, 61, 3))
BT = [10, 15, 20, 25, 30, 40, 50, 60]
GF = [(30, 70), (40, 85), (50, 80), (20, 85), (35, 75), (100, 100)]
RATE = 18
def rows():
    for d in DEPTHS:
        for bt in BT:
            if bt <= d / RATE + 1:
                continue
            for gl, gh in GF:
                yield d, bt, gl, gh


if __name__ == "__main__":
    # writes grid_in.txt lines: depth bt gfl gfh descent_rate
    for d, bt, gl, gh in rows():
        print(d, bt, gl, gh, RATE)
