#!/usr/bin/env python3
"""
CSV Difference Tool
===================
Compares two CSV files and creates a new CSV with only the rows that are unique 
(don't exist in both files).

Usage:
    python csv_diff.py file1.csv file2.csv output.csv [--key COLUMN]
    
Examples:
    # Compare all columns
    python csv_diff.py data1.csv data2.csv unique.csv
    
    # Compare based on specific key column (e.g., IBAN)
    python csv_diff.py data1.csv data2.csv unique.csv --key IBAN
    
    # Compare based on multiple key columns
    python csv_diff.py data1.csv data2.csv unique.csv --key IBAN,Email
"""

import csv
import sys
import argparse
from pathlib import Path
from typing import Set, List, Tuple


def read_csv_rows(filepath: str, key_columns: List[str] = None, delimiter: str = None) -> Tuple[List[dict], Set[str], str, List[str]]:
    """
    Read CSV file and return rows, row signatures, delimiter, and headers.
    
    Args:
        filepath: Path to CSV file
        key_columns: List of column names to use as unique key. If None, uses all columns.
        delimiter: CSV delimiter. If None, auto-detects.
    
    Returns:
        Tuple of (rows, signatures, delimiter, headers)
    """
    # Auto-detect delimiter if not provided
    if delimiter is None:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            sample = f.read(4096)
            sniffer = csv.Sniffer()
            try:
                delimiter = sniffer.sniff(sample).delimiter
            except:
                delimiter = ','  # Default to comma
    
    rows = []
    signatures = set()
    headers = []
    
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        headers = reader.fieldnames or []
        
        # Validate key columns if provided
        if key_columns:
            missing = [col for col in key_columns if col not in headers]
            if missing:
                print(f"⚠️  Warning: Key columns {missing} not found in {filepath}")
                print(f"   Available columns: {headers}")
        
        for row in reader:
            rows.append(row)
            
            # Create signature for comparison
            if key_columns:
                # Use only specified key columns (case-insensitive match)
                sig_parts = []
                for key_col in key_columns:
                    # Try exact match first, then case-insensitive
                    value = row.get(key_col)
                    if value is None:
                        # Try case-insensitive match
                        for header in headers:
                            if header.lower() == key_col.lower():
                                value = row.get(header, '')
                                break
                    sig_parts.append(str(value or '').strip().upper())
                signature = '|||'.join(sig_parts)
            else:
                # Use all columns
                signature = '|||'.join(str(v or '').strip().upper() for v in row.values())
            
            signatures.add(signature)
    
    return rows, signatures, delimiter, headers


def write_csv(filepath: str, rows: List[dict], headers: List[str], delimiter: str = ','):
    """Write rows to CSV file."""
    with open(filepath, 'w', encoding='utf-8', newline='') as f:
        if not rows:
            # Write headers only
            writer = csv.DictWriter(f, fieldnames=headers, delimiter=delimiter)
            writer.writeheader()
        else:
            writer = csv.DictWriter(f, fieldnames=headers, delimiter=delimiter)
            writer.writeheader()
            writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(
        description='Compare two CSV files and output only unique rows (rows that don\'t exist in both files)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Keep rows from file1.csv that don't exist in file2.csv
  python csv_diff.py file1.csv file2.csv output.csv
  
  # Compare based on IBAN column only
  python csv_diff.py file1.csv file2.csv output.csv --key IBAN
  
  # Compare based on multiple columns
  python csv_diff.py file1.csv file2.csv output.csv --key "IBAN,Email"
  
  # Specify custom delimiter
  python csv_diff.py file1.csv file2.csv output.csv --delimiter ";"
        """
    )
    
    parser.add_argument('file1', help='First CSV file (base file)')
    parser.add_argument('file2', help='Second CSV file (comparison file)')
    parser.add_argument('output', help='Output CSV file for unique rows')
    parser.add_argument(
        '--key',
        help='Comma-separated column name(s) to use as unique key. If not specified, compares all columns.',
        default=None
    )
    parser.add_argument(
        '--delimiter',
        help='CSV delimiter (auto-detected if not specified)',
        default=None
    )
    parser.add_argument(
        '--mode',
        choices=['unique', 'file1-only', 'file2-only'],
        default='file1-only',
        help='Output mode: "unique" (rows unique to either file), "file1-only" (rows only in file1), "file2-only" (rows only in file2). Default: file1-only'
    )
    
    args = parser.parse_args()
    
    # Validate files exist
    if not Path(args.file1).exists():
        print(f"❌ Error: File not found: {args.file1}")
        sys.exit(1)
    
    if not Path(args.file2).exists():
        print(f"❌ Error: File not found: {args.file2}")
        sys.exit(1)
    
    # Parse key columns
    key_columns = [k.strip() for k in args.key.split(',')] if args.key else None
    
    print(f"📊 Reading {args.file1}...")
    rows1, sigs1, delim1, headers1 = read_csv_rows(args.file1, key_columns, args.delimiter)
    print(f"   Found {len(rows1)} rows")
    
    print(f"📊 Reading {args.file2}...")
    rows2, sigs2, delim2, headers2 = read_csv_rows(args.file2, key_columns, args.delimiter)
    print(f"   Found {len(rows2)} rows")
    
    # Find unique rows based on mode
    if args.mode == 'file1-only':
        print(f"\n🔍 Finding rows in {args.file1} that don't exist in {args.file2}...")
        unique_rows = [row for i, row in enumerate(rows1) 
                       if list(sigs1)[list(sigs1).index(list(sigs1)[i])] not in sigs2]
        output_headers = headers1
        output_delimiter = delim1
        
        # Better approach - rebuild signatures for each row
        unique_rows = []
        for row in rows1:
            if key_columns:
                sig_parts = []
                for key_col in key_columns:
                    value = row.get(key_col)
                    if value is None:
                        for header in headers1:
                            if header.lower() == key_col.lower():
                                value = row.get(header, '')
                                break
                    sig_parts.append(str(value or '').strip().upper())
                signature = '|||'.join(sig_parts)
            else:
                signature = '|||'.join(str(v or '').strip().upper() for v in row.values())
            
            if signature not in sigs2:
                unique_rows.append(row)
    
    elif args.mode == 'file2-only':
        print(f"\n🔍 Finding rows in {args.file2} that don't exist in {args.file1}...")
        unique_rows = []
        for row in rows2:
            if key_columns:
                sig_parts = []
                for key_col in key_columns:
                    value = row.get(key_col)
                    if value is None:
                        for header in headers2:
                            if header.lower() == key_col.lower():
                                value = row.get(header, '')
                                break
                    sig_parts.append(str(value or '').strip().upper())
                signature = '|||'.join(sig_parts)
            else:
                signature = '|||'.join(str(v or '').strip().upper() for v in row.values())
            
            if signature not in sigs1:
                unique_rows.append(row)
        output_headers = headers2
        output_delimiter = delim2
    
    else:  # unique mode
        print(f"\n🔍 Finding rows unique to either file...")
        unique_rows = []
        
        # Rows unique to file1
        for row in rows1:
            if key_columns:
                sig_parts = []
                for key_col in key_columns:
                    value = row.get(key_col)
                    if value is None:
                        for header in headers1:
                            if header.lower() == key_col.lower():
                                value = row.get(header, '')
                                break
                    sig_parts.append(str(value or '').strip().upper())
                signature = '|||'.join(sig_parts)
            else:
                signature = '|||'.join(str(v or '').strip().upper() for v in row.values())
            
            if signature not in sigs2:
                unique_rows.append(row)
        
        # Rows unique to file2
        for row in rows2:
            if key_columns:
                sig_parts = []
                for key_col in key_columns:
                    value = row.get(key_col)
                    if value is None:
                        for header in headers2:
                            if header.lower() == key_col.lower():
                                value = row.get(header, '')
                                break
                    sig_parts.append(str(value or '').strip().upper())
                signature = '|||'.join(sig_parts)
            else:
                signature = '|||'.join(str(v or '').strip().upper() for v in row.values())
            
            if signature not in sigs1:
                unique_rows.append(row)
        
        output_headers = headers1  # Use headers from first file
        output_delimiter = delim1
    
    # Calculate overlap
    common_count = len(rows1) + len(rows2) - len(unique_rows) if args.mode == 'unique' else len(sigs1 & sigs2)
    
    print(f"\n📈 Results:")
    print(f"   File 1: {len(rows1)} rows")
    print(f"   File 2: {len(rows2)} rows")
    print(f"   Common: {common_count} rows")
    print(f"   Unique: {len(unique_rows)} rows")
    
    if key_columns:
        print(f"   Key columns: {', '.join(key_columns)}")
    
    # Write output
    print(f"\n💾 Writing to {args.output}...")
    write_csv(args.output, unique_rows, output_headers, output_delimiter)
    print(f"✅ Done! Wrote {len(unique_rows)} unique rows to {args.output}")


if __name__ == '__main__':
    main()



