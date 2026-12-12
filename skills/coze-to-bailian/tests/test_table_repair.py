"""Offline regression checks; all workbooks are synthetic and temporary."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZipFile

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'repair_xlsx_columns.py'
MAIN = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS = {'s': MAIN}


def worksheet(rows, dimension='A1', extra='', cols='', prefix=''):
    def tag(name):
        return prefix + name

    chunks = []
    for number, cells in rows:
        parts = []
        for ref, value in cells:
            if value is None:
                parts.append(f'<{tag("c")} r="{ref}" s="0"/>')
            elif isinstance(value, tuple):
                kind, content = value
                if kind == 'formula':
                    parts.append(f'<{tag("c")} r="{ref}"><{tag("f")}>{escape(content)}</{tag("f")}></{tag("c")}>')
                else:
                    parts.append(f'<{tag("c")} r="{ref}" t="n"><{tag("v")}>{content}</{tag("v")}></{tag("c")}>')
            else:
                parts.append(f'<{tag("c")} r="{ref}" t="inlineStr"><{tag("is")}><{tag("t")} xml:space="preserve">{escape(value)}</{tag("t")}></{tag("is")}></{tag("c")}>')
        chunks.append(f'<{tag("row")} r="{number}" spans="1:20">{"".join(parts)}</{tag("row")}>')
    namespace = f'xmlns:{prefix[:-1]}="{MAIN}"' if prefix else f'xmlns="{MAIN}"'
    dim = f'<{tag("dimension")} ref="{dimension}"/>' if dimension else ''
    return f'<{tag("worksheet")} {namespace}>{dim}{cols}<{tag("sheetData")}>{"".join(chunks)}</{tag("sheetData")}>{extra}</{tag("worksheet")}>'.encode()


def workbook(path, sheets):
    declarations = ''.join(f'<sheet name="{name}" sheetId="{i}" r:id="rId{i}"/>'
                           for i, (name, _) in enumerate(sheets, 1))
    relationships = ''.join(f'<Relationship Id="rId{i}" Type="{REL}/worksheet" Target="worksheets/sheet{i}.xml"/>'
                            for i in range(1, len(sheets) + 1))
    with ZipFile(path, 'w') as archive:
        archive.writestr('xl/workbook.xml', f'<workbook xmlns="{MAIN}" xmlns:r="{REL}"><sheets>{declarations}</sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels', f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{relationships}</Relationships>')
        for i, (_, payload) in enumerate(sheets, 1):
            archive.writestr(f'xl/worksheets/sheet{i}.xml', payload)
        archive.writestr('sentinel.txt', 'unrelated package member must remain unchanged')


def contents(path, sheet=1):
    with ZipFile(path) as archive:
        root = ET.fromstring(archive.read(f'xl/worksheets/sheet{sheet}.xml'))
    result = {}
    for cell in root.findall('s:sheetData/s:row/s:c', NS):
        value = ''.join(node.text or '' for node in cell.findall('.//s:t', NS))
        if cell.find('s:v', NS) is not None:
            value = cell.find('s:v', NS).text
        if value != '':
            result[cell.attrib['r']] = value
    return result


class TableRepairTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.source = self.root / 'source.xlsx'
        self.output = self.root / 'prepared.xlsx'

    def tearDown(self):
        self.directory.cleanup()

    def run_script(self, *flags, success=True):
        result = subprocess.run([sys.executable, str(SCRIPT), '--input', str(self.source), *flags],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return json.loads(result.stdout if success else result.stderr)

    def prepare(self, rows, **kwargs):
        workbook(self.source, [('Sheet1', worksheet(rows, **kwargs))])

    def test_twenty_stored_columns_two_actual_columns_and_36_records(self):
        rows = [(1, [('A1', '问题'), ('B1', '答案'), ('T1', None)])]
        rows += [(i, [(f'A{i}', f'问题{i}'), (f'B{i}', '含换行\n和中文 <>& 的答案'), (f'T{i}', None)]) for i in range(2, 38)]
        self.prepare(rows)
        original = self.source.read_bytes()
        before = contents(self.source)
        report = self.run_script('--sheet', 'Sheet1', '--expected-columns', '2', '--headers', '问题', '答案', '--output', str(self.output))
        self.assertEqual((report['original_stored_columns'], report['columns'], report['records']), (20, 2, 36))
        self.assertEqual(report['repaired_dimension'], 'A1:B37')
        self.assertEqual(report['trailing_stored_columns'], 0)
        self.assertEqual(contents(self.output), before)
        self.assertEqual(self.source.read_bytes(), original)
        with ZipFile(self.source) as source_zip, ZipFile(self.output) as output_zip:
            self.assertEqual(source_zip.read('sentinel.txt'), output_zip.read('sentinel.txt'))
        again = subprocess.run([sys.executable, str(SCRIPT), '--input', str(self.output), '--dry-run'], capture_output=True, text=True)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(json.loads(again.stdout)['removed_empty_cells'], 0)

    def test_extra_populated_column_is_rejected_without_deleting_data(self):
        self.prepare([(1, [('A1', '问题'), ('B1', '答案'), ('C1', '来源')]), (2, [('C2', '不能删除')])])
        before = self.source.read_bytes()
        self.run_script('--expected-columns', '2', '--output', str(self.output), success=False)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.source.read_bytes(), before)

    def test_three_columns_are_supported(self):
        self.prepare([(1, [('A1', '编号'), ('B1', '问题'), ('C1', '答案')]), (2, [('A2', '001'), ('B2', '问'), ('C2', '答')])])
        report = self.run_script('--expected-columns', '3', '--output', str(self.output))
        self.assertEqual(report['columns'], 3)
        self.assertEqual(contents(self.output)['A2'], '001')

    def test_duplicate_and_missing_headers_are_rejected(self):
        for header in [None, '问题', ' 问题 ']:
            with self.subTest(header=header):
                self.prepare([(1, [('A1', '问题'), ('B1', header)]), (2, [('B2', '真实数据')])])
                self.run_script('--dry-run', success=False)

    def test_formula_and_merged_sheet_require_targeted_handling(self):
        rows = [(1, [('A1', '字段')]), (2, [('A2', ('formula', '1+1'))])]
        self.prepare(rows)
        self.run_script('--dry-run', success=False)
        self.prepare([(1, [('A1', '字段')])], extra='<mergeCells count="1"><mergeCell ref="A1:B1"/></mergeCells>')
        self.run_script('--dry-run', success=False)

    def test_multiple_sheets_require_selection_and_preserve_other_sheet(self):
        first = worksheet([(1, [('A1', '甲')]), (2, [('A2', '第一张')])])
        second = worksheet([(1, [('A1', '乙')]), (2, [('A2', '第二张'), ('T2', None)])])
        workbook(self.source, [('First', first), ('Second', second)])
        self.assertEqual([sheet['name'] for sheet in self.run_script('--list-sheets')['sheets']], ['First', 'Second'])
        self.run_script('--dry-run', success=False)
        report = self.run_script('--sheet', 'Second', '--output', str(self.output))
        self.assertEqual(report['sheet'], 'Second')
        with ZipFile(self.output) as archive:
            self.assertEqual(archive.read('xl/worksheets/sheet1.xml'), first)

    def test_zero_and_internal_blank_rows_are_preserved(self):
        self.prepare([(1, [('A1', '数值')]), (2, [('A2', ('number', 0))]), (3, [('A3', None)]), (4, [('A4', ('number', 5))])])
        report = self.run_script('--output', str(self.output))
        self.assertEqual((report['records'], report['internal_blank_rows']), (2, 1))
        self.assertEqual(contents(self.output)['A2'], '0')
        with ZipFile(self.output) as archive:
            root = ET.fromstring(archive.read('xl/worksheets/sheet1.xml'))
            self.assertIsNotNone(root.find('s:sheetData/s:row[@r="3"]', NS))

    def test_overwrite_is_rejected(self):
        self.prepare([(1, [('A1', '字段')])])
        before = self.source.read_bytes()
        self.run_script('--output', str(self.source), success=False)
        self.output.write_bytes(b'existing file')
        self.run_script('--output', str(self.output), success=False)
        self.assertEqual(self.source.read_bytes(), before)
        self.assertEqual(self.output.read_bytes(), b'existing file')

    def test_missing_dimension_and_format_only_columns_are_repaired(self):
        self.prepare([(1, [('A1', '字段')]), (2, [('A2', '数据')])], dimension=None,
                     cols='<cols><col min="1" max="26" width="10" customWidth="1"/></cols>')
        report = self.run_script('--output', str(self.output))
        self.assertEqual(report['original_stored_columns'], 26)
        self.assertEqual(report['repaired_dimension'], 'A1:A2')
        self.assertEqual(report['trailing_stored_columns'], 0)

    def test_prefixed_xml_namespace_is_supported(self):
        self.prepare([(1, [('A1', '字段'), ('T1', None)]), (2, [('A2', '数据')])], prefix='s:')
        report = self.run_script('--output', str(self.output))
        self.assertEqual(report['columns'], 1)
        self.assertEqual(contents(self.output), contents(self.source))

    def test_invalid_xlsx_returns_failure(self):
        self.source.write_bytes(b'not a workbook')
        self.run_script('--dry-run', success=False)

    def test_wrong_expected_headers_return_failure(self):
        self.prepare([(1, [('A1', '字段')])])
        self.run_script('--headers', '其他字段', '--dry-run', success=False)


if __name__ == '__main__':
    unittest.main()
