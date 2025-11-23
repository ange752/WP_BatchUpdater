# Fixing IMAGE Formulas in Google Sheets

Google Sheets automatically adds a leading apostrophe (`'`) to formulas when importing CSV files as a security measure. This prevents the `=IMAGE()` formulas from working.

## Quick Fix (Manual)

After importing the CSV into Google Sheets:

1. Select the entire `post_image` column (click the column header)
2. Press `Ctrl+H` (Windows/Linux) or `Cmd+Shift+H` (Mac) to open Find & Replace
3. In the "Find" field, enter: `'=IMAGE`
4. In the "Replace" field, enter: `=IMAGE`
5. Click "Replace all"
6. The images should now display!

## Automated Fix (Google Apps Script)

1. Open your Google Sheet
2. Go to **Extensions** > **Apps Script**
3. Copy and paste the code from `fix_google_sheets_formulas.gs`
4. Click the **Run** button (▶️)
5. You may need to authorize the script the first time
6. The script will automatically remove all leading apostrophes from IMAGE formulas

## Alternative: Import as Text First

If you want to avoid the apostrophe issue entirely:

1. Import the CSV normally
2. The formulas will have apostrophes
3. Use the Find & Replace method above to fix them

The apostrophe is added by Google Sheets during import for security reasons (to prevent formula injection attacks), so it can't be prevented in the CSV file itself.

