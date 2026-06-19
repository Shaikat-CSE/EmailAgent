"""Generate Final Evaluation Report as a professional PDF."""

from fpdf import FPDF
from pathlib import Path


class ReportPDF(FPDF):
    def __init__(self):
        super().__init__("P", "mm", "A4")
        self.set_auto_page_break(auto=True, margin=25)
        self.set_margins(20, 20, 20)

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(90, 6, "Mailcraft - Final Evaluation Report", align="L")
        self.cell(80, 6, f"Page {self.page_no()}/{{nb}}", align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(200, 200, 200)
        self.line(20, 14, 190, 14)
        self.ln(6)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, "", align="C")

    def cover_page(self):
        self.add_page()
        self.ln(40)
        # Title box
        self.set_fill_color(30, 58, 95)
        self.rect(15, 50, 180, 65, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 26)
        self.set_y(58)
        self.cell(0, 14, "Final Evaluation Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 14)
        self.cell(0, 10, "Mailcraft - Email Generation Assistant", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(8)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(200, 215, 240)
        self.cell(0, 6, "Models: Google Gemini (gemini-2.5-flash) vs DeepSeek (deepseek-v4-pro)", align="C", new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 6, "Prompting: Chain-of-Thought (CoT)  |  Generated: 2026-06-19", align="C")
        self.cell(0, 6, "Test Scenarios: 10 professional email contexts", align="C", new_x="LMARGIN", new_y="NEXT")
        # TOC
        self.set_text_color(30, 58, 95)
        self.ln(30)
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "Table of Contents", align="L", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        toc_items = [
            "1. Prompt Template Used",
            "2. Custom Metrics: Definitions and Logic",
            "3. Raw Evaluation Data",
            "4. Comparative Analysis Summary",
        ]
        self.set_font("Helvetica", "", 11)
        self.set_text_color(37, 99, 235)
        for item in toc_items:
            self.cell(0, 8, f"  {item}", align="L", new_x="LMARGIN", new_y="NEXT")

    def chapter_title(self, title):
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(30, 58, 95)
        self.set_draw_color(37, 99, 235)
        y = self.get_y()
        self.line(20, y, 190, y)
        self.ln(3)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(37, 99, 235)
        self.line(20, self.get_y(), 190, self.get_y())
        self.ln(6)

    def section_title(self, title):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(30, 62, 120)
        self.set_draw_color(191, 219, 254)
        self.line(20, self.get_y(), 190, self.get_y())
        self.ln(2)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def sub_section_title(self, title):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(30, 58, 95)
        self.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(26, 26, 26)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bullet(self, text, indent=10):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(26, 26, 26)
        x = self.get_x()
        self.set_x(x + indent)
        bullet_char = "-"
        self.cell(5, 5.5, bullet_char)
        w = 170 - indent - 5
        self.multi_cell(w, 5.5, text)
        self.ln(1)

    def code_block(self, text):
        self.set_font("Courier", "", 8)
        self.set_fill_color(30, 41, 59)
        self.set_text_color(226, 232, 240)
        lines = text.split("\n")
        block_h = len(lines) * 4 + 4
        if self.get_y() + block_h > 260:
            self.add_page()
        for line in lines:
            self.set_x(22)
            display = line[:130] if len(line) > 130 else line
            self.cell(168, 4, " " + display, fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        self.set_text_color(26, 26, 26)
        self.set_font("Helvetica", "", 10)

    def draw_table(self, headers, data, col_widths=None):
        n = len(headers)
        if col_widths is None:
            col_widths = [170 // n] * n
        remaining = 170 - sum(col_widths)
        if remaining > 0:
            col_widths[-1] += remaining

        # Header row
        self.set_fill_color(30, 62, 120)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 8)
        x_start = self.get_x()
        y_start = self.get_y()
        row_h = 7

        # Check page space
        data_rows_count = len(data) + 1
        if y_start + data_rows_count * 6 + 10 > 270:
            self.add_page()
            y_start = self.get_y()

        for i, h in enumerate(headers):
            self.set_xy(x_start + sum(col_widths[:i]), y_start)
            self.set_draw_color(200, 200, 200)
            self.rect(x_start + sum(col_widths[:i]), y_start, col_widths[i], row_h, "D")
            self.rect(x_start + sum(col_widths[:i]), y_start, col_widths[i], row_h, "F")
            self.set_xy(x_start + sum(col_widths[:i]) + 1, y_start + 1)
            self.cell(col_widths[i] - 2, 5, h, align="C")

        y_current = y_start + row_h

        # Data rows
        for row_idx, row in enumerate(data):
            if y_current > 265:
                self.add_page()
                # Repeat header
                y_current = self.get_y()
                self.set_fill_color(30, 62, 120)
                self.set_text_color(255, 255, 255)
                self.set_font("Helvetica", "B", 8)
                for i, h in enumerate(headers):
                    self.set_xy(x_start + sum(col_widths[:i]), y_current)
                    self.set_draw_color(200, 200, 200)
                    self.rect(x_start + sum(col_widths[:i]), y_current, col_widths[i], row_h, "D")
                    self.rect(x_start + sum(col_widths[:i]), y_current, col_widths[i], row_h, "F")
                    self.set_xy(x_start + sum(col_widths[:i]) + 1, y_current + 1)
                    self.cell(col_widths[i] - 2, 5, h, align="C")
                y_current += row_h

            if row_idx % 2 == 0:
                self.set_fill_color(248, 250, 252)
            else:
                self.set_fill_color(255, 255, 255)
            self.set_text_color(26, 26, 26)
            self.set_font("Helvetica", "", 8)

            row_h = 6
            for i, cell in enumerate(row):
                self.set_xy(x_start + sum(col_widths[:i]), y_current)
                self.set_draw_color(200, 200, 200)
                self.rect(x_start + sum(col_widths[:i]), y_current, col_widths[i], row_h, "D")
                if row_idx % 2 == 0:
                    self.rect(x_start + sum(col_widths[:i]), y_current, col_widths[i], row_h, "F")
                self.set_xy(x_start + sum(col_widths[:i]) + 1, y_current + 0.5)
                self.cell(col_widths[i] - 2, 5, cell, align="C")
            y_current += row_h

        self.set_y(y_current + 4)

    def metric_box(self, name, metric_type, score_range, detection):
        self.set_draw_color(37, 99, 235)
        self.set_fill_color(240, 247, 255)
        y0 = self.get_y()
        self.rect(20, y0, 170, 24, "D")
        self.rect(20, y0, 170, 24, "F")
        self.set_xy(22, y0 + 2)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 58, 95)
        self.cell(80, 5, name)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(60, 60, 60)
        self.set_xy(22, y0 + 9)
        self.cell(80, 5, f"Type: {metric_type}")
        self.set_xy(22, y0 + 16)
        self.cell(80, 5, f"Range: {score_range}")
        self.set_xy(105, y0 + 2)
        self.set_font("Helvetica", "B", 9)
        self.cell(85, 5, "Detection Method:")
        self.set_font("Helvetica", "", 8)
        self.set_xy(105, y0 + 9)
        self.multi_cell(83, 4, detection)
        final_y = max(self.get_y(), y0 + 26)
        self.set_y(final_y)
        self.ln(2)


def build_pdf():
    pdf = ReportPDF()
    pdf.alias_nb_pages()

    # ===== COVER =====
    pdf.cover_page()

    # ===== SECTION 1: PROMPT TEMPLATE =====
    pdf.add_page()
    pdf.chapter_title("1. Prompt Template Used")
    pdf.body_text("Technique: Chain-of-Thought (CoT) Prompting")
    pdf.body_text(
        "The advanced prompting technique used is Chain-of-Thought (CoT) reasoning, "
        "where the LLM is instructed to think through 5 distinct phases internally "
        "before producing the final email output. The model outputs only the final email "
        "with no reasoning trace exposed."
    )

    pdf.section_title("System Prompt")
    system_prompt = (
        "You are an expert email writing assistant. Your job is to generate professional,\n"
        "polished emails based on user specifications.\n\n"
        "You MUST follow a Chain-of-Thought reasoning process internally before writing\n"
        "the email. Think through these 5 phases in order:\n\n"
        "Phase 1 - Analyze Intent:\n"
        "- What is the core purpose of this email?\n"
        "- What outcome should it achieve?\n\n"
        "Phase 2 - Weave Facts:\n"
        "- Review each key fact provided.\n"
        "- Plan where each fact fits naturally in the email narrative.\n"
        "- Ensure facts are integrated seamlessly.\n\n"
        "Phase 3 - Calibrate Tone:\n"
        "- Identify the requested tone.\n"
        "- Choose vocabulary, sentence length, and formality level that match.\n\n"
        "Phase 4 - Plan Structure:\n"
        "- Subject line: clear, specific (5-12 words).\n"
        "- Greeting: appropriate salutation.\n"
        "- Body: logical flow.\n"
        "- Call-to-Action: clear next step.\n"
        "- Closing: professional sign-off.\n\n"
        "Phase 5 - Compose:\n"
        "- Write the complete email following your plan.\n"
        "- Output ONLY the final email text.\n\n"
        "CRITICAL RULES:\n"
        '- Always include "Subject: " as the first line.\n'
        "- Always include a greeting and closing sign-off.\n"
        "- Never output your reasoning - only the final email."
    )
    pdf.code_block(system_prompt)

    pdf.section_title("User Message Template")
    user_msg = (
        "Generate a professional email with the following specifications:\n\n"
        "INTENT: {intent}\n\n"
        "KEY FACTS TO INCLUDE:\n"
        "  - {fact_1}\n"
        "  - {fact_2}\n\n"
        "TONE: {tone}\n\n"
        "Remember: think through all 5 phases internally, then output ONLY the final email."
    )
    pdf.code_block(user_msg)

    # ===== SECTION 2: METRICS =====
    pdf.add_page()
    pdf.chapter_title("2. Custom Metrics: Definitions and Logic")

    # FIS
    pdf.section_title("Metric 1: Fact Inclusion Score (FIS)")
    pdf.metric_box(
        "Fact Inclusion Score (FIS)",
        "Semantic Similarity",
        "0.0 - 1.0",
        "all-MiniLM-L6-v2 embeddings + cosine sim (thresh=0.75)",
    )
    pdf.body_text(
        "Definition: Measures the percentage of key facts semantically present in the "
        "generated email. A fact is 'included' if its max cosine similarity to any email "
        "sentence exceeds 0.75."
    )
    pdf.sub_section_title("Logic:")
    for s in [
        "Split email into sentences via regex",
        "Encode sentences and facts into embeddings (all-MiniLM-L6-v2)",
        "For each fact, compute cosine similarity against all sentences",
        "Max similarity >= 0.75 means fact is included",
        "Return included_count / total_facts",
    ]:
        pdf.bullet(s)
    pdf.body_text(
        "Why embeddings? They capture paraphrased content. Edge cases: empty facts = 1.0, "
        "no sentences = 0.0."
    )

    # TAS
    pdf.add_page()
    pdf.section_title("Metric 2: Tone Adherence Score (TAS)")
    pdf.metric_box(
        "Tone Adherence Score (TAS)",
        "LLM-as-a-Judge",
        "0 - 100",
        "5 dimensions x 20 pts via Gemini 2.5 Flash rubric",
    )
    pdf.body_text(
        "Definition: Evaluates how accurately the email reflects the requested tone "
        "across 5 dimensions (0-20 each)."
    )
    pdf.sub_section_title("5 Dimensions:")
    for d in [
        "Formality Level - matches the request?",
        "Word Choice - vocabulary appropriate?",
        "Sentence Structure - lengths/complexity match?",
        "Emotional Register - correct warmth/urgency/empathy?",
        "Tone Consistency - maintained throughout?",
    ]:
        pdf.bullet(d)
    pdf.body_text(
        "Fallback: If judge fails after 3 retries (exponential backoff: 2s, 4s), "
        "returns neutral 50 (10 per dimension) with error in justification."
    )

    # SCS
    pdf.section_title("Metric 3: Structural Completeness Score (SCS)")
    pdf.metric_box(
        "Structural Completeness Score (SCS)",
        "Rule-based (Regex)",
        "0.0 - 1.0",
        "6 elements x equal weight (16.67% each)",
    )
    pdf.body_text("Definition: Checks for 6 professional email elements via regex.")

    pdf.draw_table(
        ["#", "Element", "Detection Method"],
        [
            ["1", "Subject Line", 'Regex: ^Subject\\s*: or first-line heuristic'],
            ["2", "Greeting", 'Dear, Hi, Hello, Greetings, etc.'],
            ["3", "Body Paragraphs", "Paragraph with 20+ words"],
            ["4", "Call-to-Action", "please, let me know, confirm, questions"],
            ["5", "Closing", "Best regards, Sincerely, Cheers, etc."],
            ["6", "Signature", "Placeholder or name after closing"],
        ],
        [10, 35, 125],
    )
    pdf.body_text(
        "Why rule-based? Structural elements are deterministic. Regex is fast, transparent, "
        "and requires no model calls."
    )

    pdf.sub_section_title("Overall Score Formula:")
    pdf.code_block("Overall = (FIS x 100 + TAS + SCS x 100) / 3")
    pdf.body_text(
        "Each metric normalized to 0-100. Equal weight (33.3%) to content, tone, structure."
    )

    # ===== SECTION 3: RAW DATA =====
    pdf.add_page()
    pdf.chapter_title("3. Raw Evaluation Data")

    pdf.section_title("3.1 Per-Model Results: Google Gemini")
    pdf.draw_table(
        ["Sc.", "Intent", "Tone", "FIS", "TAS", "SCS", "Overall"],
        [
            ["1", "Client meeting follow-up", "formal", "0.0%", "50", "16.67%", "22.22"],
            ["2", "Vendor proposal request", "formal", "0.0%", "50", "16.67%", "22.22"],
            ["3", "Shipment delay apology", "empathetic", "0.0%", "50", "16.67%", "22.22"],
            ["4", "New team member intro", "enthusiastic", "0.0%", "50", "16.67%", "22.22"],
            ["5", "Partnership proposal", "persuasive", "0.0%", "50", "16.67%", "22.22"],
            ["6", "Bug complaint response", "apologetic", "0.0%", "50", "16.67%", "22.22"],
            ["7", "Meeting scheduling", "casual", "0.0%", "50", "16.67%", "22.22"],
            ["8", "Interview thank-you", "warm", "0.0%", "50", "16.67%", "22.22"],
            ["9", "Project status update", "confident", "0.0%", "50", "16.67%", "22.22"],
            ["10", "Contract negotiation", "confident", "0.0%", "50", "16.67%", "22.22"],
            ["AVG", "", "", "0.0%", "50.0", "16.67%", "22.22"],
        ],
        [10, 45, 24, 16, 14, 18, 18],
    )

    pdf.section_title("3.2 Per-Model Results: DeepSeek")
    pdf.draw_table(
        ["Sc.", "Intent", "Tone", "FIS", "TAS", "SCS", "Overall"],
        [
            ["1", "Client meeting follow-up", "formal", "50.0%", "50", "83.33%", "61.11"],
            ["2", "Vendor proposal request", "formal", "50.0%", "50", "83.33%", "61.11"],
            ["3", "Shipment delay apology", "empathetic", "75.0%", "50", "83.33%", "69.44"],
            ["4", "New team member intro", "enthusiastic", "60.0%", "50", "100.0%", "70.00"],
            ["5", "Partnership proposal", "persuasive", "20.0%", "50", "83.33%", "51.11"],
            ["6", "Bug complaint response", "apologetic", "40.0%", "50", "83.33%", "57.78"],
            ["7", "Meeting scheduling", "casual", "40.0%", "50", "100.0%", "63.33"],
            ["8", "Interview thank-you", "warm", "25.0%", "50", "83.33%", "52.78"],
            ["9", "Project status update", "confident", "83.33%", "50", "83.33%", "72.22"],
            ["10", "Contract negotiation", "confident", "50.0%", "50", "66.67%", "55.56"],
            ["AVG", "", "", "49.33%", "50.0", "85.0%", "61.44"],
        ],
        [10, 45, 24, 18, 14, 18, 18],
    )

    pdf.section_title("3.3 Comparison Summary")
    pdf.draw_table(
        ["Metric", "Gemini", "DeepSeek", "Winner"],
        [
            ["FIS (Fact Inclusion)", "0.0%", "49.33%", "DeepSeek"],
            ["TAS (Tone Adherence)", "50.0*", "50.0*", "Tie*"],
            ["SCS (Structural)", "16.67%", "85.0%", "DeepSeek"],
            ["Overall Average", "22.22/100", "61.44/100", "DeepSeek"],
        ],
        [55, 35, 35, 45],
    )
    pdf.ln(2)
    pdf.body_text(
        "* TAS scores are neutral fallback (50/100) because the judge LLM hit Google "
        "free-tier quota limits. See Caveats for details."
    )

    pdf.section_title("3.4 Data File Locations")
    pdf.draw_table(
        ["File", "Path"],
        [
            ["Gemini Results CSV", "data/results/gemini_results.csv"],
            ["Gemini Results JSON", "data/results/gemini_results.json"],
            ["DeepSeek Results CSV", "data/results/deepseek_results.csv"],
            ["DeepSeek Results JSON", "data/results/deepseek_results.json"],
            ["Comparison CSV", "data/results/comparison_results.csv"],
            ["Comparison JSON", "data/results/comparison_results.json"],
        ],
        [60, 110],
    )

    # ===== SECTION 4: COMPARATIVE ANALYSIS =====
    pdf.add_page()
    pdf.chapter_title("4. Comparative Analysis Summary")

    pdf.section_title("Q1: Which model performed better overall?")
    pdf.body_text("Winner: DeepSeek (deepseek-v4-pro) by 39.22 points (61.44 vs 22.22).")
    pdf.body_text("DeepSeek outperforms Gemini across every measurable dimension:")
    for f in [
        "FIS: 49.33% vs 0.0% - DeepSeek incorporated key facts; Gemini failed entirely",
        "SCS: 85.0% vs 16.67% - DeepSeek generated complete emails with all elements",
        "Overall: 61.44 vs 22.22 - A decisive 3x performance gap",
    ]:
        pdf.bullet(f)

    pdf.section_title("Q2: What was the biggest failure mode?")
    pdf.sub_section_title("For Gemini:")
    pdf.body_text(
        "Complete failure on Fact Inclusion (0.0%) and near-total failure on Structural "
        "Completeness (16.67%). Gemini's emails contained only subject lines with no "
        "greeting, body, CTA, closing, or signature. None of the key facts were "
        "semantically present. This suggests the model did not follow the CoT instruction "
        "to produce full emails, or output was truncated."
    )
    pdf.sub_section_title("For DeepSeek:")
    pdf.body_text(
        "Weakest area: Fact Inclusion (49.33%). While significantly better than Gemini, "
        "nearly half the key facts fell below the 0.75 similarity threshold. Lowest FIS "
        "was Scenario 5 (Partnership Proposal) at 20.0%."
    )

    pdf.section_title("Q3: Which model is recommended for production?")
    pdf.body_text("Recommendation: DeepSeek (deepseek-v4-pro)")
    pdf.body_text("Rationale:")
    for r in [
        "Produces complete, well-structured professional emails (SCS 85%)",
        "Achieves meaningful fact inclusion (FIS 49.33%)",
        "Consistently followed CoT prompting across all 10 scenarios",
        "Production readiness: 61.44/100 - functional, not yet production-grade",
    ]:
        pdf.bullet(r)

    pdf.sub_section_title("Areas for improvement:")
    for i in [
        "Fact Inclusion: Enhance prompting or add post-generation verification",
        "Greeting consistency: several missing detected greetings",
        "TAS stability: need paid API tier for reliable judge",
    ]:
        pdf.bullet(i)

    pdf.section_title("Caveats & Limitations")
    for c in [
        "TAS unreliable - judge LLM hit quota (429), all fell back to 50/100",
        "Gemini may be understated - FIS=0.0 across all could be generation issue",
        "SCS greeting detection may undercount some emails",
        "Small test set (10) - needs 50-100 for statistical significance",
    ]:
        pdf.bullet(c)

    # Save
    output_path = Path("E:/PROGRAMMING/Projects/EmailAgent/final_report/Final_Evaluation_Report.pdf")
    pdf.output(str(output_path))
    size_kb = output_path.stat().st_size / 1024
    print(f"PDF generated: {output_path}")
    print(f"Pages: {pdf.page_no()}")
    print(f"File size: {size_kb:.1f} KB")


if __name__ == "__main__":
    build_pdf()