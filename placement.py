import pcbnew

board = pcbnew.GetBoard()
U = 19.05
KX = KY = 59.525
NAV_X = 15.75


ROWS = [
    [(1,1), (7,1), (13,1), (19,1), (25,1), (30,1), (35,1), (41,1), (46,1), (51,1), (57,1), (63,1), (68,1), (73,1)],
    [(2,1), (8,1), (14,1), (20,1), (26,1), (31,1), (36,1), (42,1), (47,1), (52,1), (58,1), (64,1), (69,1), (74,2), (79, "N")],
    [(3,1.5), (9,1), (15,1), (21,1), (27,1), (32,1), (37,1), (43,1), (48,1), (53,1), (59,1), (65,1), (70,1), (75,1.5), (80, "N")],
    [(4,1.75), (10,1), (16,1), (22,1), (28,1), (33,1), (38,1), (44,1), (49,1), (54,1), (60,1), (66,1), (71,2.25),(81, "N")],
    [(5, 2.25), (11,1), (17,1), (23,1), (29,1), (34,1), (39,1), (45,1), (50,1), (55,1), (61,1), (72,1.75), (77,1), (82, "N")],
    [(6,1.25), (12,1.25), (18,1.25), (40,6.25), (56,1), (62,1), (67,1), (76,1), (78,1), (83,1)],
]

STABS = {
    "S1": "SW5",
    "S2": 'SW40',
    'S3': 'SW71',
    'S4': 'SW74'
}

SPACE = 'SW40'
SPACE_LED_OFFSETS = [-40,-20,0,20,40]

DIODE_OFFSETS = [7.4, -3.0]
LED_OFFSETS = [0.0,5.08]
CAP_OFFSETS = [0.0, 8.0]

def fp(ref):
    f = board.FindFootprintByReference(ref)
    if f is None:
        raise Exception("missing footprint " + ref)
    return f

def put(f,x,y,angle=0,back=False):
    if f.IsFlipped() != back:
        f.Flip(f.GetPosition(), False)
    f.SetOrientationDegrees(angle)
    f.SetPosition(pcbnew.VECTOR2I_MM(x, y))

def pad_net(f,num):
    for p in f.Pads():
        if p.GetNumber() == num:
            return p.GetNetname()
    return None

# switches and stabilizers placement

centre = {}
for r, row in enumerate(ROWS):
    col = 0.0
    y = KY + (r + 0.5) * U
    for num, w in row:
        if w == "N":
            x = KX + NAV_X * U
        else:
            x = KX + (col + w / 2) * U
            col += w
        centre['SW%d' % num] = (x, y)
        put(fp('SW%d' % num), x, y)
for stab, sw in STABS.items():
    put(fp(stab), *centre[sw])

# diodes placement

by_net = {}
for f in board.GetFootprints():
    for p in f.Pads():
        by_net.setdefault(p.GetNetname(), []).append(f)
for sw, (x, y) in centre.items():
    ned = pad_net(fp(sw), '2')
    diodes = [f for f in by_net.get(ned, []) if f.GetValue() == "1N4148"]
    if len(diodes) != 1:
        raise Exception("expected exactly one diode for net " + ned)
    put(diodes[0], x+DIODE_OFFSETS[0], y+DIODE_OFFSETS[1], 90, back=True)

# led placement
leds = [f for f in board.GetFootprints() if f.GetValue().startswith("SK6812")]
din = {pad_net(f, '3'): f for f in leds}
douts = {pad_net(f, '1') for f in leds}
first = [f for f in leds if pad_net(f, "3") not in douts]
if len(first) != 1:
    raise Exception("could not find the first LED in the chain")
chain = [first[0]]
while pad_net(chain[-1], '1') in din:
    chain.append(din[pad_net(chain[-1], '1')])

# led spots
slots = []
for r,row in enumerate(ROWS):
    spots = []
    for num, w in row:
        x,y = centre['SW%d' % num]
        if "SW%d" % num == SPACE:
            spots += [(x+d, y) for d in SPACE_LED_OFFSETS]
        else:
            spots.append((x, y))
    spots.sort()
    right_to_left = (r % 2 == 0)
    if right_to_left:
        spots.reverse()
    slots += [(x,y, 0 if right_to_left else 180) for x,y in spots]
if len(slots) != len(chain):
    raise Exception("%d LED spots but %d LEDs" % (len(slots), (len(chain))))
caps = sorted([f for f in board.GetFootprints() if f.GetValue() == "100nF"], key = lambda f: int(f.GetReference()[1:]))
for i, (led, (x, y, angle)) in enumerate(zip(chain, slots)):
    put(led, x + LED_OFFSETS[0], y + LED_OFFSETS[1], angle)
    led.Reference().SetVisible(False)
    put(caps[i], x + CAP_OFFSETS[0], y + CAP_OFFSETS[1], 0, back=True)

put(fp("R1"), 366.0, 72.0, 90, back=True)
put(fp("C88"), 384.5, 122.0, 0, back=True)

pcbnew.Refresh()
print("placed %d switches, %d LEDs, %d caps" % (len(centre), len(chain), len(caps)))