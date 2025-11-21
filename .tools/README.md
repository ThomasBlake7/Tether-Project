# CSV Tools

## csv_diff.py

A Python script that compares two CSV files and creates a new CSV with only unique rows (rows that don't exist in both files).

### Features

- **Auto-detects CSV delimiter** (comma, semicolon, tab, etc.)
- **Case-insensitive comparison** for data consistency
- **Flexible key columns** - compare based on specific columns or all columns
- **Three comparison modes**:
  - `file1-only`: Keep rows that only exist in file1 (default)
  - `file2-only`: Keep rows that only exist in file2
  - `unique`: Keep rows unique to either file
- **UTF-8 BOM handling** for Excel compatibility

### Usage

```bash
python .tools/csv_diff.py file1.csv file2.csv output.csv [OPTIONS]
```

### Options

- `--key COLUMN` - Column name(s) to use as unique key (comma-separated for multiple columns)
- `--delimiter CHAR` - CSV delimiter (auto-detected if not specified)
- `--mode MODE` - Comparison mode: `file1-only`, `file2-only`, or `unique` (default: `file1-only`)

### Examples

#### 1. Basic usage - Remove duplicates
Compare all columns and keep rows from file1 that don't exist in file2:

```bash
python .tools/csv_diff.py uploads/data1.csv uploads/data2.csv output/unique.csv
```

#### 2. Compare by IBAN only
Only compare the IBAN column (useful for finding unique customers):

```bash
python .tools/csv_diff.py uploads/all_customers.csv chargebacks.csv output/clean_customers.csv --key IBAN
```

#### 3. Compare by multiple columns
Compare based on both IBAN and Email:

```bash
python .tools/csv_diff.py file1.csv file2.csv output.csv --key "IBAN,Email"
```

#### 4. Find rows unique to either file
Get all rows that appear in only one of the files:

```bash
python .tools/csv_diff.py file1.csv file2.csv output.csv --mode unique
```

#### 5. Find what's new in file2
Get rows that exist in file2 but not in file1:

```bash
python .tools/csv_diff.py old_data.csv new_data.csv new_records.csv --mode file2-only
```

#### 6. Custom delimiter
For semicolon-separated files:

```bash
python .tools/csv_diff.py file1.csv file2.csv output.csv --delimiter ";"
```

### Common Use Cases

#### Remove chargebacks from upload CSV
If you have a CSV of chargebacked IBANs and want to remove them from your upload:

```bash
python .tools/csv_diff.py grandluck_upload.csv chargebacks.csv clean_upload.csv --key IBAN
```

#### Find duplicate transactions across multiple uploads
```bash
python .tools/csv_diff.py upload_part1.csv upload_part2.csv duplicates.csv --mode unique
```

#### Filter out already processed records
```bash
python .tools/csv_diff.py new_batch.csv processed_records.csv to_process.csv --key "IBAN,DueDate"
```

### Output

The script will show:
- Number of rows in each file
- Number of common (duplicate) rows
- Number of unique rows written to output
- Which key columns were used for comparison

Example output:
```
📊 Reading file1.csv...
   Found 2500 rows
📊 Reading file2.csv...
   Found 1333 rows

🔍 Finding rows in file1.csv that don't exist in file2.csv...

📈 Results:
   File 1: 2500 rows
   File 2: 1333 rows
   Common: 1200 rows
   Unique: 1300 rows
   Key columns: IBAN

💾 Writing to output.csv...
✅ Done! Wrote 1300 unique rows to output.csv
```

### Tips

1. **Column names are case-insensitive** - "IBAN", "iban", and "Iban" are all matched
2. **Whitespace is trimmed** - " 123 " and "123" are considered identical
3. **Empty values are handled** - null, empty string, and whitespace-only values are normalized
4. **Preserve original file** - The script never modifies your original files
5. **Excel-compatible** - Output files can be opened directly in Excel

### Troubleshooting

**"Key columns not found in file"**
- Check the exact column name in your CSV header
- Column names are case-insensitive, but spelling must match

**"No rows written"**
- All rows in file1 also exist in file2
- Try using a different key column or check your data

**"Wrong delimiter detected"**
- Use `--delimiter` option to specify manually
- Common values: `,` (comma), `;` (semicolon), `\t` (tab)



