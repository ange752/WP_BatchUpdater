/**
 * Google Apps Script to remove leading apostrophes from IMAGE formulas
 * 
 * Instructions:
 * 1. Open your Google Sheet
 * 2. Go to Extensions > Apps Script
 * 3. Paste this code
 * 4. Click Run (you may need to authorize the script)
 * 5. The apostrophes will be removed from the post_image column
 */

function removeApostrophesFromFormulas() {
  Logger.log('=== Script started ===');
  Logger.log('Getting active sheet...');
  
  var sheet = SpreadsheetApp.getActiveSheet();
  var sheetName = sheet.getName();
  Logger.log('Active sheet: ' + sheetName);
  
  var dataRange = sheet.getDataRange();
  var values = dataRange.getValues();
  Logger.log('Total rows in sheet: ' + values.length);
  
  // Find the post_image column index
  var headerRow = values[0];
  Logger.log('Header row: ' + headerRow.join(', ').substring(0, 100) + '...');
  
  var imageColumnIndex = headerRow.indexOf('post_image');
  Logger.log('Searching for post_image column...');
  
  if (imageColumnIndex === -1) {
    Logger.log('ERROR: post_image column not found!');
    Logger.log('Available columns: ' + headerRow.join(', '));
    SpreadsheetApp.getUi().alert('post_image column not found. Please check the column name.');
    return;
  }
  
  Logger.log('✓ Found post_image column at index: ' + imageColumnIndex + ' (column ' + String.fromCharCode(65 + imageColumnIndex) + ')');
  
  // Process each row (skip header) - ONLY the post_image column
  Logger.log('Processing cells in post_image column only...');
  var modified = 0;
  var totalCells = values.length - 1;
  var range = sheet.getRange(2, imageColumnIndex + 1, totalCells, 1);
  var cellValues = range.getValues();
  var formulas = [];
  
  Logger.log('Examining ' + totalCells + ' cells in post_image column (column ' + String.fromCharCode(65 + imageColumnIndex) + ')...');
  
  for (var i = 0; i < cellValues.length; i++) {
    // Only process cells in the post_image column
    var cellValue = cellValues[i][0];
    var cell = range.getCell(i + 1, 1);
    var cellFormula = cell.getFormula();
    var cellDisplayValue = cell.getDisplayValue();
    var cellNumberFormat = cell.getNumberFormat();
    
    // Verify we're in the right column (safety check)
    var currentColumn = cell.getColumn();
    if (currentColumn !== imageColumnIndex + 1) {
      Logger.log('ERROR: Column mismatch! Expected ' + (imageColumnIndex + 1) + ' but got ' + currentColumn);
      continue;
    }
    
    // Log every 100th cell for progress
    if (i % 100 === 0 && i > 0) {
      Logger.log('Progress: Processed ' + i + ' of ' + totalCells + ' cells (found ' + modified + ' to fix so far)...');
    }
    
    // Debug: Show first few cells with IMAGE formulas to see what we're dealing with
    if (i < 10 && (cellValue && typeof cellValue === 'string' && cellValue.indexOf('IMAGE') !== -1) || 
        (cellFormula && cellFormula.indexOf('IMAGE') !== -1) ||
        (cellDisplayValue && cellDisplayValue.indexOf('IMAGE') !== -1)) {
      Logger.log('=== DEBUG Row ' + (i + 2) + ' ===');
      Logger.log('Cell value type: ' + typeof cellValue);
      Logger.log('Cell value: ' + cellValue);
      Logger.log('Cell display value: ' + cellDisplayValue);
      Logger.log('Cell formula: ' + cellFormula);
      Logger.log('Cell number format: ' + cellNumberFormat);
      if (cellValue && typeof cellValue === 'string' && cellValue.length > 0) {
        Logger.log('Value first char code: ' + cellValue.charCodeAt(0) + ' ("' + cellValue.charAt(0) + '")');
        Logger.log('Value starts with =: ' + cellValue.startsWith('='));
        Logger.log('Value starts with \': ' + cellValue.startsWith("'"));
      }
      if (cellDisplayValue && typeof cellDisplayValue === 'string' && cellDisplayValue.length > 0) {
        Logger.log('Display first char code: ' + cellDisplayValue.charCodeAt(0) + ' ("' + cellDisplayValue.charAt(0) + '")');
        Logger.log('Display starts with =: ' + cellDisplayValue.startsWith('='));
        Logger.log('Display starts with \': ' + cellDisplayValue.startsWith("'"));
      }
      if (cellFormula && typeof cellFormula === 'string' && cellFormula.length > 0) {
        Logger.log('Formula first char code: ' + cellFormula.charCodeAt(0) + ' ("' + cellFormula.charAt(0) + '")');
      }
      Logger.log('========================');
    }
    
    // Only modify cells in post_image column that contain IMAGE
    // Simple approach: if cell contains IMAGE and has content, remove first character
    var textToUse = '';
    var source = '';
    var hasImage = false;
    
    // Check if any of the cell values contain IMAGE
    if (cellDisplayValue && typeof cellDisplayValue === 'string' && cellDisplayValue.indexOf('IMAGE') !== -1) {
      textToUse = cellDisplayValue;
      source = 'displayValue';
      hasImage = true;
    }
    else if (cellValue && typeof cellValue === 'string' && cellValue.indexOf('IMAGE') !== -1) {
      textToUse = cellValue;
      source = 'cellValue';
      hasImage = true;
    }
    else if (cellFormula && typeof cellFormula === 'string' && cellFormula.indexOf('IMAGE') !== -1) {
      textToUse = cellFormula;
      source = 'formula';
      hasImage = true;
    }
    
    // Only modify if it contains IMAGE (post_image column cells with formulas)
    if (hasImage && textToUse.length > 0) {
      // Check if it already starts with =IMAGE (no need to remove)
      if (textToUse.indexOf('=IMAGE') === 0) {
        // Already correct, keep it
        formulas.push([textToUse]);
        if (i < 3) {
          Logger.log('Row ' + (i + 2) + ' (post_image): Already correct (starts with =IMAGE)');
        }
      }
      else if (textToUse.length > 1) {
        // Remove first character from post_image column cell
        var cleanFormula = textToUse.substring(1);
        formulas.push([cleanFormula]);
        modified++;
        Logger.log('✓ MODIFYING Row ' + (i + 2) + ' (post_image column): Removed first character from ' + source);
        Logger.log('  Before: ' + textToUse.substring(0, 70) + '...');
        Logger.log('  After:  ' + cleanFormula.substring(0, 70) + '...');
      }
      else {
        // Too short, keep as is
        formulas.push([textToUse]);
      }
    }
    else {
      // No IMAGE formula found in post_image column, keep as is
      formulas.push([cellValue || '']);
    }
  }
  
  Logger.log('=== Processing complete ===');
  Logger.log('Total cells examined: ' + totalCells);
  Logger.log('Cells with apostrophes found: ' + modified);
  
  // Clear the entire range first, then set formulas fresh
  if (modified > 0) {
    Logger.log('Clearing cell contents...');
    range.clearContent(); // Delete all cell contents
    Logger.log('Writing clean formulas...');
    range.setFormulas(formulas); // Rewrite with clean formulas
    Logger.log('✓ Successfully updated ' + modified + ' formulas');
    SpreadsheetApp.getUi().alert('Successfully removed apostrophes from ' + modified + ' IMAGE formulas. Images should now display!');
  } else {
    Logger.log('No formulas with apostrophes found. They may already be fixed.');
    SpreadsheetApp.getUi().alert('No formulas with apostrophes found. They may already be fixed.');
  }
  
  Logger.log('=== Script finished ===');
}

