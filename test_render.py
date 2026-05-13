import sys, os
from termcanvas.ui.components import VirtualizedTable
from termcanvas.game.render import DrawBuffer
from termcanvas.ui.theme import ThemeManager

tm = ThemeManager("OPENCODE_DARK")
buf = DrawBuffer(80, 40)
table = VirtualizedTable(["ID", "Name", "Status"], [[0, "user_0", "Active"], [1, "user_1", "Idle"]], x=2, y=2, w=70, h=30)
table.render(buf, 0.0, tm.current)

for y in range(5):
    line = ""
    for x in range(30):
        entry = buf.text_overlay.get((x, y))
        if entry:
            line += entry[0]
        else:
            line += "."
    print(f"{y:02d} {line}")

print("---")
for py in range(10):
    line = ""
    for px in range(30):
        if buf.pixels[py, px].sum() > 0:
            line += "#"
        else:
            line += "."
    print(f"{py:02d} {line}")
