from pathlib import Path
from PIL import Image, ImageChops
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE = Path("/Users/samitkumar/Desktop/Neighborhood-Quality-Score/lab-assignment-4")
SHOTS = BASE / "screenshots"
CROPPED = SHOTS / "cropped"
APP_SRC = BASE / "my-app" / "src"
OUT_DOCX = BASE / "Lab_Assignment_4_React.docx"


def crop_uniform_margin(img_path: Path, pad: int = 44) -> Path:
    """Trim large uniform outer canvas padding while keeping a clean margin."""
    CROPPED.mkdir(parents=True, exist_ok=True)
    im = Image.open(img_path).convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((0, 0)))
    diff = ImageChops.difference(im, bg)
    bbox = diff.getbbox()
    if not bbox:
        return img_path
    x0, y0, x1, y1 = bbox
    crop_box = (
        max(0, x0 - pad),
        max(0, y0 - pad),
        min(im.width, x1 + pad),
        min(im.height, y1 + pad),
    )
    out_path = CROPPED / img_path.name
    im.crop(crop_box).save(out_path)
    return out_path


def set_cell_background(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=120, bottom=120, left=180, right=180):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_code_block(doc: Document, label: str, code_text: str):
    p_lbl = doc.add_paragraph()
    p_lbl.paragraph_format.space_before = Pt(6)
    p_lbl.paragraph_format.space_after = Pt(2)
    r_lbl = p_lbl.add_run(label)
    r_lbl.bold = True
    r_lbl.font.size = Pt(10)
    r_lbl.font.color.rgb = RGBColor(30, 58, 138)

    table = doc.add_table(rows=1, cols=1)
    table.autofit = False
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, "F1F5F9")
    set_cell_margins(cell, top=110, bottom=110, left=160, right=160)

    # Subtle border
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="single" w:sz="12" w:space="0" w:color="2563EB"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        "</w:tcBorders>"
    )
    cell._tc.get_or_add_tcPr().append(tcBorders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(code_text.rstrip())
    run.font.name = "Menlo"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(15, 23, 42)


def add_screenshot(doc: Document, img_path: Path, caption: str, width_in: float = 5.6):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(2)
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    r_cap = p_cap.add_run(caption)
    r_cap.italic = True
    r_cap.font.size = Pt(9.5)
    r_cap.font.color.rgb = RGBColor(71, 85, 105)


def add_question_heading(doc: Document, title: str, prompt_summary: str):
    h = doc.add_heading(title, level=1)
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(4)
    for r in h.runs:
        r.font.color.rgb = RGBColor(29, 78, 216)
        r.font.size = Pt(14)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(prompt_summary)
    r.font.size = Pt(10.5)
    r.font.color.rgb = RGBColor(51, 65, 85)


def add_note(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(30, 41, 59)


def build():
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    # Default Normal font
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)

    # Document Header / Title
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_after = Pt(4)
    r_title = title_p.add_run("Lab Assignment 4: Frontend Development Using React")
    r_title.bold = True
    r_title.font.size = Pt(18)
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    meta_p = doc.add_paragraph()
    meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta_p.paragraph_format.space_after = Pt(16)
    r_meta = meta_p.add_run(
        "Course: Frontend Development   |   Unit: Frontend Development Using React   |   Date: Nov 30, 2026"
    )
    r_meta.font.size = Pt(10)
    r_meta.font.color.rgb = RGBColor(71, 85, 105)

    # Q1
    add_question_heading(
        doc,
        "1. Setup",
        "Install Node.js, check versions with node -v and npm -v, create a React app with Vite, run npm run dev, and capture the default page.",
    )
    add_code_block(
        doc,
        "Terminal Commands:",
        "node -v\n"
        "# v24.19.0\n\n"
        "npm -v\n"
        "# 11.17.0\n\n"
        "npm create vite@latest my-app -- --template react\n"
        "cd my-app\n"
        "npm install\n"
        "npm run dev",
    )
    add_screenshot(doc, SHOTS / "q1_terminal.png", "Figure 1a: Node.js, npm versions and Vite project scaffolding output", 5.6)
    add_screenshot(doc, SHOTS / "q1_vite_default.png", "Figure 1b: Default Vite + React starter page running at http://localhost:5173/", 4.8)

    # Q2
    add_question_heading(
        doc,
        "2. IDE Plugins (ES7+ React/Redux/React-Native snippets)",
        'Install the VS Code extension "ES7+ React/Redux/React-Native snippets" (dsznajder.es7-react-js-snippets) and show the component created by typing rafce.',
    )
    add_code_block(
        doc,
        "Extension Installation & Component Generated by rafce (StudentCard.jsx):",
        "# Install extension via VS Code CLI\n"
        "code --install-extension dsznajder.es7-react-js-snippets\n\n"
        "// Typing 'rafce' in StudentCard.jsx generates:\n"
        "import React from 'react'\n\n"
        "const StudentCard = () => {\n"
        "  return (\n"
        "    <div>StudentCard</div>\n"
        "  )\n"
        "}\n\n"
        "export default StudentCard",
    )
    add_screenshot(doc, SHOTS / "q2_rafce.png", "Figure 2: Installed extension verification and rafce snippet expansion", 5.6)

    # Q3
    add_question_heading(
        doc,
        "3. ES6 Features",
        "Write a program using an arrow function, template literal, array destructuring, and the spread operator, and print the output to the console.",
    )
    add_code_block(doc, "Code (q3_es6.js):", (BASE / "q3_es6.js").read_text())
    add_screenshot(doc, SHOTS / "q3_console.png", "Figure 3: Console output of node q3_es6.js", 5.8)

    # Q4
    add_question_heading(
        doc,
        "4. Advanced JavaScript",
        'Use map() to double [1, 2, 3, 4, 5], filter() to keep only even numbers, and write an async function that waits 2 seconds and prints "Done".',
    )
    add_code_block(doc, "Code (q4_advanced_js.js):", (BASE / "q4_advanced_js.js").read_text())
    add_screenshot(doc, SHOTS / "q4_console.png", "Figure 4: Console output of node q4_advanced_js.js", 5.6)

    # Q5
    add_question_heading(
        doc,
        "5. DOM vs Virtual DOM",
        "Build a click counter in plain HTML/JS using document.getElementById() and in React using useState, and observe the updated DOM node.",
    )
    add_code_block(doc, "Plain HTML + JS Counter (q5_plain_dom.html):", (BASE / "q5_plain_dom.html").read_text())
    add_code_block(doc, "React Counter using useState (Q5Counter.jsx):", (APP_SRC / "components" / "Q5Counter.jsx").read_text())
    add_note(
        doc,
        "DOM Update Comparison: After clicking the button 3 times in both implementations, only the inner text inside "
        "<span id=\"count\">3</span> (plain HTML/JS via direct DOM manipulation) and <span id=\"react-count\">3</span> "
        "(React via Virtual DOM diffing) updates, leaving the parent card and button elements intact. "
        "(Note: Screenshots below capture the rendered browser viewports after 3 clicks; in Chrome DevTools → Elements, "
        "the purple flash highlights only that <span> text node on each click.)",
    )
    add_screenshot(doc, crop_uniform_margin(SHOTS / "q5_plain_dom.png"), "Figure 5a: Plain HTML + JS counter after 3 clicks (updates <span id='count'>)", 4.6)
    add_screenshot(doc, crop_uniform_margin(SHOTS / "q5_react_vdom.png"), "Figure 5b: React useState counter after 3 clicks (updates <span id='react-count'>)", 4.6)

    # Q6
    add_question_heading(
        doc,
        "6. JSX and Elements",
        'Create a heading "Welcome to React" using both JSX and React.createElement, showing that both produce identical output.',
    )
    add_code_block(doc, "Code (Q6JsxVsCreateElement.jsx):", (APP_SRC / "components" / "Q6JsxVsCreateElement.jsx").read_text())
    add_screenshot(doc, crop_uniform_margin(SHOTS / "q6_jsx_vs_create_element.png"), "Figure 6: Identical 'Welcome to React' headings rendered via JSX and React.createElement", 4.8)

    # Q7
    add_question_heading(
        doc,
        "7. Components and Props",
        "Create a Student component displaying a student's name and course using props, and render it 3 times in App with different names.",
    )
    add_code_block(doc, "Student Component (Student.jsx):", (APP_SRC / "components" / "Student.jsx").read_text())
    add_code_block(
        doc,
        "App Usage (rendering Student 3 times):",
        (APP_SRC / "components" / "Q7StudentProps.jsx").read_text(),
    )
    add_screenshot(doc, crop_uniform_margin(SHOTS / "q7_student_props.png"), "Figure 7: Three Student components rendered with different name and course props", 4.8)

    # Q8
    add_question_heading(
        doc,
        "8. State and Events",
        "Build a counter with + and − buttons using useState and onClick.",
    )
    add_code_block(doc, "Code (Q8CounterButtons.jsx):", (APP_SRC / "components" / "Q8CounterButtons.jsx").read_text())
    add_screenshot(doc, crop_uniform_margin(SHOTS / "q8_counter.png"), "Figure 8: State & Events counter verified at 3 (4 increments, 1 decrement)", 4.2)

    # Q9
    add_question_heading(
        doc,
        "9. Rendering Lists and Styling",
        "Store 5 fruit names in an array, render them as a list using map() with a key, and style the list with a background colour and padding using CSS.",
    )
    add_code_block(doc, "Component Code (Q9FruitList.jsx):", (APP_SRC / "components" / "Q9FruitList.jsx").read_text())
    add_code_block(doc, "CSS Styling (Q9FruitList.css):", (APP_SRC / "components" / "Q9FruitList.css").read_text())
    add_screenshot(doc, crop_uniform_margin(SHOTS / "q9_fruit_list.png"), "Figure 9: 5-fruit list rendered with map() + key and styled with CSS", 4.4)

    # Q10
    add_question_heading(
        doc,
        "10. React vs React Native",
        'Create a "Hello Students" card in React using div and h1, and the same card in React Native on snack.expo.dev using View, Text, and StyleSheet.',
    )
    add_code_block(doc, "React Web Card (Q10HelloCard.jsx):", (APP_SRC / "components" / "Q10HelloCard.jsx").read_text())
    add_code_block(doc, "React Web CSS (Q10HelloCard.css):", (APP_SRC / "components" / "Q10HelloCard.css").read_text())
    add_code_block(doc, "React Native Card on snack.expo.dev (App.js):", (BASE / "q10_react_native_snack.js").read_text())
    add_screenshot(doc, crop_uniform_margin(SHOTS / "q10_react_card.png"), "Figure 10a: 'Hello Students' card in React (div & h1)", 4.2)
    add_screenshot(doc, SHOTS / "q10_react_native_snack.png", "Figure 10b: 'Hello Students' card in React Native on snack.expo.dev (View, Text & StyleSheet)", 6.0)

    doc.save(OUT_DOCX)
    print(f"Successfully generated {OUT_DOCX}")


if __name__ == "__main__":
    build()
