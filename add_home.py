import os
import glob
import re

base_dir = r"C:\Users\ASUS\OneDrive\Desktop\gpu dashboard"

# Update nav links in all standard html files
for html_file in glob.glob(os.path.join(base_dir, "*.html")):
    # Skip admin.html as it has an isolated navbar
    if html_file.endswith("admin.html"):
        continue
        
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # We check if Home is already there to prevent duplicates
    if '<a href="index.html">Home</a>' not in content:
        # Insert Home before Features
        content = content.replace(
            '<div class="nav-links">\n            <a href="features.html">Features</a>',
            '<div class="nav-links">\n            <a href="index.html">Home</a>\n            <a href="features.html">Features</a>'
        )
        
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(content)

print("Home link added to navigation!")
