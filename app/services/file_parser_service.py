import pandas as pd
from pypdf import PdfReader  # PyPDF2 was renamed to pypdf in v3+
import pdfplumber
import chardet
import re
from typing import List, Dict, Any, Optional, Tuple
from io import BytesIO, StringIO
from fastapi import HTTPException, UploadFile
import logging

logger = logging.getLogger(__name__)

class FileParserService:
    """Service for parsing different file formats (CSV, Excel, PDF) to extract lead data"""
    
    # Standard field mappings for lead data
    FIELD_MAPPINGS = {
        'first_name': ['first_name', 'firstname', 'first', 'fname', 'given_name'],
        'last_name': ['last_name', 'lastname', 'last', 'lname', 'surname', 'family_name'],
        'email': ['email', 'email_address', 'e_mail', 'mail'],
        'phone': ['phone', 'phone_number', 'telephone', 'tel', 'mobile', 'cell'],
        'company': ['company', 'organization', 'org', 'business', 'employer'],
        'job_title': ['job_title', 'title', 'position', 'role', 'designation'],
        'website': ['website', 'web', 'url', 'site', 'homepage'],
        'linkedin_profile': ['linkedin', 'linkedin_profile', 'linkedin_url'],
        'notes': ['notes', 'comments', 'description', 'remarks'],
        'estimated_value': ['estimated_value', 'value', 'deal_value', 'potential_value', 'revenue'],
        'lead_score': ['lead_score', 'score', 'rating', 'priority_score'],
        'status': ['status', 'lead_status', 'stage'],
        'priority': ['priority', 'importance', 'urgency'],
        'source': ['source', 'lead_source', 'origin', 'channel'],
        'tags': ['tags', 'labels', 'categories']
    }
    
    @staticmethod
    def detect_encoding(file_content: bytes) -> str:
        """Detect file encoding using chardet"""
        try:
            result = chardet.detect(file_content)
            return result.get('encoding', 'utf-8') or 'utf-8'
        except Exception:
            return 'utf-8'
    
    @staticmethod
    def parse_csv_file(file: UploadFile) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Parse CSV file and return structured data"""
        try:
            # Read file content
            content = file.file.read()
            file.file.seek(0)  # Reset file pointer
            
            # Detect encoding
            encoding = FileParserService.detect_encoding(content)
            
            # Try different delimiters
            delimiters = [',', ';', '\t', '|']
            df = None
            
            for delimiter in delimiters:
                try:
                    df = pd.read_csv(
                        BytesIO(content), 
                        encoding=encoding, 
                        delimiter=delimiter,
                        skipinitialspace=True,
                        na_values=['', 'NULL', 'null', 'N/A', 'n/a', 'None']
                    )
                    
                    # Check if we have reasonable number of columns
                    if len(df.columns) > 1:
                        break
                except Exception:
                    continue
            
            if df is None or df.empty:
                raise HTTPException(status_code=400, detail="Could not parse CSV file or file is empty")
            
            # Clean column names
            df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
            
            # Convert to list of dictionaries
            records = df.fillna('').to_dict('records')
            
            # Get column names for mapping
            columns = list(df.columns)
            
            return records, columns
            
        except Exception as e:
            logger.error(f"Error parsing CSV file: {e}")
            raise HTTPException(status_code=400, detail=f"Error parsing CSV file: {str(e)}")
    
    @staticmethod
    def parse_excel_file(file: UploadFile) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Parse Excel file (.xlsx, .xls) and return structured data"""
        try:
            # Read file content
            content = file.file.read()
            file.file.seek(0)  # Reset file pointer
            
            # Determine Excel engine based on file extension
            filename = file.filename.lower()
            if filename.endswith('.xlsx'):
                engine = 'openpyxl'
            elif filename.endswith('.xls'):
                engine = 'xlrd'
            else:
                # Try both engines
                engine = 'openpyxl'
            
            try:
                # Read Excel file
                df = pd.read_excel(
                    BytesIO(content),
                    engine=engine,
                    na_values=['', 'NULL', 'null', 'N/A', 'n/a', 'None']
                )
            except Exception:
                # Try alternative engine
                engine = 'xlrd' if engine == 'openpyxl' else 'openpyxl'
                df = pd.read_excel(
                    BytesIO(content),
                    engine=engine,
                    na_values=['', 'NULL', 'null', 'N/A', 'n/a', 'None']
                )
            
            if df.empty:
                raise HTTPException(status_code=400, detail="Excel file is empty")
            
            # Clean column names
            df.columns = df.columns.astype(str).str.strip().str.lower().str.replace(' ', '_')
            
            # Convert to list of dictionaries
            records = df.fillna('').to_dict('records')
            
            # Get column names for mapping
            columns = list(df.columns)
            
            return records, columns
            
        except Exception as e:
            logger.error(f"Error parsing Excel file: {e}")
            raise HTTPException(status_code=400, detail=f"Error parsing Excel file: {str(e)}")
    
    @staticmethod
    def parse_pdf_file(file: UploadFile) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Parse PDF file and extract structured data"""
        try:
            # Read file content
            content = file.file.read()
            file.file.seek(0)  # Reset file pointer
            
            # Extract text using pdfplumber (more accurate for tables)
            text_content = ""
            tables = []
            
            with pdfplumber.open(BytesIO(content)) as pdf:
                for page in pdf.pages:
                    # Extract text
                    page_text = page.extract_text()
                    if page_text:
                        text_content += page_text + "\n"
                    
                    # Extract tables
                    page_tables = page.extract_tables()
                    if page_tables:
                        tables.extend(page_tables)
            
            # If we found tables, use them
            if tables:
                return FileParserService._parse_pdf_tables(tables)
            
            # If no tables, try to parse structured text
            if text_content.strip():
                return FileParserService._parse_pdf_text(text_content)
            
            # Fallback to pypdf if pdfplumber fails
            return FileParserService._parse_pdf_fallback(content)
            
        except Exception as e:
            logger.error(f"Error parsing PDF file: {e}")
            raise HTTPException(status_code=400, detail=f"Error parsing PDF file: {str(e)}")
    
    @staticmethod
    def _parse_pdf_tables(tables: List[List[List[str]]]) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Parse tables extracted from PDF"""
        all_records = []
        columns = []
        
        for table in tables:
            if not table or len(table) < 2:
                continue
            
            # First row as headers
            headers = [str(cell).strip().lower().replace(' ', '_') for cell in table[0] if cell]
            
            if not headers:
                continue
            
            # Store columns from first table
            if not columns:
                columns = headers
            
            # Process data rows
            for row in table[1:]:
                if not any(cell for cell in row if cell):  # Skip empty rows
                    continue
                
                record = {}
                for i, cell in enumerate(row):
                    if i < len(headers):
                        record[headers[i]] = str(cell).strip() if cell else ''
                
                if any(record.values()):  # Only add if record has data
                    all_records.append(record)
        
        if not all_records:
            raise HTTPException(status_code=400, detail="No structured data found in PDF tables")
        
        return all_records, columns
    
    @staticmethod
    def _parse_pdf_text(text_content: str) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Parse structured text from PDF"""
        lines = text_content.strip().split('\n')
        records = []
        
        # Try to detect patterns for contact information
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        phone_pattern = r'[\+]?[1-9][\d\s\-\(\)]{7,15}'
        
        current_record = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_record:
                    records.append(current_record)
                    current_record = {}
                continue
            
            # Extract email
            emails = re.findall(email_pattern, line)
            if emails:
                current_record['email'] = emails[0]
            
            # Extract phone
            phones = re.findall(phone_pattern, line)
            if phones:
                current_record['phone'] = phones[0]
            
            # Try to identify name patterns
            if not current_record.get('first_name') and len(line.split()) >= 2:
                words = line.split()
                if not any(char.isdigit() for char in line) and '@' not in line:
                    current_record['first_name'] = words[0]
                    current_record['last_name'] = ' '.join(words[1:])
            
            # Store as notes if we can't categorize
            if 'notes' not in current_record:
                current_record['notes'] = line
            else:
                current_record['notes'] += ' ' + line
        
        # Add final record
        if current_record:
            records.append(current_record)
        
        if not records:
            raise HTTPException(status_code=400, detail="No contact information found in PDF")
        
        # Determine columns from all records
        columns = set()
        for record in records:
            columns.update(record.keys())
        
        return records, list(columns)
    
    @staticmethod
    def _parse_pdf_fallback(content: bytes) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Fallback PDF parsing using pypdf"""
        try:
            pdf_reader = PdfReader(BytesIO(content))
            text_content = ""
            
            for page in pdf_reader.pages:
                text_content += page.extract_text() + "\n"
            
            if not text_content.strip():
                raise HTTPException(status_code=400, detail="Could not extract text from PDF")
            
            return FileParserService._parse_pdf_text(text_content)
            
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Could not parse PDF: {str(e)}")
    
    @staticmethod
    def map_fields(records: List[Dict[str, Any]], columns: List[str]) -> Tuple[List[Dict[str, Any]], Dict[str, str]]:
        """Map file columns to lead model fields"""
        field_mapping = {}
        
        # Auto-map fields based on common names
        for lead_field, possible_names in FileParserService.FIELD_MAPPINGS.items():
            for col in columns:
                col_clean = col.lower().strip()
                if col_clean in possible_names:
                    field_mapping[col] = lead_field
                    break
        
        # Map records using the field mapping
        mapped_records = []
        for record in records:
            mapped_record = {}
            
            for original_field, value in record.items():
                lead_field = field_mapping.get(original_field, original_field)
                
                # Clean and validate the value
                if isinstance(value, str):
                    value = value.strip()
                
                # Skip empty values
                if value and str(value).lower() not in ['', 'nan', 'none', 'null']:
                    mapped_record[lead_field] = value
            
            if mapped_record:  # Only add if record has data
                mapped_records.append(mapped_record)
        
        return mapped_records, field_mapping
    
    @staticmethod
    def validate_lead_data(record: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate a single lead record"""
        errors = []
        
        # Required fields
        if not record.get('first_name'):
            errors.append("First name is required")
        
        if not record.get('last_name'):
            errors.append("Last name is required")
        
        if not record.get('email'):
            errors.append("Email is required")
        else:
            # Validate email format
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, record['email']):
                errors.append("Invalid email format")
        
        # Validate phone if provided
        if record.get('phone'):
            phone = str(record['phone']).strip()
            # Remove common phone formatting
            phone_clean = re.sub(r'[\s\-\(\)\+]', '', phone)
            if not phone_clean.isdigit() or len(phone_clean) < 7:
                errors.append("Invalid phone number format")
        
        # Validate estimated_value if provided
        if record.get('estimated_value'):
            try:
                float(record['estimated_value'])
            except (ValueError, TypeError):
                errors.append("Invalid estimated value - must be a number")
        
        # Validate lead_score if provided
        if record.get('lead_score'):
            try:
                score = int(record['lead_score'])
                if score < 0 or score > 100:
                    errors.append("Lead score must be between 0 and 100")
            except (ValueError, TypeError):
                errors.append("Invalid lead score - must be a number")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def parse_file(file: UploadFile) -> Dict[str, Any]:
        """Main method to parse any supported file format"""
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        filename = file.filename.lower()
        
        try:
            # Determine file type and parse accordingly
            if filename.endswith('.csv'):
                records, columns = FileParserService.parse_csv_file(file)
                file_type = 'CSV'
            elif filename.endswith(('.xlsx', '.xls')):
                records, columns = FileParserService.parse_excel_file(file)
                file_type = 'Excel'
            elif filename.endswith('.pdf'):
                records, columns = FileParserService.parse_pdf_file(file)
                file_type = 'PDF'
            else:
                raise HTTPException(
                    status_code=400, 
                    detail="Unsupported file format. Please upload CSV, Excel (.xlsx/.xls), or PDF files."
                )
            
            # Map fields to lead model
            mapped_records, field_mapping = FileParserService.map_fields(records, columns)
            
            # Validate records
            valid_records = []
            invalid_records = []
            
            for i, record in enumerate(mapped_records):
                is_valid, errors = FileParserService.validate_lead_data(record)
                
                if is_valid:
                    valid_records.append(record)
                else:
                    invalid_records.append({
                        'row': i + 1,
                        'data': record,
                        'errors': errors
                    })
            
            return {
                'file_type': file_type,
                'filename': file.filename,
                'total_records': len(records),
                'valid_records': valid_records,
                'invalid_records': invalid_records,
                'field_mapping': field_mapping,
                'detected_columns': columns,
                'success': True
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error parsing file {file.filename}: {e}")
            raise HTTPException(status_code=500, detail=f"Unexpected error parsing file: {str(e)}")
