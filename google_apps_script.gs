// =====================================================================
// Shiv Shakti Computers — Google Apps Script Web App
// Deploy as: Execute as "Me", Access "Anyone"
// =====================================================================

const SHEET_NAME = 'Products';
const HEADERS    = ['id', 'name', 'price', 'category', 'description', 'image'];

function doPost(e) {
  try {
    const body    = JSON.parse(e.postData.contents || '{}');
    const action  = body.action;
    const payload = body.payload || {};
    const sheet   = getSheet();

    if (action === 'list') {
      return jsonResponse({ success: true, products: listProducts(sheet) });
    }

    if (action === 'create') {
      sheet.appendRow(HEADERS.map(h => payload[h] || ''));
      return jsonResponse({ success: true, product: payload });
    }

    if (action === 'update') {
      const row = findRowById(sheet, payload.id);
      if (!row) return jsonResponse({ success: false, message: 'Product not found' });
      sheet.getRange(row, 1, 1, HEADERS.length)
           .setValues([HEADERS.map(h => payload[h] || '')]);
      return jsonResponse({ success: true, product: payload });
    }

    if (action === 'delete') {
      const row = findRowById(sheet, payload.id);
      if (!row) return jsonResponse({ success: false, message: 'Product not found' });
      sheet.deleteRow(row);
      return jsonResponse({ success: true });
    }

    return jsonResponse({ success: false, message: 'Invalid action: ' + action });

  } catch (err) {
    return jsonResponse({ success: false, message: err.message });
  }
}

// Also handle GET for easy testing
function doGet(e) {
  const sheet    = getSheet();
  const products = listProducts(sheet);
  return jsonResponse({ success: true, count: products.length, products: products });
}

function getSheet() {
  const ss    = SpreadsheetApp.getActiveSpreadsheet();
  let sheet   = ss.getSheetByName(SHEET_NAME);
  if (!sheet) sheet = ss.insertSheet(SHEET_NAME);
  // Write headers if sheet is empty
  if (sheet.getLastRow() === 0) {
    sheet.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]);
    sheet.getRange(1, 1, 1, HEADERS.length)
         .setFontWeight('bold')
         .setBackground('#1a2d42')
         .setFontColor('#ffffff');
  }
  return sheet;
}

function listProducts(sheet) {
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return [];
  const rows = sheet.getRange(2, 1, lastRow - 1, HEADERS.length).getValues();
  return rows
    .filter(row => row[0]) // skip rows without id
    .map(row => {
      const product = {};
      HEADERS.forEach((h, i) => product[h] = String(row[i] || ''));
      return product;
    });
}

function findRowById(sheet, id) {
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return null;
  const ids = sheet.getRange(2, 1, lastRow - 1, 1).getValues();
  for (let i = 0; i < ids.length; i++) {
    if (String(ids[i][0]) === String(id)) return i + 2;
  }
  return null;
}

function jsonResponse(data) {
  return ContentService
    .createTextOutput(JSON.stringify(data))
    .setMimeType(ContentService.MimeType.JSON);
}
