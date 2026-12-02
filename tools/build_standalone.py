from pathlib import Path

root = Path(__file__).resolve().parents[1]
dist = root / "dist"
html = (dist / "index.html").read_text(encoding="utf-8")
css = (dist / "styles.css").read_text(encoding="utf-8")
vocab = (dist / "vocabulary.js").read_text(encoding="utf-8")
knowledge = (dist / "knowledge.js").read_text(encoding="utf-8")
predictions = (dist / "predictions.js").read_text(encoding="utf-8")
app = (dist / "app.js").read_text(encoding="utf-8")
app = app.replace("const PDF_BASE='pdfs/';", "const PDF_BASE='../01_词汇PDF/六级英语单词/';")
app = app.replace("const PDF_AVAILABLE=false;", "const PDF_AVAILABLE=true;")

html = html.replace('<link rel="stylesheet" href="styles.css">', f"<style>\n{css}\n</style>")
html = html.replace('<script src="vocabulary.js"></script>', f"<script>\n{vocab}\n</script>")
html = html.replace('<script src="knowledge.js"></script>', f"<script>\n{knowledge}\n</script>")
html = html.replace('<script src="predictions.js"></script>', f"<script>\n{predictions}\n</script>")
html = html.replace('<script src="app.js"></script>', f"<script>\n{app}\n</script>")

target = root.parent / "六级单词背诵平台.html"
target.write_text(html, encoding="utf-8")
print(target)
