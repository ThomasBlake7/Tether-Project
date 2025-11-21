#!/bin/bash
# Example usage of csv_diff.py

echo "CSV Diff Tool - Example Usage"
echo "=============================="
echo ""

# Create sample CSV files for demonstration
cat > /tmp/sample1.csv << 'EOF'
IBAN,Name,Amount,Date
DE89370400440532013000,John Doe,100.00,2025-01-01
FR1420041010050500013M02606,Jane Smith,200.00,2025-01-02
GB29NWBK60161331926819,Bob Johnson,300.00,2025-01-03
IT60X0542811101000000123456,Alice Brown,150.00,2025-01-04
ES9121000418450200051332,Charlie Wilson,250.00,2025-01-05
EOF

cat > /tmp/sample2.csv << 'EOF'
IBAN,Name,Amount,Date
FR1420041010050500013M02606,Jane Smith,200.00,2025-01-02
IT60X0542811101000000123456,Alice Brown,150.00,2025-01-04
NL91ABNA0417164300,David Lee,400.00,2025-01-06
EOF

echo "Created sample CSV files:"
echo "  /tmp/sample1.csv (5 rows)"
echo "  /tmp/sample2.csv (3 rows)"
echo ""

# Example 1: Find rows in sample1 that don't exist in sample2
echo "Example 1: Find unique rows in sample1.csv"
echo "-------------------------------------------"
python3 .tools/csv_diff.py /tmp/sample1.csv /tmp/sample2.csv /tmp/unique.csv
echo ""

# Example 2: Compare by IBAN only
echo "Example 2: Compare by IBAN column only"
echo "---------------------------------------"
python3 .tools/csv_diff.py /tmp/sample1.csv /tmp/sample2.csv /tmp/unique_iban.csv --key IBAN
echo ""

echo "Output files created:"
echo "  /tmp/unique.csv"
echo "  /tmp/unique_iban.csv"
echo ""
echo "You can view them with: cat /tmp/unique.csv"



