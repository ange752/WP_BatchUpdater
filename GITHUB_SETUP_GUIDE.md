# Step-by-Step: Push Project to New GitHub Repository

## Prerequisites

- [ ] GitHub account (create at https://github.com if needed)
- [ ] Git installed on your computer
- [ ] Terminal/command line access

---

## Part 1: Check Git Installation

### Step 1: Verify Git is Installed

**On your local machine:**

```bash
git --version
```

**Expected output:**
```
git version 2.x.x
```

**If not installed:**
- **Mac:** `brew install git` or download from https://git-scm.com
- **Windows:** Download from https://git-scm.com/download/win
- **Linux:** `sudo apt install git` (Ubuntu) or `sudo yum install git` (CentOS)

---

## Part 2: Create GitHub Repository

### Step 2: Create New Repository on GitHub

1. Go to **https://github.com** and sign in
2. Click the **"+"** icon in the top right
3. Select **"New repository"**
4. Fill in the form:
   - **Repository name:** `wordpress-batch-updater` (or your preferred name)
   - **Description:** `Batch update WordPress posts with navigation categories`
   - **Visibility:** 
     - ✅ **Public** (anyone can see)
     - ✅ **Private** (only you can see) - Recommended
   - **DO NOT** check "Initialize with README" (we'll add files manually)
   - **DO NOT** add .gitignore or license (we'll add our own)
5. Click **"Create repository"**

### Step 3: Copy Repository URL

After creating the repo, GitHub will show you the repository URL. **Copy it** - you'll need it later.

**It will look like:**
```
https://github.com/YOUR_USERNAME/wordpress-batch-updater.git
```

Or if using SSH:
```
git@github.com:YOUR_USERNAME/wordpress-batch-updater.git
```

---

## Part 3: Initialize Git Locally

### Step 4: Navigate to Project Directory

**On your local machine:**

```bash
cd /Users/angela/WordpressStuff
pwd
# Should show: /Users/angela/WordpressStuff
```

### Step 5: Check if Git is Already Initialized

```bash
ls -la .git
```

**If you see:** `ls: .git: No such file or directory`
- ✅ Good! Git is not initialized yet (proceed to Step 6)

**If you see:** A `.git` folder
- ⚠️ Git is already initialized (skip Step 6, go to Step 7)

### Step 6: Initialize Git Repository

```bash
git init
```

**Expected output:**
```
Initialized empty Git repository in /Users/angela/WordpressStuff/.git/
```

---

## Part 4: Create .gitignore File

### Step 7: Create .gitignore

**Create a `.gitignore` file to exclude sensitive/unnecessary files:**

```bash
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
Thumbs.db

# Logs
*.log
*.txt
!requirements.txt
!README*.txt

# Sensitive data
*.csv
!foodchannel_nav.csv
*.xlsx
*.xls
*.xml
*.pem
*_key.pem
*password*
*secret*
*credentials*

# Reports (optional - uncomment if you don't want to track reports)
# final_report_*.txt
# errors.csv
# not_found_*.csv

# Data directories (optional - uncomment if you don't want to track data)
# csv_from_excel/
# backups/
# foodchannel_all_with_navigation_clean*/

# EC2 files
*.pem
ec2_*.pem

# Temporary files
*.tmp
*.bak
*.swp
EOF
```

**Verify it was created:**
```bash
cat .gitignore
```

---

## Part 5: Configure Git (First Time Only)

### Step 8: Set Git User Information

**If you haven't configured Git before:**

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

**Verify:**
```bash
git config --global user.name
git config --global user.email
```

---

## Part 6: Add Files to Git

### Step 9: Check What Will Be Added

```bash
git status
```

**You'll see:**
- Files in red = not tracked yet
- Files in green = staged for commit

### Step 10: Add All Files

```bash
git add .
```

**Or add specific files:**
```bash
# Add Python scripts
git add *.py

# Add documentation
git add *.md

# Add configuration
git add requirements.txt
git add .gitignore

# Add data_processing folder
git add data_processing/
```

### Step 11: Verify Files Are Staged

```bash
git status
```

**You should see files listed in green (staged for commit)**

---

## Part 7: Create Initial Commit

### Step 12: Create First Commit

```bash
git commit -m "Initial commit: WordPress batch update scripts and documentation"
```

**Expected output:**
```
[main (or master) xxxxxxx] Initial commit: WordPress batch update scripts and documentation
 X files changed, X insertions(+)
```

---

## Part 8: Connect to GitHub

### Step 13: Add Remote Repository

**Replace `YOUR_USERNAME` and `REPO_NAME` with your actual values:**

```bash
git remote add origin https://github.com/YOUR_USERNAME/wordpress-batch-updater.git
```

**Example:**
```bash
git remote add origin https://github.com/angela/wordpress-batch-updater.git
```

**Verify remote was added:**
```bash
git remote -v
```

**Should show:**
```
origin  https://github.com/YOUR_USERNAME/wordpress-batch-updater.git (fetch)
origin  https://github.com/YOUR_USERNAME/wordpress-batch-updater.git (push)
```

---

## Part 9: Push to GitHub

### Step 14: Rename Branch to Main (if needed)

**Check current branch name:**
```bash
git branch
```

**If it says `master`, rename to `main`:**
```bash
git branch -M main
```

### Step 15: Push to GitHub

```bash
git push -u origin main
```

**If using `master` branch:**
```bash
git push -u origin master
```

**You'll be prompted for credentials:**
- **Username:** Your GitHub username
- **Password:** Your GitHub Personal Access Token (NOT your regular password)

### Step 16: Create Personal Access Token (If Needed)

**If you don't have a Personal Access Token:**

1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click **"Generate new token (classic)"**
3. Give it a name: `WordPress Updater`
4. Select scopes:
   - ✅ `repo` (full control of private repositories)
5. Click **"Generate token"**
6. **Copy the token immediately** (you won't see it again!)
7. Use this token as your password when pushing

---

## Part 10: Verify Upload

### Step 17: Check GitHub Repository

1. Go to your GitHub repository page:
   ```
   https://github.com/YOUR_USERNAME/wordpress-batch-updater
   ```

2. You should see:
   - ✅ All your files
   - ✅ README files
   - ✅ Python scripts
   - ✅ Documentation

### Step 18: Verify Local Connection

```bash
git remote -v
git log --oneline -5
```

---

## Part 11: Future Updates

### Step 19: Making Changes and Pushing Updates

**After making changes to files:**

```bash
# 1. Check what changed
git status

# 2. Add changed files
git add .

# 3. Commit changes
git commit -m "Description of changes"

# 4. Push to GitHub
git push
```

**Example:**
```bash
git add batch_update_wordpress_posts.py
git commit -m "Added error-report feature"
git push
```

---

## Troubleshooting

### Error: "remote origin already exists"

**Solution:**
```bash
# Remove existing remote
git remote remove origin

# Add correct remote
git remote add origin https://github.com/YOUR_USERNAME/wordpress-batch-updater.git
```

### Error: "Authentication failed"

**Solution:**
- Use Personal Access Token, not password
- Make sure token has `repo` scope
- Try using SSH instead of HTTPS

### Error: "Permission denied"

**Solution:**
- Check repository name is correct
- Verify you have write access
- Check your GitHub username is correct

### Error: "Large files" (if files are too big)

**Solution:**
- Add large files to `.gitignore`
- Use Git LFS for large files:
  ```bash
  git lfs install
  git lfs track "*.csv"
  git add .gitattributes
  ```

### Want to Use SSH Instead of HTTPS

**1. Generate SSH key (if you don't have one):**
```bash
ssh-keygen -t ed25519 -C "your.email@example.com"
```

**2. Add SSH key to GitHub:**
- Copy public key: `cat ~/.ssh/id_ed25519.pub`
- Go to GitHub → Settings → SSH and GPG keys → New SSH key
- Paste key and save

**3. Change remote URL:**
```bash
git remote set-url origin git@github.com:YOUR_USERNAME/wordpress-batch-updater.git
```

**4. Test connection:**
```bash
ssh -T git@github.com
```

---

## Quick Reference Commands

```bash
# Initialize
git init

# Add files
git add .

# Commit
git commit -m "Your message"

# Connect to GitHub
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Push
git push -u origin main

# Check status
git status

# View history
git log --oneline

# Update remote URL
git remote set-url origin NEW_URL
```

---

## Security Notes

### ⚠️ Important: What NOT to Commit

**Never commit:**
- ❌ Passwords or API keys
- ❌ `.pem` files (SSH keys)
- ❌ Personal Access Tokens
- ❌ Large data files (CSV, Excel with actual data)
- ❌ Sensitive credentials

**The `.gitignore` file should exclude:**
- `*.pem`
- `*password*`
- `*secret*`
- `*.csv` (data files)
- `*.xlsx` (data files)

**If you accidentally committed sensitive data:**
1. Remove it from Git history (use `git filter-branch` or BFG Repo-Cleaner)
2. Change the exposed credentials immediately
3. Add to `.gitignore` to prevent future commits

---

## Success Checklist

- [ ] Git is installed
- [ ] GitHub repository created
- [ ] Git initialized locally
- [ ] `.gitignore` created
- [ ] Files added to Git
- [ ] Initial commit created
- [ ] Remote repository connected
- [ ] Files pushed to GitHub
- [ ] Repository visible on GitHub
- [ ] Personal Access Token created (if using HTTPS)

---

## Next Steps

After pushing to GitHub:

1. **Add a README.md** in the root (if you haven't already)
2. **Add a LICENSE** file (if you want to open source)
3. **Create releases** for major versions
4. **Set up GitHub Actions** for automated testing (optional)
5. **Add collaborators** if working with a team

---

**You're all set! Your project is now on GitHub! 🎉**

