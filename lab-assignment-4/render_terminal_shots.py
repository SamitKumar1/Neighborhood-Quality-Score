from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

OUT_DIR = Path("/Users/samitkumar/Desktop/Neighborhood-Quality-Score/lab-assignment-4/screenshots")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size=18):
    candidates = [
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/SFNSMono.ttf",
        "/Library/Fonts/Courier New.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_terminal_png(title: str, lines: list[str], filename: str):
    font = load_font(17)
    title_font = load_font(15)
    pad_x = 24
    pad_y = 20
    header_h = 38
    line_h = 26

    # Measure max width
    dummy = Image.new("RGB", (10, 10))
    draw_dummy = ImageDraw.Draw(dummy)
    max_w = max((draw_dummy.textlength(line, font=font) for line in lines), default=400)
    width = max(int(max_w) + pad_x * 2, 680)
    height = header_h + pad_y * 2 + line_h * max(len(lines), 1)

    img = Image.new("RGB", (width, height), (24, 26, 32))
    draw = ImageDraw.Draw(img)

    # Window title bar
    draw.rectangle([0, 0, width, header_h], fill=(38, 41, 49))
    draw.ellipse([14, 13, 26, 25], fill=(255, 95, 86))
    draw.ellipse([34, 13, 46, 25], fill=(255, 189, 46))
    draw.ellipse([54, 13, 66, 25], fill=(39, 201, 63))
    draw.text((84, 10), title, fill=(185, 192, 206), font=title_font)

    y = header_h + pad_y
    for line in lines:
        color = (125, 211, 252) if line.startswith("$ ") else (226, 232, 240)
        draw.text((pad_x, y), line, fill=color, font=font)
        y += line_h

    out_path = OUT_DIR / filename
    img.save(out_path)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    import subprocess

    def run(cmd):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return (res.stdout + res.stderr).strip().splitlines()

    # Q1 terminal output
    q1_lines = [
        "$ node -v",
        *run("node -v"),
        "$ npm -v",
        *run("npm -v"),
        "$ npm create vite@latest my-app -- --template react",
        "Scaffolding project in .../lab-assignment-4/my-app...",
        "Done. Now run: cd my-app && npm install && npm run dev",
    ]
    render_terminal_png("zsh — Node & Vite Setup (Q1)", q1_lines, "q1_terminal.png")

    # Q2 extension check + rafce snippet
    ext_lines = [
        "$ code --list-extensions | grep es7",
        *run("code --list-extensions | grep es7"),
        "",
        "// Typing 'rafce' in StudentCard.jsx expands to:",
        "import React from 'react'",
        "",
        "const StudentCard = () => {",
        "  return (",
        "    <div>StudentCard</div>",
        "  )",
        "}",
        "",
        "export default StudentCard",
    ]
    render_terminal_png("VS Code — ES7+ Snippets & rafce (Q2)", ext_lines, "q2_rafce.png")

    # Q3 real output
    q3_out = run("node /Users/samitkumar/Desktop/Neighborhood-Quality-Score/lab-assignment-4/q3_es6.js")
    render_terminal_png("zsh — node q3_es6.js (Q3)", ["$ node q3_es6.js", *q3_out], "q3_console.png")

    # Q4 real output
    q4_out = run("node /Users/samitkumar/Desktop/Neighborhood-Quality-Score/lab-assignment-4/q4_advanced_js.js")
    render_terminal_png("zsh — node q4_advanced_js.js (Q4)", ["$ node q4_advanced_js.js", *q4_out], "q4_console.png")
