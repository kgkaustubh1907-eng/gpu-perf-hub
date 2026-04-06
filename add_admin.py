import re
import os
import glob

base_dir = r"C:\Users\ASUS\OneDrive\Desktop\gpu dashboard"
index_path = os.path.join(base_dir, "index.html")

# 1. Read index.html to extract admin section
with open(index_path, 'r', encoding='utf-8') as f:
    index_html = f.read()

admin_match = re.search(r'(<section class="admin-preview.*?</section>)', index_html, re.DOTALL)
if not admin_match:
    print("Could not find admin section!")
else:
    admin_content = admin_match.group(1)

    # Remove admin from index.html
    new_index = index_html.replace(admin_content, '')
    
    # Clean double blank lines
    new_index = re.sub(r'\n\s*\n\s*\n', '\n\n', new_index)

    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(new_index)
    
    # 2. Create admin.html using features.html as a shell
    features_path = os.path.join(base_dir, "features.html")
    with open(features_path, 'r', encoding='utf-8') as f:
        features_html = f.read()
    
    # Replace the features section with admin section in the string
    shell_html = re.sub(r'<section id="features".*?</section>', '<!-- INJECT_HERE -->', features_html, flags=re.DOTALL)
    admin_html = shell_html.replace('<!-- INJECT_HERE -->', admin_content)

    admin_path = os.path.join(base_dir, "admin.html")
    with open(admin_path, 'w', encoding='utf-8') as f:
        f.write(admin_html)

# 3. Update all nav links in all html files to include Admin link
for html_file in glob.glob(os.path.join(base_dir, "*.html")):
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if admin is already there to prevent duplicates
    if '<a href="admin.html">Admin</a>' not in content:
        # We append The Admin link right after Pricing
        new_content = content.replace(
            '<a href="pricing.html">Pricing</a>',
            '<a href="pricing.html">Pricing</a>\n            <a href="admin.html">Admin</a>'
        )
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(new_content)
    
print("Admin page created and navigation updated.")
