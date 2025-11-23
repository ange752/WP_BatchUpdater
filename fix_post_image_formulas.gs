/**
 * Clean script to fix IMAGE formulas in post_image column
 * 
 * Removes the first character from cells in post_image column if it's not "="
 * 
 * Instructions:
 * 1. Open your Google Sheet
 * 2. Go to Extensions > Apps Script
 * 3. Paste this code
 * 4. Click Run (you may need to authorize the script)
 */

function removeApostrophesFromFormulas() {
  Logger.log('=== Script started ===');
  
  var sheet = SpreadsheetApp.getActiveSheet();
  var sheetName = sheet.getName();
  Logger.log('Active sheet: ' + sheetName);
  
  // Get all data
  var dataRange = sheet.getDataRange();
  var values = dataRange.getValues();
  Logger.log('Total rows: ' + values.length);
  
  // Find post_image column
  var headerRow = values[0];
  var imageColumnIndex = headerRow.indexOf('post_image');
  
  if (imageColumnIndex === -1) {
    Logger.log('ERROR: post_image column not found!');
    Logger.log('Available columns: ' + headerRow.slice(0, 10).join(', ') + '...');
    SpreadsheetApp.getUi().alert('post_image column not found!');
    return;
  }
  
  var columnLetter = String.fromCharCode(65 + imageColumnIndex);
  Logger.log('✓ Found post_image column at index ' + imageColumnIndex + ' (column ' + columnLetter + ')');
  
  // Get the range for post_image column (skip header)
  var totalRows = values.length - 1;
  var range = sheet.getRange(2, imageColumnIndex + 1, totalRows, 1);
  Logger.log('Processing ' + totalRows + ' cells in post_image column...');
  
  var modified = 0;
  var formulas = [];
  
  // Process each cell - ONLY in post_image column
  for (var i = 0; i < totalRows; i++) {
    var cell = range.getCell(i + 1, 1);
    
    // Safety check: verify we're in the post_image column
    var currentColumn = cell.getColumn();
    if (currentColumn !== imageColumnIndex + 1) {
      Logger.log('ERROR: Column mismatch! Expected column ' + (imageColumnIndex + 1) + ' but got ' + currentColumn);
      continue;
    }
    
    var cellValue = cell.getValue();
    var cellDisplayValue = cell.getDisplayValue();
    var cellFormula = cell.getFormula();
    
    // Debug first 5 cells
    if (i < 5) {
      Logger.log('--- Row ' + (i + 2) + ' ---');
      Logger.log('Value: ' + cellValue);
      Logger.log('Display: ' + cellDisplayValue);
      Logger.log('Formula: ' + cellFormula);
    }
    
    // Check all three sources to find where the apostrophe actually is
    // The apostrophe might be in the display value even if formula shows "="
    var textToCheck = '';
    var source = '';
    
    // Try to get the raw text - check if display value shows apostrophe
    if (cellDisplayValue && typeof cellDisplayValue === 'string' && cellDisplayValue.length > 0) {
      textToCheck = cellDisplayValue;
      source = 'displayValue';
    } else if (cellFormula && typeof cellFormula === 'string' && cellFormula.length > 0) {
      textToCheck = cellFormula;
      source = 'formula';
    } else if (cellValue && typeof cellValue === 'string' && cellValue.length > 0) {
      textToCheck = cellValue;
      source = 'cellValue';
    }
    
    // Debug: show what we're seeing
    if (i < 5) {
      Logger.log('Row ' + (i + 2) + ' - Display: "' + cellDisplayValue + '"');
      Logger.log('Row ' + (i + 2) + ' - Formula: "' + cellFormula + '"');
      Logger.log('Row ' + (i + 2) + ' - Value: "' + cellValue + '"');
      if (textToCheck.length > 0) {
        Logger.log('Row ' + (i + 2) + ' - Using: ' + source + ' = "' + textToCheck + '"');
        Logger.log('Row ' + (i + 2) + ' - First char: "' + textToCheck.charAt(0) + '" (code: ' + textToCheck.charCodeAt(0) + ')');
      }
    }
    
    // If we have text, check if it starts with "="
    // If not, remove first character
    if (textToCheck.length > 0) {
      var firstChar = textToCheck.charAt(0);
      var firstCharCode = textToCheck.charCodeAt(0);
      
      // Check if first character is "=" (char code 61)
      if (firstCharCode !== 61) {
        // Not "=", remove first character
        var cleanFormula = textToCheck.substring(1);
        formulas.push([cleanFormula]);
        modified++;
        
        Logger.log('✓ MODIFYING Row ' + (i + 2) + ' (post_image): Removed first char "' + firstChar + '" (code ' + firstCharCode + ') from ' + source);
        Logger.log('  Before: ' + textToCheck.substring(0, 70) + '...');
        Logger.log('  After:  ' + cleanFormula.substring(0, 70) + '...');
      } else {
        // Already starts with "=", keep as is
        formulas.push([textToCheck]);
        if (i < 3) {
          Logger.log('Row ' + (i + 2) + ': Already starts with "=" (code 61), keeping as is');
        }
      }
    } else {
      // Empty cell, keep as is
      formulas.push(['']);
    }
    
    // Progress update every 100 rows
    if ((i + 1) % 100 === 0) {
      Logger.log('Progress: Processed ' + (i + 1) + ' of ' + totalRows + ' (modified ' + modified + ' so far)');
    }
  }
  
  Logger.log('=== Processing complete ===');
  Logger.log('Total cells processed: ' + totalRows);
  Logger.log('Cells modified: ' + modified);
  
  // Clear and rewrite all formulas
  if (modified > 0) {
    Logger.log('Clearing post_image column...');
    range.clearContent();
    
    Logger.log('Writing clean formulas...');
    range.setFormulas(formulas);
    
    Logger.log('✓ Successfully fixed ' + modified + ' formulas');
    SpreadsheetApp.getUi().alert('Fixed ' + modified + ' formulas in post_image column!');
  } else {
    Logger.log('No modifications needed - all formulas already start with "="');
    SpreadsheetApp.getUi().alert('All formulas are already correct!');
  }
  
  Logger.log('=== Script finished ===');
}

