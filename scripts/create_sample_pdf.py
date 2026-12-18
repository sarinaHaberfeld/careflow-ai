from pathlib import Path
import fitz
source = Path(__file__).parents[1] / 'sample-data' / 'sample-assessment.txt'
out = Path(__file__).parents[1] / 'sample-data' / 'sample-assessment.pdf'
doc = fitz.open(); page = doc.new_page()
text = source.read_text()
page.insert_textbox(fitz.Rect(55, 55, 540, 760), text, fontsize=11, lineheight=1.5)
doc.save(out)
print(out)
