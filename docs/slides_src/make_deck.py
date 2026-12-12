"""Builds docs/presentation.pptx. Run from the project root: python docs/slides_src/make_deck.py (needs python-pptx)."""
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

BG = RGBColor(0xF7, 0xF7, 0xF5)
TX = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x6B, 0x6B, 0x6B)
ACC = RGBColor(0x4F, 0x86, 0xC6)
FONT = "Arial"
LOGO = "docs/report_src/figures/logo_official.png"
ARCH = "docs/architecture_diagram.png"
FIG = "docs/slides_src/"  # PNG copies of the report figures

prs = Presentation()
prs.slide_width, prs.slide_height = Cm(33.867), Cm(19.05)
W, H = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]
count = [0]


def text(slide, x, y, w, h, paras, size=20, color=TX, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """paras: list of str or (str, dict) with keys size,bold,color,bullet,level."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for i, p in enumerate(paras):
        opts = {}
        if isinstance(p, tuple):
            p, opts = p
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = opts.get("align", align)
        para.space_after = Pt(opts.get("after", 8))
        bullet = opts.get("bullet", False)
        lvl = opts.get("level", 0)
        run = para.add_run()
        run.text = (("•  " if lvl == 0 else "–  ") if bullet else "") + p
        if bullet and lvl:
            para.level = 1
        f = run.font
        f.name = FONT
        f.size = Pt(opts.get("size", size - (2 if lvl else 0)))
        f.bold = opts.get("bold", bold)
        f.color.rgb = opts.get("color", color)
    return tb


def new_slide(title=None):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    count[0] += 1
    if title:
        text(s, Cm(1.6), Cm(0.9), Cm(30.6), Cm(2.2), [title], size=30, bold=True)
    if count[0] > 1:
        text(s, Cm(1.6), Cm(17.9), Cm(22), Cm(0.9), ["Ahmia Ikram  ·  ReAct Agent with Tools for Web Research  ·  LLM 2026–2027"],
             size=10, color=MUTED)
        text(s, Cm(29.5), Cm(17.9), Cm(2.8), Cm(0.9), [str(count[0])], size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    return s


def bullets(s, items, x=Cm(1.6), y=Cm(3.4), w=Cm(30.6), h=Cm(14), size=20):
    paras = []
    for it in items:
        if isinstance(it, tuple) and it[0] == "sub":
            paras.append((it[1], {"bullet": True, "level": 1}))
        else:
            paras.append((it, {"bullet": True}))
    return text(s, x, y, w, h, paras, size=size)


def table(s, rows, x, y, w, colw, size=15, bold_row=None):
    shp = s.shapes.add_table(len(rows), len(rows[0]), x, y, w, Cm(1.0 * len(rows)))
    t = shp.table
    for j, cw in enumerate(colw):
        t.columns[j].width = Cm(cw)
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            c = t.cell(i, j)
            c.text = str(v)
            c.fill.solid()
            c.fill.fore_color.rgb = RGBColor(0xDC, 0xE6, 0xF3) if i == 0 else RGBColor(0xFF, 0xFF, 0xFF)
            for p in c.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
                for run in p.runs:
                    run.font.name = FONT
                    run.font.size = Pt(size)
                    run.font.color.rgb = TX
                    run.font.bold = (i == 0) or (bold_row is not None and i == bold_row)
    return t


def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt


# 1 Title
s = new_slide()
s.shapes.add_picture(LOGO, Cm(10.4), Cm(0.8), width=Cm(13))
text(s, Cm(2), Cm(9.3), Cm(29.8), Cm(3.2),
     [("ReAct Agent with Tools for Web Research", {"size": 34, "bold": True, "align": PP_ALIGN.CENTER}),
      ("A local Llama 3 agent that searches, reads and calculates — and shows its reasoning",
       {"size": 18, "color": MUTED, "align": PP_ALIGN.CENTER})], size=30)
text(s, Cm(2), Cm(13.4), Cm(29.8), Cm(4.5),
     [("Ahmia Ikram  ·  Group G1  ·  5th year AI Engineering", {"size": 18, "bold": True, "align": PP_ALIGN.CENTER}),
      ("Large Language Models (LLM) — Prof. A. Moussaoui", {"size": 16, "align": PP_ALIGN.CENTER}),
      ("University Ferhat Abbas Sétif 1 — Academic year 2026–2027", {"size": 16, "align": PP_ALIGN.CENTER})])
notes(s, "Introduce yourself and the project: Project 4, a ReAct agent for web research, built with a local model.")

# 2 Problem
s = new_slide("Why an LLM alone is not enough")
bullets(s, ["Knowledge is frozen at training time: recent or precise facts may be missing",
            "It can state false facts fluently, with no signal that something is wrong",
            "It is unreliable at exact arithmetic",
            "Complex questions need several linked facts (multi-hop)",
            "Idea: let the model use tools — search the web, read pages, calculate — and show each step"])
notes(s, "Motivation: closed model, hallucination, arithmetic. Agents add tools in a loop.")

# 3 Objectives
s = new_slide("Objectives")
bullets(s, ["Implement the ReAct loop with three tools: search, read, calc — local model, no paid API",
            "Bound the behaviour: 8 steps max, temperature 0, top-3 results, 3,000 characters per page",
            "Make failures non-fatal and every run traceable (JSON traces + sources)",
            "Evaluate on 30 questions (10 factual, 10 comparative, 10 multi-hop)",
            "Compare with two baselines, review every answer by hand, analyse the errors",
            "Provide an interface anyone can try: command line and web app"])

# 4 ReAct pattern
s = new_slide("The ReAct pattern (Yao et al., 2022)")
text(s, Cm(1.6), Cm(3.2), Cm(30.6), Cm(1.6),
     ["Thought → Action → Observation … until Final Answer. Real run from the evaluation (question 13):"], size=18)
box = s.shapes.add_textbox(Cm(1.6), Cm(5.0), Cm(30.6), Cm(11.5))
box.fill.solid(); box.fill.fore_color.rgb = RGBColor(0xEC, 0xEC, 0xE8)
tf = box.text_frame; tf.word_wrap = True
lines = ["Question: Which river is longer: the Danube or the Rhine?",
         "Thought: I need to know the lengths of the Danube and Rhine rivers.",
         'Action : search("What is the length of the Danube river?")',
         "Observ.: ... the Danube is Europe's second-longest river, 2,850 km ...",
         'Action : search("What is the length of the Rhine river?")',
         "Observ.: ... second-longest river in Central and Western Europe, about 1,230 km ...",
         'Action : calc("2850 - 1230")   ->  Observation: 1620',
         "Thought: I now know the final answer.",
         "Final Answer: The Danube river is approximately 1620 km longer than the Rhine river."]
for i, l in enumerate(lines):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    r = p.add_run(); r.text = l
    r.font.name = "Courier New"; r.font.size = Pt(15); r.font.color.rgb = TX
    r.font.bold = l.startswith("Final")
notes(s, "Explain the loop on a real trace: two searches, one calculation, then the answer.")

# 5 Architecture
s = new_slide("Architecture: the LLM decides, Python acts")
s.shapes.add_picture(ARCH, Cm(1.6), Cm(3.4), width=Cm(30.6))
text(s, Cm(1.6), Cm(15.3), Cm(30.6), Cm(2.4),
     ["The model only writes text. The controller parses it, checks it, runs the tool and returns the result as an Observation. "
      "Stop word “Observation:” stops the model from inventing tool results."], size=16)

# 6 Tools & safety
s = new_slide("Tools and safety guards")
bullets(s, ["search — DuckDuckGo via ddgs, top 3 results, 15 s timeout, 1 retry",
            "read — page text, scripts/menus removed, first 3,000 characters, labelled “untrusted data”",
            "calc — Python ast whitelist (+ − × ÷ // % **), never eval",
            "Guards: 8-step limit · repeated action blocked · unknown tool · format reminder · errors become observations",
            "Prompt injection: pages are data, the prompt forbids following them, warning on suspicious text",
            "read refuses localhost and private-network addresses, also after redirects (SSRF)",
            "API-key-like strings are redacted from logs"], size=18)

# 7 Implementation
s = new_slide("Implementation")
bullets(s, ["Plain Python, one module per concern (src/): agent, tools, prompts, llm, main, app, evaluate, compare",
            "Local model: Llama 3 8B served by Ollama, temperature 0 — free, no data sent to a provider",
            "Two interfaces: command line (main.py) and Gradio web app with live steps (app.py)",
            "Every run saved as a JSON trace: question, each step, answer, status, sources",
            "23 offline unit tests with a scripted fake LLM (parser, loop guards, tools, logging)",
            "Exact dependency versions in requirements.txt; Git repository with full history"], size=18)

# 8 Evaluation setup
s = new_slide("Evaluation protocol")
bullets(s, ["30 hand-written questions with verifiable answers (Wikipedia / arXiv)",
            ("sub", "10 factual · 10 comparative · 10 multi-hop; 4 need a calculation"),
            "Three systems, same model (Llama 3):",
            ("sub", "Plain LLM — no tools"),
            ("sub", "Search-once — one search, one answer (simple retrieval)"),
            ("sub", "ReAct agent — up to 8 steps, three tools"),
            "Every answer reviewed by hand: correct yes/no + human score 1–5",
            "Metrics: success rate, average steps, tool accuracy, human score, time"], size=18)

# 9 Results
s = new_slide("Results on 30 questions")
table(s, [["System", "Overall", "Factual", "Comparative", "Multi-hop", "Human (1–5)", "Avg steps"],
          ["Plain LLM", "0.43", "0.60", "0.40", "0.30", "3.17", "–"],
          ["Search-once", "0.80", "0.90", "0.90", "0.60", "4.40", "1 search"],
          ["ReAct agent", "0.80", "0.90", "0.80", "0.70", "3.60", "4.8"]],
      Cm(1.6), Cm(3.3), Cm(30.6), [6.6, 3.6, 3.6, 4.4, 4.0, 4.4, 4.0], size=15, bold_row=3)
s.shapes.add_picture(FIG + "fig_success.png", Cm(6.5), Cm(8.0), width=Cm(20.8))
notes(s, "Tools raise accuracy from 0.43 to 0.80. Agent: 24/30, plain model 13/30, McNemar p≈0.013. Mean 4.8 steps, about 4 minutes per question.")

# 10 Key finding
s = new_slide("Key finding: retrieval does most of the work")
bullets(s, ["Search-once also answers 24/30 — no significant difference with the agent (McNemar p = 1.0)",
            "Agent wins (5 questions) when one search is not enough:",
            ("sub", "a calculation (23% of 1840; Au − Ag atomic numbers; years between two papers)"),
            ("sub", "a second hop (capital of the 2022 World Cup winner; currency of the 2016 Olympics host)"),
            "Agent loses (5 questions) when the first search already had the answer and it then went wrong:",
            ("sub", "calculator misuse, step limit, answering “the Louvre” instead of “Paris”"),
            "Lesson: the loop helps on multi-step questions but gives a small model more room for mistakes"], size=18)

# 11 Error analysis
s = new_slide("Error analysis (6 wrong agent answers)")
s.shapes.add_picture(FIG + "fig_failures.png", Cm(1.2), Cm(3.4), width=Cm(16.5))
bullets(s, ["4 of 6 errors are control failures, not missing knowledge",
            "calc errors: 11 of 23 calls (commas, sqrt, “<”)",
            "13 invalid-format replies, 9 blocked repeats",
            "9 of 58 searches returned nothing",
            "6 runs used all 8 steps"], x=Cm(18.3), y=Cm(3.6), w=Cm(14), size=17)
notes(s, "Example: Algeria independence — the agent found 1962 but calc('1962-7-5') returned 1950 and it answered 1954.")

# 12 Live demo
s = new_slide("Live demo")
bullets(s, ["Web app: python src/app.py → http://127.0.0.1:7860",
            "1. “Compute 17% of 2350.” → calc → 399.5",
            "2. “Which river is longer: the Danube or the Rhine?” → search, search, calc",
            "3. “What is the currency of the country that hosted the 2016 Summer Olympics?” → multi-hop",
            "Show: steps appearing live, answer + sources, the JSON trace in logs/",
            "Backup if the network fails: saved traces in results/agent_traces_30.jsonl"], size=19)

# 13 Ethics & limitations
s = new_slide("Ethics, safety and limitations")
bullets(s, ["Small self-written test set, one reviewer, one run, one model",
            "Web sources are not ranked: ads and low-quality pages can appear in results",
            "Prompt-injection defences designed but not tested on a hostile page",
            "Questions are mostly English and Western-centric; Arabic/French not evaluated",
            "Privacy: everything runs locally, no data sent to an API provider; keys redacted from logs",
            "“ok” status ≠ correct answer: correctness was checked by hand"], size=19)

# 14 Conclusion
s = new_slide("Conclusion and future work")
bullets(s, ["A working, traceable ReAct agent with three tools, two interfaces and 24 tests",
            "Tools: 0.43 → 0.80 success; simple retrieval explains most of the gain",
            "Remaining errors are mainly control errors of a small model",
            "Next steps:",
            ("sub", "tolerant calculator, better page extraction, forced final answer at the last step"),
            ("sub", "second model comparison, repeated runs, hostile-page test"),
            ("sub", "memory of past queries, MCP tools, deployment on Hugging Face Spaces")], size=19)

# 15 Thanks
s = new_slide()
text(s, Cm(2), Cm(6.5), Cm(29.8), Cm(5),
     [("Thank you", {"size": 40, "bold": True, "align": PP_ALIGN.CENTER}),
      ("Questions?", {"size": 24, "color": MUTED, "align": PP_ALIGN.CENTER}),
      ("github.com/ivam8134/project-4-react-agent", {"size": 16, "color": ACC, "align": PP_ALIGN.CENTER})])

prs.save("docs/presentation.pptx")
print("slides:", count[0])
