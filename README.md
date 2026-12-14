# Certificate Generator

Generate one personalized certificate per Excel row.

## Setup
1. Install Python 3.10+.
2. Put `certificate.png` and `names.xlsx` in this folder.
3. In Excel, put the heading `Name` in cell A1 and one person's full name per row.
4. Open this folder in VS Code Terminal and run:

```bash
python -m pip install -r requirements.txt
python certificate_generator.py
```

The `output` folder will contain individual PNGs, a combined PDF, and a ZIP of individual PDFs. Inspect `cleaned_template_preview.png` before distributing certificates.

## Settings
At the top of `certificate_generator.py`, adjust `NAME_REGION`, `NAME_CENTER_X`, `NAME_TOP_Y`, `FONT_SIZE`, and `MAX_NAME_WIDTH` if the template changes. The default coordinates are calibrated to the certificate image supplied with this project.

## Upload to GitHub
1. Go to https://github.com/new and create a repository named `certificate-generator`.
2. Choose **Private** if the template is university-owned or not approved for public distribution.
3. Do not upload participant Excel files or generated certificates containing personal information.
4. Upload `certificate_generator.py`, `README.md`, `requirements.txt`, `.gitignore`, and only a blank template you are allowed to share.

Or use Git in the VS Code terminal:

```bash
git init
git add certificate_generator.py README.md requirements.txt .gitignore
git commit -m "Add certificate generator"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/certificate-generator.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. For future use, download/clone the repository, add your own `certificate.png` and `names.xlsx`, then run the commands above.
