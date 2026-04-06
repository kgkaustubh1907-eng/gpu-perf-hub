import os
import glob
import re

base_dir = r"C:\Users\ASUS\OneDrive\Desktop\gpu dashboard"

# 1. Remove <a href="admin.html">Admin</a> from all files EXCEPT admin.html
for html_file in glob.glob(os.path.join(base_dir, "*.html")):
    if html_file.endswith("admin.html"):
        continue
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove the admin link and the trailing spaces/newlines if any
    content = re.sub(r'<a href="admin.html">Admin</a>\s*', '', content)
    
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(content)

# 2. Rewrite admin.html to have a separate Admin Navbar and include "Website Access"
admin_path = os.path.join(base_dir, "admin.html")
with open(admin_path, 'r', encoding='utf-8') as f:
    admin_content = f.read()

# Replace the public navbar links with admin navbar links
admin_nav = """
        <div class="nav-links">
            <a href="#" class="active" style="color: white;">Fleet Overview</a>
            <a href="#">Access Management</a>
            <a href="#">System Logs</a>
        </div>
        <div class="nav-actions">
            <a href="login.html" class="btn btn-ghost">Admin Logout</a>
        </div>
"""

# Match the existing nav-links and nav-actions and replace them
admin_content = re.sub(r'<div class="nav-links">.*?</div>\s*<div class="nav-actions">.*?</div>', admin_nav, admin_content, flags=re.DOTALL)

# Now, add "Website Access" to the table headers
admin_content = admin_content.replace('<th>Actions</th>', '<th>Website Access</th>\n                        <th>Actions</th>')

# Replace the table rows to include the access toggle
row1 = """<td><span class="status-badge high">High</span></td>
                        <td>Enterprise</td>
                        <td><button class="btn btn-small" style="background: rgba(0,255,136,0.1); color: var(--accent-green); border: 1px solid var(--accent-green);">Granted</button></td>
                        <td><button class="btn btn-link">Manage</button></td>"""
admin_content = re.sub(r'<td><span class="status-badge high">High</span></td>\s*<td>Enterprise</td>\s*<td><button class="btn btn-link">Manage</button></td>', row1, admin_content)

row2 = """<td><span class="status-badge med">Medium</span></td>
                        <td>Pro</td>
                        <td><button class="btn btn-small" style="background: rgba(0,255,136,0.1); color: var(--accent-green); border: 1px solid var(--accent-green);">Granted</button></td>
                        <td><button class="btn btn-link">Manage</button></td>"""
admin_content = re.sub(r'<td><span class="status-badge med">Medium</span></td>\s*<td>Pro</td>\s*<td><button class="btn btn-link">Manage</button></td>', row2, admin_content)

row3 = """<td><span class="status-badge low">Low</span></td>
                        <td>Basic</td>
                        <td><button class="btn btn-small" style="background: rgba(255,51,102,0.1); color: var(--accent-red); border: 1px solid var(--accent-red);">Revoked (Locked)</button></td>
                        <td><button class="btn btn-link">Manage</button></td>"""
admin_content = re.sub(r'<td><span class="status-badge low">Low</span></td>\s*<td>Basic</td>\s*<td><button class="btn btn-link">Manage</button></td>', row3, admin_content)

# Update the header text for clarity
admin_content = admin_content.replace('<h2>Command Center Admin</h2>', '<h2>Admin Access Portal</h2>')
admin_content = admin_content.replace('<p>Manage users and fleet performance centrally.</p>', '<p>Securely manage Website Access, user roles, and active compute nodes.</p>')


with open(admin_path, 'w', encoding='utf-8') as f:
    f.write(admin_content)

print("Admin portal isolated and website access implemented!")
