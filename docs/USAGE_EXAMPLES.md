# 📖 Usage Examples

## Basic Usage Patterns

### 1. Excel File Extraction
```bash
# Extract all sheets from Excel file
python extractor.py input/financial_data.xlsx output/excel_data.csv output/excel_data.db
```

### 2. PDF Table Extraction
```bash
# Extract tables from PDF (works best with structured PDFs)
python extractor.py input/report.pdf output/tables.csv output/tables.db
```

### 3. Hindi Document Processing
```bash
# Process Hindi government documents, voter lists, certificates
python extractor.py input/voter_list.pdf output/hindi_data.csv output/hindi_data.db --lang=hin+eng
```

### 4. Batch Processing Example
```bash
# Process multiple files
for file in input/*.pdf; do
    basename=$(basename "$file" .pdf)
    python extractor.py "$file" "output/${basename}.csv" "output/${basename}.db" --lang=hin+eng
done
```

## Advanced Examples

### Mixed Language Documents
```bash
# For documents with Hindi and English content
python extractor.py input/mixed_document.pdf output/mixed_data.csv output/mixed_data.db --lang=hin+eng
```

### Large File Processing
```bash
# For large files, monitor progress
python extractor.py input/large_document.pdf output/large_data.csv output/large_data.db --lang=auto
```

## Output Structure

### CSV Output
```csv
text
विधानसभा निर्वाचन क्षेत्र मतदाता सूची
मतदाता का नाम,आयु,पहचान पत्र
राम कुमार,45,ABC123456
```

### Database Schema
```sql
-- For text extraction
CREATE TABLE extracted_text (
    text TEXT
);

-- For structured data (Excel, PDF tables)
CREATE TABLE extracted_data (
    column1 TEXT,
    column2 TEXT,
    ...
);
```

## File Organization Tips

1. **Input Files**: Place all source documents in `input/` folder
2. **Output Files**: All generated files go to `output/` folder  
3. **Naming Convention**: Use descriptive names like `voter_list_2024.csv`
4. **Language Suffix**: Add language codes for clarity: `doc_hindi.csv`