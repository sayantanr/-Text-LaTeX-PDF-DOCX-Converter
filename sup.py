import streamlit as st
import re
import subprocess
import tempfile
import os

st.set_page_config(page_title="Text → LaTeX Converter", layout="wide")

# ================================================================
# 🧠 TEXT → STRUCTURED LATEX CONVERTER
# ================================================================
def text_to_structured_latex(text):
    lines = text.split("\n")
    latex_output = []
    bullet_mode = False

    for line in lines:
        stripped = line.strip()

        # -------------------------
        # HEADINGS
        # -------------------------
        if stripped.startswith("### "):
            latex_output.append(f"\\subsubsection{{{stripped[4:]}}}")
            continue
        if stripped.startswith("## "):
            latex_output.append(f"\\subsection{{{stripped[3:]}}}")
            continue
        if stripped.startswith("# "):
            latex_output.append(f"\\section{{{stripped[2:]}}}")
            continue

        # -------------------------
        # LIST DETECTION
        # -------------------------
        if re.match(r"^[-*+] ", stripped):
            if not bullet_mode:
                latex_output.append("\\begin{itemize}")
                bullet_mode = True
            latex_output.append(f"  \\item {stripped[2:]}")
            continue
        else:
            if bullet_mode:
                latex_output.append("\\end{itemize}")
                bullet_mode = False

        # -------------------------
        # INLINE MATH ($...$)
        # -------------------------
        line = re.sub(r"\$(.*?)\$", r"$\1$", stripped)

        # Paragraph
        if line:
            latex_output.append(line)
        else:
            latex_output.append("")

    if bullet_mode:
        latex_output.append("\\end{itemize}")

    return "\n".join(latex_output)


# ================================================================
# 📄 LATEX TEMPLATE (NO % BUG)
# ================================================================
LATEX_TEMPLATE = r"""
\documentclass[11pt]{article}
\usepackage{amsmath} %% safe comment
\usepackage{amssymb} %% safe comment
\usepackage{graphicx} %% safe comment
\usepackage{hyperref} %% safe comment
\usepackage{enumitem} %% safe comment
\setlength{\parskip}{6pt}
\setlength{\parindent}{0pt}

\begin{document}

%s

\end{document}
"""


# ================================================================
# 🔧 PANDOC CONVERSION
# ================================================================
def convert_with_pandoc(latex_code, output_format):
    with tempfile.TemporaryDirectory() as td:
        tex_path = os.path.join(td, "input.tex")
        out_path = os.path.join(td, f"output.{output_format}")

        # Write LaTeX
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(latex_code)

        # Run Pandoc
        cmd = ["pandoc", tex_path, "-o", out_path]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        with open(out_path, "rb") as f:
            return f.read()


# ================================================================
# 🎨 UI
# ================================================================
st.title("📄 Text → LaTeX → PDF/DOCX Converter")
st.markdown("Paste any text. The system will auto-convert it to LaTeX intelligently.")

theme = st.toggle("🌙 Dark Mode")

if theme:
    st.markdown("""
        <style>
            body { background-color: #111; color: white; }
        </style>
    """, unsafe_allow_html=True)

source_text = st.text_area("Enter Text:", height=300)

if st.button("Convert to LaTeX"):
    latex_body = text_to_structured_latex(source_text)
    full_latex = LATEX_TEMPLATE % latex_body

    st.code(full_latex, language="latex")

    # PDF
    pdf_bytes = convert_with_pandoc(full_latex, "pdf")
    st.download_button("⬇️ Download PDF", pdf_bytes, file_name="output.pdf")

    # DOCX
    docx_bytes = convert_with_pandoc(full_latex, "docx")
    st.download_button("⬇️ Download DOCX", docx_bytes, file_name="output.docx")
