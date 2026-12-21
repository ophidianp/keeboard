import pcbnew

board = pcbnew.GetBoard()
mm = pcbnew.FromMM


switches = []
diodes = []

for fp in board.GetFootprints():
    name = str(fp.GetFPID().GetLibItemName())
    if name.startswith("SW_MX_HS"):
        switches.append(fp)
    if "SOD" in name:
        diodes.append(fp)


flipped = 0
for sw in switches:
    if not sw.IsFlipped():
        angle = sw.GetOrientation()
        sw.Flip(sw.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        sw.SetOrientation(angle + pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T))
        flipped += 1


moved = 0
for sw in switches:
    p = sw.GetPosition()
    d = min(diodes, key=lambda f: (f.GetPosition().x - p.x)**2 + (f.GetPosition().y - p.y) ** 2)
    d.SetPosition(pcbnew.VECTOR2I(p.x + mm(7.4), p.y + mm(3.0)))
    moved += 1

pcbnew.Refresh()

print(f'switches flipped: {flipped}, diodes moved: {moved}')