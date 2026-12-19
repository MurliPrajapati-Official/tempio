// ===============================================
// TEMPIO MARKETPLACE - FULL DBMS APPS SCRIPT
// Features: Products, Reviews, Auth, Orders
// ===============================================

function hashPassword(password) {
  var rawHash = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, password);
  var txtHash = '';
  for (j=0; j<rawHash.length; j++) {
    var hashVal = rawHash[j];
    if (hashVal < 0) hashVal += 256;
    if (hashVal.toString(16).length == 1) txtHash += "0";
    txtHash += hashVal.toString(16);
  }
  return txtHash;
}

function generateUUID() {
  return 'usr_' + Utilities.getUuid().replace(/-/g, '').substring(0, 16);
}

function doGet(e) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var action = (e && e.parameter && e.parameter.action) ? e.parameter.action : "products";
  
  if (action === "reviews") {
    var reviewSheet = ss.getSheetByName("Reviews");
    if (!reviewSheet) return ContentService.createTextOutput("[]").setMimeType(ContentService.MimeType.JSON);
    
    var data = reviewSheet.getDataRange().getValues();
    if (data.length < 2) return ContentService.createTextOutput("[]").setMimeType(ContentService.MimeType.JSON);
    
    var headers = data[0];
    var result = [];
    for (var i = 1; i < data.length; i++) {
        var obj = {};
        for (var j = 0; j < headers.length; j++) {
            obj[headers[j]] = data[i][j];
        }
        result.push(obj);
    }
    return ContentService.createTextOutput(JSON.stringify(result)).setMimeType(ContentService.MimeType.JSON);
  } 
  else if (action === "get_orders") {
    var userId = e.parameter.user_id;
    if (!userId) return ContentService.createTextOutput(JSON.stringify({"error": "No user_id provided"})).setMimeType(ContentService.MimeType.JSON);
    
    var ordersSheet = ss.getSheetByName("Orders");
    if (!ordersSheet) return ContentService.createTextOutput("[]").setMimeType(ContentService.MimeType.JSON);
    
    var data = ordersSheet.getDataRange().getValues();
    var productsArray = [];
    
    // Format: User ID | Product IDs (Comma separated)
    for (var i = 1; i < data.length; i++) {
        if (String(data[i][0]) === String(userId)) {
            var rawProds = String(data[i][1]).split(',');
            for (var k=0; k<rawProds.length; k++) {
                if (rawProds[k].trim() !== "") {
                    productsArray.push(rawProds[k].trim());
                }
            }
        }
    }
    return ContentService.createTextOutput(JSON.stringify(productsArray)).setMimeType(ContentService.MimeType.JSON);
  }
  else {
    // Default to the first sheet (Products) to guarantee safety
    var sheet = ss.getSheets()[0];
    var data = sheet.getDataRange().getValues();
    if(data.length === 0) return ContentService.createTextOutput("[]").setMimeType(ContentService.MimeType.JSON);
    var headers = data[0];
    var result = [];
    
    for (var i = 1; i < data.length; i++) {
        var obj = {};
        for (var j = 0; j < headers.length; j++) {
            obj[headers[j]] = data[i][j];
        }
        result.push(obj);
    }
    return ContentService.createTextOutput(JSON.stringify(result)).setMimeType(ContentService.MimeType.JSON);
  }
}

// --------------------------------------------------------------------------------------
// POST HANDLER (Writes & Authentication)
// --------------------------------------------------------------------------------------
function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.tryLock(10000); // 10 second timeout for concurrency handling
  
  try {
    var params = JSON.parse(e.postData.contents);
    var action = params.action || (params.product_id ? "checkout_success" : "unknown");
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    
    // ============================================
    // AUTHENTICATION: SIGN UP
    // ============================================
    if (action === "auth_signup") {
      var loginSheet = ss.getSheetByName("Login");
      if (!loginSheet) {
        loginSheet = ss.insertSheet("Login");
        loginSheet.appendRow(["User ID", "Username", "Email", "Password Hash", "Get Notifications", "Last Modified"]);
      } else {
        // Ensure columns exist gracefully
        var heads = loginSheet.getRange(1, 1, 1, loginSheet.getLastColumn() || 1).getValues()[0];
        if (heads.indexOf("Get Notifications") === -1) {
            loginSheet.getRange(1, loginSheet.getLastColumn() + 1).setValue("Get Notifications");
            loginSheet.getRange(1, loginSheet.getLastColumn() + 1).setValue("Last Modified");
        }
      }
      
      var email = String(params.email || "").toLowerCase().trim();
      var username = String(params.username || "").trim();
      var password = String(params.password || "");
      
      if (!email || !password || !username) throw new Error("Missing required fields");
      
      var data = loginSheet.getDataRange().getValues();
      for (var i = 1; i < data.length; i++) {
        if (String(data[i][2]).toLowerCase().trim() === email) {
            throw new Error("Email securely registered already.");
        }
      }
      
      var newUserId = generateUUID();
      var hashedPass = hashPassword(password);
      
      loginSheet.appendRow([newUserId, username, email, hashedPass, "yes", ""]);
      
      return ContentService.createTextOutput(JSON.stringify({
          "success": true, 
          "user_id": newUserId,
          "username": username,
          "email": email,
          "get_notifications": "yes"
      })).setMimeType(ContentService.MimeType.JSON);
    }
    
    // ============================================
    // AUTHENTICATION: LOGIN
    // ============================================
    else if (action === "auth_login") {
      var loginSheet = ss.getSheetByName("Login");
      if (!loginSheet) throw new Error("Database not initialized");
      
      var email = String(params.email || "").toLowerCase().trim();
      var password = String(params.password || "");
      if (!email || !password) throw new Error("Missing credentials");
      
      var hashedPass = hashPassword(password);
      var data = loginSheet.getDataRange().getValues();
      
      for (var i = 1; i < data.length; i++) {
         if (String(data[i][2]).toLowerCase().trim() === email && String(data[i][3]) === hashedPass) {
             var notif = (data[i].length > 4 && data[i][4] !== "") ? String(data[i][4]) : "yes";
             return ContentService.createTextOutput(JSON.stringify({
                 "success": true,
                 "user_id": data[i][0],
                 "username": data[i][1],
                 "email": data[i][2],
                 "get_notifications": notif
             })).setMimeType(ContentService.MimeType.JSON);
         }
      }
      
      throw new Error("Invalid email or password");
    }

    // ============================================
    // AUTHENTICATION: UPDATE PROFILE
    // ============================================
    else if (action === "auth_update_profile") {
      var loginSheet = ss.getSheetByName("Login");
      if (!loginSheet) throw new Error("Database not initialized");
      
      var userId = params.user_id;
      if (!userId) throw new Error("Missing user_id");
      
      var data = loginSheet.getDataRange().getValues();
      var rowIndex = -1;
      var lastModifiedStr = "";
      
      for (var i = 1; i < data.length; i++) {
          if (String(data[i][0]) === String(userId)) {
              rowIndex = i + 1;
              lastModifiedStr = data[i].length > 5 ? String(data[i][5]) : "";
              break;
          }
      }
      
      if (rowIndex === -1) throw new Error("User not found");
      
      if (lastModifiedStr) {
          var lastDate = new Date(lastModifiedStr);
          var now = new Date();
          var diffTime = Math.abs(now - lastDate);
          var diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
          if (diffDays <= 30) {
              throw new Error("You can only change your profile details once every 30 days.");
          }
      }
      
      var email = String(params.email || "").toLowerCase().trim();
      var username = String(params.username || "").trim();
      var password = String(params.password || "");
      if (!email || !username) throw new Error("Missing required fields");
      
      var currHashed = String(data[rowIndex-2][3]);
      var hashedPass = password ? hashPassword(password) : currHashed;
      
      loginSheet.getRange(rowIndex, 2).setValue(username);
      loginSheet.getRange(rowIndex, 3).setValue(email);
      loginSheet.getRange(rowIndex, 4).setValue(hashedPass);
      loginSheet.getRange(rowIndex, 6).setValue(new Date().toISOString());
      
      return ContentService.createTextOutput(JSON.stringify({
          "success": true, 
          "username": username,
          "email": email
      })).setMimeType(ContentService.MimeType.JSON);
    }
    
    // ============================================
    // AUTHENTICATION: DELETE ACCOUNT
    // ============================================
    else if (action === "delete_account") {
      var userId = params.user_id;
      if (!userId) throw new Error("Missing user_id");
      
      var loginSheet = ss.getSheetByName("Login");
      if (loginSheet) {
          var data = loginSheet.getDataRange().getValues();
          for (var i = 1; i < data.length; i++) {
              if (String(data[i][0]) === String(userId)) {
                  // Blank out the row completely instead of deleting to preserve indices
                  loginSheet.getRange(i+1, 1, 1, loginSheet.getLastColumn()).setValues([new Array(loginSheet.getLastColumn()).fill("")]);
                  break;
              }
          }
      }
      
      var ordersSheet = ss.getSheetByName("Orders");
      if (ordersSheet) {
          var oData = ordersSheet.getDataRange().getValues();
          for (var i = 1; i < oData.length; i++) {
              if (String(oData[i][0]) === String(userId)) {
                  ordersSheet.getRange(i+1, 1, 1, 2).setValues([["", ""]]);
              }
          }
      }
      
      var reviewSheet = ss.getSheetByName("Reviews");
      // reviews stored user id in 'name' column now
      if (reviewSheet) {
          var rData = reviewSheet.getDataRange().getValues();
          for (var i = 1; i < rData.length; i++) {
              if (String(rData[i][1]) === String(userId)) {
                  reviewSheet.getRange(i+1, 1, 1, 5).setValues([["", "", "", "", ""]]);
              }
          }
      }
      
      return ContentService.createTextOutput(JSON.stringify({"success": true})).setMimeType(ContentService.MimeType.JSON);
    }
    
    // ============================================
    // AUTHENTICATION: NOTIFICATIONS
    // ============================================
    else if (action === "update_notifications") {
        var userId = params.user_id;
        var notify = params.notify ? "yes" : "";
        if (!userId) throw new Error("Missing user_id");
        
        var loginSheet = ss.getSheetByName("Login");
        if (loginSheet) {
            var data = loginSheet.getDataRange().getValues();
            for (var i = 1; i < data.length; i++) {
                if (String(data[i][0]) === String(userId)) {
                    // Update column E (index 5)
                    loginSheet.getRange(i+1, 5).setValue(notify);
                    return ContentService.createTextOutput(JSON.stringify({"success": true})).setMimeType(ContentService.MimeType.JSON);
                }
            }
        }
        throw new Error("User not found");
    }
    
    // ============================================
    // ORDERS: TRACK PURCHASES
    // ============================================
    else if (action === "add_order") {
       var ordersSheet = ss.getSheetByName("Orders");
       if (!ordersSheet) {
          ordersSheet = ss.insertSheet("Orders");
          ordersSheet.appendRow(["User ID", "Product IDs (Comma Separated)"]);
       }
       
       var userId = params.user_id;
       var productIds = params.product_ids || []; // Array of IDs
       if (!userId || productIds.length === 0) throw new Error("Missing user_id or product_ids");
       
       var data = ordersSheet.getDataRange().getValues();
       var rowIndex = -1;
       var existingProducts = "";
       
       for (var i = 1; i < data.length; i++) {
          if (String(data[i][0]) === String(userId)) {
              rowIndex = i + 1;
              existingProducts = String(data[i][1]);
              break;
          }
       }
       
       var newProductsStr = productIds.join(",");
       if (rowIndex !== -1) {
           var finalStr = existingProducts ? (existingProducts + "," + newProductsStr) : newProductsStr;
           ordersSheet.getRange(rowIndex, 2).setValue(finalStr);
       } else {
           ordersSheet.appendRow([userId, newProductsStr]);
       }
       
       return ContentService.createTextOutput(JSON.stringify({"success": true})).setMimeType(ContentService.MimeType.JSON);
    }
    
    // ============================================
    // REVIEWS & INCREMENTAL METRICS
    // ============================================
    else if (action === "add_review") {
      var reviewSheet = ss.getSheetByName("Reviews");
      if (!reviewSheet) {
        reviewSheet = ss.insertSheet("Reviews");
        reviewSheet.appendRow(["Product ID", "Name", "Rating", "Comment", "Date"]);
      }
      
      var pId = String(params.product_id || "");
      var name = String(params.name || "Anonymous").substring(0, 50);
      var rating = parseInt(params.rating) || 5;
      var comment = String(params.comment || "").substring(0, 500);
      var date = new Date().toISOString();
      
      reviewSheet.appendRow([pId, name, rating, comment, date]);
      
      var allReviews = reviewSheet.getDataRange().getValues();
      var totalStars = 0;
      var count = 0;
      for (var k = 1; k < allReviews.length; k++) {
         if (String(allReviews[k][0]) === String(pId)) {
             totalStars += parseInt(allReviews[k][2]) || 0;
             count++;
         }
      }
      var newAverage = count > 0 ? (totalStars / count).toFixed(1) : rating;
      
      var productSheet = ss.getSheets()[0];
      var prodData = productSheet.getDataRange().getValues();
      var prodHeaders = prodData[0];
      var idCol = prodHeaders.indexOf("Product ID");
      var ratingCol = prodHeaders.indexOf("Rating");
      
      if (idCol !== -1 && ratingCol !== -1) {
          for (var r = 1; r < prodData.length; r++) {
             if (String(prodData[r][idCol]) === String(pId)) {
                 productSheet.getRange(r + 1, ratingCol + 1).setValue(newAverage);
                 break;
             }
          }
      }
      return ContentService.createTextOutput(JSON.stringify({"success": true})).setMimeType(ContentService.MimeType.JSON);
    } 
    else if (action === "checkout_success") {
      var targetId = params.product_id;
      if (!targetId) throw new Error("No product_id provided");
      
      var productSheet = ss.getSheets()[0];
      var data = productSheet.getDataRange().getValues();
      var headers = data[0];
      var idCol = headers.indexOf("Product ID");
      var popCol = headers.indexOf("Popular");
      
      if (idCol === -1) throw new Error("Product ID column missing.");
      if (popCol === -1) {
        popCol = headers.length; 
        productSheet.getRange(1, popCol + 1).setValue("Popular");
      }
      
      var rowFound = -1;
      for (var i = 1; i < data.length; i++) {
        if (String(data[i][idCol]) === String(targetId)) {
          rowFound = i + 1;
          break;
        }
      }
      
      if (rowFound !== -1) {
        var cell = productSheet.getRange(rowFound, popCol + 1);
        var currentVal = parseInt(cell.getValue()) || 0;
        cell.setValue(currentVal + 1); 
        return ContentService.createTextOutput(JSON.stringify({"success": true, "new_value": currentVal + 1})).setMimeType(ContentService.MimeType.JSON);
      } else {
        throw new Error("Target Template Product not found in sheet.");
      }
    }
    
    throw new Error("Invalid Action Type: " + action);
    
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({"error": err.toString()})).setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}
