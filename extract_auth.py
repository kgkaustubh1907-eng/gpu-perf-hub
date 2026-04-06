import os
import glob
import re

base_dir = r"C:\Users\ASUS\OneDrive\Desktop\gpu dashboard"

auth_box_html = """
    <section class="auth-page-container" style="min-height: 80vh; display: flex; align-items: center; justify-content: center; padding-top: 80px;">
        <div class="modal glass" style="transform: none; position: relative;">
            {HTML}
        </div>
    </section>
"""

login_content = """
            <h2 style="text-align: center; margin-bottom: 2rem;">Welcome Back</h2>
            <form id="authForm" class="auth-form" action="dashboard.html">
                <div class="form-group">
                    <label>Email Address</label>
                    <input type="email" placeholder="jane@example.com" required>
                </div>
                <div class="form-group">
                    <label>Password</label>
                    <input type="password" placeholder="••••••••" required>
                </div>
                <button class="btn btn-primary btn-block" type="submit">Login To Dashboard</button>
            </form>
            
            <div class="social-auth">
                <div class="divider"><span>or continue with</span></div>
                <div class="social-btns">
                    <button class="btn btn-social">Google</button>
                    <button class="btn btn-social">GitHub</button>
                </div>
            </div>
            <p style="text-align: center; margin-top: 1.5rem; color: var(--text-secondary); font-size: 0.9rem;">
                Don't have an account? <a href="signup.html" style="color: var(--accent-blue); text-decoration: none;">Sign up</a>
            </p>
"""

signup_content = """
            <h2 style="text-align: center; margin-bottom: 2rem;">Create an Account</h2>
            <form id="authForm" class="auth-form" action="dashboard.html">
                <div class="form-group">
                    <label>Full Name</label>
                    <input type="text" placeholder="Jane Doe" required>
                </div>
                <div class="form-group">
                    <label>Email Address</label>
                    <input type="email" placeholder="jane@example.com" required>
                </div>
                <div class="form-group">
                    <label>Password</label>
                    <input type="password" placeholder="••••••••" required>
                </div>
                <button class="btn btn-primary btn-block" type="submit">Create Account</button>
            </form>
            
            <div class="social-auth">
                <div class="divider"><span>or continue with</span></div>
                <div class="social-btns">
                    <button class="btn btn-social">Google</button>
                    <button class="btn btn-social">GitHub</button>
                </div>
            </div>
            <p style="text-align: center; margin-top: 1.5rem; color: var(--text-secondary); font-size: 0.9rem;">
                Already have an account? <a href="login.html" style="color: var(--accent-blue); text-decoration: none;">Log in</a>
            </p>
"""

# 1. Grab base template shell from features.html
with open(os.path.join(base_dir, "features.html"), 'r', encoding='utf-8') as f:
    template = f.read()

# Strip out the feature section, leave INJECT_HERE
template = re.sub(r'<section id="features".*?</section>', '<!-- INJECT_HERE -->', template, flags=re.DOTALL)
# Strip out the modal overlay from the template itself
template = re.sub(r'<!-- Auth Modal.*?</div>\s*</div>', '', template, flags=re.DOTALL)
# Fix the navigation buttons in the template
template = re.sub(r'<button class="btn btn-ghost" id="loginBtn">Login</button>', r'<a href="login.html" class="btn btn-ghost">Login</a>', template)
template = re.sub(r'<button class="btn btn-primary" id="signupBtn">Get Started</button>', r'<a href="signup.html" class="btn btn-primary">Get Started</a>', template)

# Create login.html
with open(os.path.join(base_dir, "login.html"), 'w', encoding='utf-8') as f:
    f.write(template.replace('<!-- INJECT_HERE -->', auth_box_html.replace('{HTML}', login_content)))

# Create signup.html
with open(os.path.join(base_dir, "signup.html"), 'w', encoding='utf-8') as f:
    f.write(template.replace('<!-- INJECT_HERE -->', auth_box_html.replace('{HTML}', signup_content)))

# 2. Iterate all existing HTML files to swap the buttons and remove old modal
for html_file in glob.glob(os.path.join(base_dir, "*.html")):
    # Skip the ones we just wrote
    if html_file.endswith("login.html") or html_file.endswith("signup.html"):
        continue
        
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Replace buttons
    content = re.sub(r'<button class="btn btn-ghost" id="loginBtn">Login</button>', r'<a href="login.html" class="btn btn-ghost">Login</a>', content)
    content = re.sub(r'<button class="btn btn-primary" id="signupBtn">Get Started</button>', r'<a href="signup.html" class="btn btn-primary">Get Started</a>', content)
    
    # Hero button specifically in index.html
    content = re.sub(r'<button class="btn btn-primary btn-large" id="heroSignupBtn">Get Started Now</button>', r'<a href="signup.html" class="btn btn-primary btn-large">Get Started Now</a>', content)
    
    # Delete the auth modal block
    content = re.sub(r'<!-- Auth Modal.*?</div>\s*</div>', '', content, flags=re.DOTALL)
    
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(content)

print("Auth pages separated and links updated!")
