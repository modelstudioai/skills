#!/usr/bin/env python3
"""Repair trailing empty XLSX columns without changing populated cell XML."""
import argparse
import hashlib
import json
import posixpath
import re
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from xml.etree import ElementTree as ET

MAIN = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
DOC_REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS = {'s': MAIN}


def column_number(label):
    number = 0
    for letter in label:
        number = number * 26 + ord(letter) - ord('A') + 1
    return number


def column_label(number):
    result = ''
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(ord('A') + remainder) + result
    return result


def coordinate(ref):
    match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', ref)
    if not match:
        raise ValueError(f'Invalid cell coordinate: {ref}')
    return column_number(match[1]), int(match[2])


def strings_from(archive):
    if 'xl/sharedStrings.xml' not in archive.namelist():
        return []
    root = ET.fromstring(archive.read('xl/sharedStrings.xml'))
    return [''.join(node.text or '' for node in item.findall('.//s:t', NS))
            for item in root.findall('s:si', NS)]


def list_sheets(source):
    """List real workbook sheets without relying on worksheet dimensions."""
    source = Path(source).resolve()
    if source.suffix.lower() != '.xlsx':
        raise ValueError('Only .xlsx is supported')
    with ZipFile(source) as archive:
        book = ET.fromstring(archive.read('xl/workbook.xml'))
        return {'input': str(source), 'sheets': [
            {'name': sheet.attrib['name'], 'state': sheet.attrib.get('state', 'visible')}
            for sheet in book.findall('s:sheets/s:sheet', NS)]}


def value_of(cell, shared):
    value = cell.find('s:v', NS)
    if cell.attrib.get('t') == 's':
        if value is None or value.text is None:
            return ''
        return shared[int(value.text)]
    if cell.attrib.get('t') == 'inlineStr':
        return ''.join(node.text or '' for node in cell.findall('.//s:t', NS))
    return '' if value is None or value.text is None else value.text


def populated(cell, shared):
    return cell.find('s:f', NS) is not None or value_of(cell, shared) != ''


def inspect_xml(xml, shared, header_row):
    root = ET.fromstring(xml)
    cells = root.findall('s:sheetData/s:row/s:c', NS)
    refs = [cell.attrib['r'] for cell in cells]
    if len(set(refs)) != len(refs):
        raise ValueError('Duplicate cell coordinates')
    meaningful = {cell.attrib['r']: cell for cell in cells if populated(cell, shared)}
    if not meaningful:
        raise ValueError('Worksheet has no populated cells')
    last_col = max(coordinate(ref)[0] for ref in meaningful)
    last_row = max(coordinate(ref)[1] for ref in meaningful)
    by_ref = {cell.attrib['r']: cell for cell in cells}
    headers = [value_of(by_ref.get(f'{column_label(col)}{header_row}', ET.Element('empty')), shared)
               for col in range(1, last_col + 1)]
    if any(not name.strip() for name in headers):
        raise ValueError('Blank or missing header inside the populated columns')
    if len({name.strip() for name in headers}) != len(headers):
        raise ValueError('Duplicate headers')
    if any(coordinate(ref)[1] < header_row for ref in meaningful):
        raise ValueError('Populated content before the selected header row')
    dimension = root.find('s:dimension', NS)
    records = len({coordinate(ref)[1] for ref in meaningful if coordinate(ref)[1] > header_row})
    return root, meaningful, headers, last_col, last_row, records, dimension


def cell_blocks(xml, prefix):
    name = re.escape(prefix + 'c')
    return re.findall(rf'<{name}\b[^>]*?(?:/>|>.*?</{name}\s*>)', xml, flags=re.S)


def block_ref(block):
    match = re.search(r'\br=["\']([^"\']+)["\']', block)
    if not match:
        raise ValueError('Cell without coordinate')
    return match[1]


def repair(source, output=None, sheet_name=None, header_row=1, expected_columns=None, expected_headers=None):
    source = Path(source).resolve()
    if source.suffix.lower() != '.xlsx':
        raise ValueError('Only .xlsx is supported')
    if output is not None:
        output = Path(output).resolve()
        if output == source or output.exists():
            raise ValueError('Output must be a new path distinct from the source')
    source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    with ZipFile(source) as archive:
        book = ET.fromstring(archive.read('xl/workbook.xml'))
        sheets = book.findall('s:sheets/s:sheet', NS)
        if sheet_name is None and len(sheets) != 1:
            raise ValueError('Specify --sheet for a workbook with multiple worksheets')
        selected = next((sheet for sheet in sheets if sheet_name is None or sheet.attrib['name'] == sheet_name), None)
        if selected is None:
            raise ValueError(f'Worksheet not found: {sheet_name}')
        relationships = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        relation = next(item for item in relationships if item.attrib['Id'] == selected.attrib[f'{{{DOC_REL}}}id'])
        if relation.attrib.get('TargetMode') == 'External':
            raise ValueError('External worksheet is unsupported')
        target = relation.attrib['Target']
        sheet_path = target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('xl', target))
        xml = archive.read(sheet_path).decode('utf-8-sig')
        shared = strings_from(archive)
        root, meaningful, headers, last_col, last_row, records, dimension = inspect_xml(xml, shared, header_row)
        unsupported = ('mergeCells', 'tableParts', 'drawing', 'legacyDrawing', 'hyperlinks',
                       'dataValidations', 'sheetProtection', 'pivotTableParts', 'oleObjects', 'extLst')
        if any(root.find(f's:{tag}', NS) is not None for tag in unsupported) or root.find('.//s:f', NS) is not None:
            raise ValueError('Complex worksheet features require a targeted spreadsheet editor')
        if expected_columns is not None and last_col != expected_columns:
            raise ValueError(f'Expected {expected_columns} populated columns, found {last_col}')
        if expected_headers is not None and headers != expected_headers:
            raise ValueError(f'Headers differ from expected fields: {headers}')
        prefix = re.search(r'<([\w]+:)?worksheet\b', xml).group(1) or ''
        before = {block_ref(block): block for block in cell_blocks(xml, prefix) if block_ref(block) in meaningful}
        if set(before) != set(meaningful):
            raise ValueError('Unable to verify every populated cell XML')
        column_defs = root.findall('s:cols/s:col', NS)
        original_stored_columns = max([coordinate(cell.attrib['r'])[0] for cell in root.findall('s:sheetData/s:row/s:c', NS)]
                                      + [int(item.attrib['max']) for item in column_defs])
        new_dimension = f'A1:{column_label(last_col)}{last_row}'
        removed_cells = 0
        cell_name = re.escape(prefix + 'c')

        def clean_cell(match):
            nonlocal removed_cells
            block = match[0]
            ref = block_ref(block)
            if coordinate(ref)[0] > last_col or coordinate(ref)[1] > last_row:
                if ref in meaningful:
                    raise ValueError('Refusing to remove populated data')
                removed_cells += 1
                return ''
            return block

        fixed = re.sub(rf'<{cell_name}\b[^>]*?(?:/>|>.*?</{cell_name}\s*>)', clean_cell, xml, flags=re.S)
        row_name = re.escape(prefix + 'row')

        def clean_row(match):
            block = match[0]
            row_match = re.search(r'\br=["\']([0-9]+)["\']', block)
            if row_match and int(row_match[1]) > last_row:
                return ''
            return re.sub(r'\s+spans=["\'][^"\']*["\']', f' spans="1:{last_col}"', block, count=1)

        fixed = re.sub(rf'<{row_name}\b[^>]*?(?:/>|>.*?</{row_name}\s*>)', clean_row, fixed, flags=re.S)
        col_name = re.escape(prefix + 'col')

        def clean_col(match):
            block = match[0]
            minimum = int(re.search(r'\bmin=["\']([0-9]+)["\']', block)[1])
            maximum = int(re.search(r'\bmax=["\']([0-9]+)["\']', block)[1])
            if minimum > last_col:
                return ''
            if maximum > last_col:
                return re.sub(r'\bmax=["\'][0-9]+["\']', f'max="{last_col}"', block, count=1)
            return block

        fixed = re.sub(rf'<{col_name}\b[^>]*?(?:/>|>.*?</{col_name}\s*>)', clean_col, fixed, flags=re.S)
        dimension_xml = f'<{prefix}dimension ref="{new_dimension}"/>'
        dimension_name = re.escape(prefix + 'dimension')
        if dimension is not None:
            fixed = re.sub(rf'<{dimension_name}\b[^>]*?(?:/>|>.*?</{dimension_name}\s*>)', dimension_xml, fixed, count=1, flags=re.S)
        else:
            anchor = next(f'<{prefix}{tag}' for tag in ('sheetViews', 'sheetFormatPr', 'cols', 'sheetData') if f'<{prefix}{tag}' in fixed)
            fixed = fixed.replace(anchor, dimension_xml + anchor, 1)
        repaired_root, repaired_cells, repaired_headers, repaired_col, repaired_row, repaired_records, repaired_dimension = inspect_xml(fixed, shared, header_row)
        after = {block_ref(block): block for block in cell_blocks(fixed, prefix) if block_ref(block) in repaired_cells}
        if before != after or headers != repaired_headers or records != repaired_records:
            raise ValueError('Populated cell content changed')
        if repaired_dimension.attrib['ref'] != new_dimension:
            raise ValueError('Dimension verification failed')
        if any(coordinate(cell.attrib['r'])[0] > last_col for cell in repaired_root.findall('s:sheetData/s:row/s:c', NS)):
            raise ValueError('Trailing stored cells remain')
        data_span = max(0, last_row - header_row)
        stored_columns_after = max(
            [coordinate(cell.attrib['r'])[0] for cell in repaired_root.findall('s:sheetData/s:row/s:c', NS)]
            + [int(item.attrib['max']) for item in repaired_root.findall('s:cols/s:col', NS)])
        if stored_columns_after != last_col:
            raise ValueError('Trailing column definitions remain')
        result = {'sheet': selected.attrib['name'], 'headers': headers, 'columns': last_col,
                  'records': records, 'original_stored_columns': original_stored_columns,
                  'header_row': header_row, 'data_row_span': data_span,
                  'internal_blank_rows': data_span - records,
                  'trailing_stored_columns': stored_columns_after - last_col,
                  'workbook_sheet_count': len(sheets),
                  'original_dimension': dimension.attrib['ref'] if dimension is not None else None,
                  'repaired_dimension': new_dimension, 'removed_empty_cells': removed_cells,
                  'all_populated_cell_xml_unchanged': True, 'verified': True, 'source_sha256': source_sha,
                  'output_written': output is not None}
        if output is not None:
            output.parent.mkdir(parents=True, exist_ok=True)
            created_by_this_run = False
            try:
                output_handle = output.open('xb')
                created_by_this_run = True
                with output_handle:
                    with ZipFile(output_handle, 'w') as repaired_archive:
                        for entry in archive.infolist():
                            payload = fixed.encode('utf-8') if entry.filename == sheet_path else archive.read(entry.filename)
                            repaired_archive.writestr(entry, payload)
            except Exception:
                if created_by_this_run and output.exists():
                    output.unlink()
                raise
            with ZipFile(output) as check:
                if check.testzip() is not None:
                    raise ValueError('Exported ZIP validation failed')
            result['output'] = str(output)
            result['output_sha256'] = hashlib.sha256(output.read_bytes()).hexdigest()
    if hashlib.sha256(source.read_bytes()).hexdigest() != source_sha:
        raise ValueError('Source file changed')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--output')
    parser.add_argument('--sheet')
    parser.add_argument('--header-row', type=int, default=1)
    parser.add_argument('--expected-columns', type=int)
    parser.add_argument('--headers', nargs='+')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--list-sheets', action='store_true', help='List worksheet names without modifying the workbook')
    args = parser.parse_args()
    if args.header_row < 1 or (args.expected_columns is not None and args.expected_columns < 1):
        parser.error('Header row and expected column count must be positive')
    if not args.list_sheets and not args.dry_run and not args.output:
        parser.error('--output is required unless --dry-run is selected')
    try:
        if args.list_sheets:
            if args.output or args.dry_run or args.sheet or args.expected_columns is not None or args.headers or args.header_row != 1:
                parser.error('--list-sheets cannot be combined with repair options')
            report = list_sheets(args.input)
        else:
            report = repair(args.input, None if args.dry_run else args.output, args.sheet,
                            args.header_row, args.expected_columns, args.headers)
    except (ValueError, OSError, KeyError, IndexError, StopIteration, BadZipFile, ET.ParseError) as error:
        parser.exit(1, json.dumps({'error': str(error)}, ensure_ascii=False) + '\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
