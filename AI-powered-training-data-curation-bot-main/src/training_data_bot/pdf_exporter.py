from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from textwrap import wrap

def export_to_pdf(results, output_path, task_type="QA Generation"):
    """
    Export results to a PDF file with formatting based on task type.
    """
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4
    y = height - 40
    
    # Define labels based on task type
    if task_type == "Summarization":
        label1 = "Source Context"
        label2 = "Summary"
    elif task_type == "Classification":
        label1 = "Input Text"
        label2 = "Classification"
    elif task_type == "NER" or task_type == "named_entity_recognition":
        label1 = "Input Text"
        label2 = "Extracted Entities"
    elif task_type == "Red Teaming" or task_type == "red_teaming":
        label1 = "Target Document"
        label2 = "Red Teaming Analysis"
    elif task_type == "Instruction Response" or task_type == "instruction_response":
        label1 = "Instruction"
        label2 = "Response"
    else:  # Default to QA
        label1 = "Question"
        label2 = "Answer"

    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, y, f"{task_type} Report")
    y -= 30

    for idx, item in enumerate(results, start=1):
        # Header for each result
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, f"Result {idx}")
        y -= 25

        # Handle different data formats
        text1 = ""
        text2 = ""
        
        # Try to extract content
        if isinstance(item, dict):
            # New format with "Input" and "Result"
            if "Input" in item and "Result" in item:
                text1 = item["Input"]
                text2 = item["Result"]
            # Fallback for old/other formats
            elif "Result" in item:
                raw = item["Result"]
                if "Question:" in raw and "Answer:" in raw:
                    parts = raw.split("Answer:", 1)
                    text1 = parts[0].replace("Question:", "").strip()
                    text2 = parts[1].strip()
                else:
                    text1 = "Extracted Result"
                    text2 = raw
            elif "input" in item and "output" in item:
                text1 = item["input"]
                text2 = item["output"]
        elif hasattr(item, "input_text") and hasattr(item, "output_text"):
            text1 = item.input_text
            text2 = item.output_text
        elif hasattr(item, "question") and hasattr(item, "answer"):
            text1 = item.question
            text2 = item.answer
        
        # Draw First Block (Question/Input/Context)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(40, y, f"{label1}:")
        y -= 15
        
        c.setFont("Helvetica", 10)
        # Limit input text length for PDF readability if it's too long
        display_text1 = text1[:1000] + "..." if len(text1) > 1000 else text1
        
        for line in wrap(display_text1, 90):
            c.drawString(60, y, line)
            y -= 14
            if y < 60:
                c.showPage()
                y = height - 40
                c.setFont("Helvetica", 10)

        y -= 10
        if y < 80:
            c.showPage()
            y = height - 40

        # Draw Second Block (Answer/Summary/Classification)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(40, y, f"{label2}:")
        y -= 15
        
        c.setFont("Helvetica", 10)
        for line in wrap(text2, 90):
            c.drawString(60, y, line)
            y -= 14
            if y < 60:
                c.showPage()
                y = height - 40
                c.setFont("Helvetica", 10)

        # Separator line
        y -= 15
        c.setStrokeColorRGB(0.8, 0.8, 0.8)
        c.line(40, y, width - 40, y)
        y -= 25

        if y < 80:
            c.showPage()
            y = height - 40

    c.save()
