import re
import os

filepath = r"C:\Users\ASUS\OneDrive\Desktop\gpu dashboard\index.html"
with open(filepath, 'r', encoding='utf-8') as f:
    html = f.read()

# Replace nav links
html = html.replace('href="#features"', 'href="features.html"')
html = html.replace('href="#dashboard"', 'href="dashboard.html"')
html = html.replace('href="#analytics"', 'href="analytics.html"')
html = html.replace('href="#pricing"', 'href="pricing.html"')
# Also fix the logo link so it goes to index
html = re.sub(r'(<div class="logo">)', r'<a href="index.html" style="text-decoration: none; color: inherit;">\n            \1', html)
html = re.sub(r'(<span>GPU<span class="highlight">Optimize</span></span>\n\s*</div>)', r'\1\n        </a>', html)

# Find sections
sections = ['features', 'dashboard', 'analytics', 'pricing']
section_contents = {}

for sec in sections:
    # Match the section from <section id="sec"... to its closing </section>
    match = re.search(rf'(<section id="{sec}".*?</section>)', html, re.DOTALL)
    if match:
        section_contents[sec] = match.group(1)
    else:
        print(f"Could not find {sec} section")

# The base HTML for the subpages will be everything except the Hero, Admin, and the 4 extracted sections.
shell_html = html
shell_html = re.sub(r'<section class="hero.*?</section>', '<!-- INJECT_HERE -->', shell_html, flags=re.DOTALL)
for sec in sections:
    shell_html = re.sub(rf'<section id="{sec}".*?</section>', '', shell_html, flags=re.DOTALL)
shell_html = re.sub(r'<section class="admin-preview.*?</section>', '', shell_html, flags=re.DOTALL)

# Clean up empty space
shell_html = re.sub(r'\n\s*\n\s*\n', '\n\n', shell_html)

# Create the specific subpages
for sec in sections:
    page_html = shell_html.replace('<!-- INJECT_HERE -->', section_contents[sec])
    out_path = rf"C:\Users\ASUS\OneDrive\Desktop\gpu dashboard\{sec}.html"
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(page_html)
    print(f"Created {sec}.html")

# Now for index.html, we keep the Hero and Admin, but remove the 4 isolated sections.
index_html = html
for sec in sections:
    index_html = re.sub(rf'<section id="{sec}".*?</section>', '', index_html, flags=re.DOTALL)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(index_html)
print("Updated index.html")

print("Split complete!")
