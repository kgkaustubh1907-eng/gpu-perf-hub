import os
import glob
import re

base_dir = r"C:\Users\ASUS\OneDrive\Desktop\gpu dashboard"

# Strip out " reveal" class from all <section> elements in the sub-pages
for html_file in glob.glob(os.path.join(base_dir, "*.html")):
    if html_file.endswith("index.html"):
        continue  # Keep reveal on index for scrolling effects
        
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace class="... reveal" with class="..."
    content = content.replace(' reveal"', '"').replace(' reveal ', ' ')
    
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(content)

# Update app.js to instantly activate everything in viewport
app_js_path = os.path.join(base_dir, "app.js")
with open(app_js_path, 'r', encoding='utf-8') as f:
    app_js = f.read()

# Make the intersection observer margin 0px and also just automatically force .active after 300ms as a fallback
fallback = """    revealElements.forEach(el => revealObserver.observe(el));

    // Fallback force reveal after 300ms for safety on very short pages
    setTimeout(() => {
        document.querySelectorAll('.reveal').forEach(el => el.classList.add('active'));
    }, 300);"""

app_js = app_js.replace('revealElements.forEach(el => revealObserver.observe(el));', fallback)

with open(app_js_path, 'w', encoding='utf-8') as f:
    f.write(app_js)

print("Reveal classes fixed!")
