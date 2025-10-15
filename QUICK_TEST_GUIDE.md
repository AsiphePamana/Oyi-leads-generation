# 🧪 Quick Test Guide - Import/Export Features

## 🚀 Start Servers

### Terminal 1: Backend
```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2: Frontend
```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation/frontend
npm run dev
```

---

## 📥 Test Import Functionality

### 1. Create Sample CSV File

Create a file named `test_leads.csv`:

```csv
first_name,last_name,email,phone,company,job_title,website,linkedin_profile,notes
John,Doe,john.doe@example.com,+1234567890,Example Corp,Marketing Manager,https://example.com,https://linkedin.com/in/johndoe,Interested in our product
Jane,Smith,jane.smith@company.com,+0987654321,Another Company,CEO,https://company.com,https://linkedin.com/in/janesmith,Met at conference
Bob,Johnson,bob.j@techcorp.com,+1122334455,Tech Corp,CTO,https://techcorp.com,https://linkedin.com/in/bobjohnson,Follow up next week
Alice,Williams,alice.w@startup.io,+9988776655,Startup Inc,Product Manager,https://startup.io,https://linkedin.com/in/alicew,Very interested
Charlie,Brown,charlie@business.com,+5544332211,Business Ltd,Sales Director,https://business.com,https://linkedin.com/in/charlieb,Needs pricing info
```

### 2. Test Import Flow

1. **Login** to http://localhost:3000
   - Email: `admin@sics.coza`
   - Password: `TestPassword123`

2. **Navigate to Leads page**
   - Click "Leads" in sidebar

3. **Click "Import" button**
   - Import modal should open

4. **Upload the CSV file**
   - Drag & drop OR click "Browse Files"
   - Select `test_leads.csv`

5. **Click "Upload & Parse"**
   - Should show parsing progress
   - Should display import summary:
     - Total Records: 5
     - Valid Records: 5
     - Invalid Records: 0

6. **Review Preview**
   - Should show first 5 records in table
   - Check field mapping is correct

7. **Click "Import 5 Leads"**
   - Should show importing progress
   - Progress bar should update
   - Should complete successfully

8. **Verify Import**
   - Modal should show "Import Complete!"
   - Should show "Successfully imported 5 leads"
   - Click "Close"
   - Leads should appear in the table

---

## 📤 Test Export Functionality

### 1. Export to CSV

1. **On Leads page**, hover over "Export" button
2. **Click "Export as CSV"**
3. **File should download** automatically
   - Filename: `leads_export_YYYY-MM-DD.csv`
4. **Open the file** in Excel/spreadsheet app
5. **Verify:**
   - All columns present
   - Data matches what's in the app
   - Special characters display correctly

### 2. Export to Excel

1. **Hover over "Export" button**
2. **Click "Export as Excel"**
3. **File should download** automatically
   - Filename: `leads_export_YYYY-MM-DD.xlsx`
4. **Open in Excel**
5. **Verify:**
   - Formatted as Excel file
   - Columns auto-sized
   - Data intact

### 3. Export with Filters

1. **Apply filters:**
   - Search: "john"
   - Status: "New"
   - Priority: "Medium"

2. **Export to CSV**
3. **Verify:**
   - Only filtered leads exported
   - File contains subset of data

---

## 🧪 Test Edge Cases

### Import Edge Cases

#### Test 1: Invalid Email
Create `invalid_email.csv`:
```csv
first_name,last_name,email,phone,company
Test,User,not-an-email,123456,Test Co
```

**Expected:**
- Should show 1 invalid record
- Error: "Invalid email format"
- Should not import this record

#### Test 2: Missing Required Fields
Create `missing_fields.csv`:
```csv
first_name,last_name,email
John,,john@test.com
,Doe,doe@test.com
```

**Expected:**
- Should show 2 invalid records
- Errors: "Last name is required", "First name is required"

#### Test 3: Duplicate Email
1. Import a lead with email `duplicate@test.com`
2. Try importing same email again with "Skip duplicates" enabled

**Expected:**
- Should skip duplicate
- Should show in failed count
- Error: "Duplicate email"

#### Test 4: Large File
Create CSV with 100+ records

**Expected:**
- Should parse successfully
- Should show progress during import
- All records imported

#### Test 5: Excel File
Create `test_leads.xlsx` in Excel with same data

**Expected:**
- Should parse successfully
- Should import all records

#### Test 6: Unsupported File
Try uploading a `.txt` or `.doc` file

**Expected:**
- Should show error
- "Invalid file type" message

#### Test 7: File Too Large
Try uploading file > 10MB

**Expected:**
- Should show error
- "File size too large" message

---

## 📊 Verify Data Integrity

### After Import:

1. **Check Database:**
```bash
# In backend directory
python
>>> from app.core.database import get_db
>>> from app.models.lead import Lead
>>> db = next(get_db())
>>> leads = db.query(Lead).all()
>>> for lead in leads:
...     print(f"{lead.first_name} {lead.last_name} - {lead.email}")
```

2. **Check via API:**
```bash
# Get access token first
TOKEN="your_jwt_token"

# List all leads
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/leads/?organization_id=1
```

3. **Check in Frontend:**
   - All imported leads visible in table
   - Data matches CSV
   - Filters work correctly

---

## 🎯 Success Criteria

### Import ✅
- [ ] CSV files upload successfully
- [ ] Excel files upload successfully
- [ ] PDF files upload successfully (if applicable)
- [ ] Field mapping works automatically
- [ ] Invalid records detected and shown
- [ ] Duplicate detection works
- [ ] Progress tracking works
- [ ] Import completes successfully
- [ ] Leads appear in database
- [ ] Leads visible in frontend

### Export ✅
- [ ] CSV export downloads
- [ ] Excel export downloads
- [ ] Exported data matches database
- [ ] Filters apply to export
- [ ] Special characters preserved
- [ ] File opens correctly
- [ ] All columns present
- [ ] Timestamps formatted correctly

---

## 🐛 Common Issues & Solutions

### Issue: "Organization not loaded"
**Solution:** Refresh the page, ensure you're logged in

### Issue: Import modal doesn't open
**Solution:** Check browser console for errors, verify organizationId is set

### Issue: File upload fails
**Solution:** 
- Check file size < 10MB
- Verify file format (CSV, Excel, PDF)
- Check backend logs for errors

### Issue: Export doesn't download
**Solution:**
- Check browser download settings
- Verify backend is running
- Check network tab for errors
- Ensure organizationId is set

### Issue: "Failed to parse file"
**Solution:**
- Verify CSV format (comma-separated)
- Check for special characters
- Ensure UTF-8 encoding
- Try opening in text editor to check format

---

## 📝 Test Results Template

```
Date: ___________
Tester: ___________

IMPORT TESTS:
[ ] CSV upload - Valid data
[ ] CSV upload - Invalid data
[ ] Excel upload (.xlsx)
[ ] Excel upload (.xls)
[ ] PDF upload (if applicable)
[ ] Duplicate detection
[ ] Large file (100+ records)
[ ] Field mapping
[ ] Progress tracking
[ ] Error handling

EXPORT TESTS:
[ ] CSV export - All leads
[ ] CSV export - Filtered
[ ] Excel export - All leads
[ ] Excel export - Filtered
[ ] Data integrity
[ ] Special characters
[ ] File format

EDGE CASES:
[ ] Invalid email format
[ ] Missing required fields
[ ] Duplicate emails
[ ] Unsupported file type
[ ] File too large
[ ] Empty file
[ ] Malformed CSV

NOTES:
_________________________________
_________________________________
_________________________________
```

---

## 🎉 Next Steps After Testing

If all tests pass:
1. ✅ Mark Day 12 as complete
2. 🎯 Move to Day 13: Lead Detail & Analytics
3. 📊 Or continue with Day 19: Email Tracking
4. 🤖 Or jump to Day 22: AI Integration

If issues found:
1. 🐛 Document bugs
2. 🔧 Fix issues
3. 🧪 Re-test
4. ✅ Mark complete when stable

---

**Happy Testing! 🚀**
