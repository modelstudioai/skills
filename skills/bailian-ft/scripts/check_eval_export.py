"""Verify a Console evaluation XLSX export and print its data-row count."""

import argparse
import sys
import xml.etree.ElementTree as ET
import zipfile
import zlib


SHEET_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WORKBOOK_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"


def worksheet_path(book):
    with book.open("[Content_Types].xml") as types:
        overrides = ET.parse(types).getroot()
    if not any(t.get("PartName") == "/xl/workbook.xml" and t.get("ContentType") == WORKBOOK_TYPE for t in overrides):
        raise ValueError
    with book.open("xl/workbook.xml") as workbook:
        root = ET.parse(workbook).getroot()
    sheets = root.findall(f"{SHEET_NS}sheets/{SHEET_NS}sheet")
    if root.tag != SHEET_NS + "workbook" or len(sheets) != 1:
        raise ValueError
    sheet_id = sheets[0].get("{" + REL_NS + "}id")
    with book.open("xl/_rels/workbook.xml.rels") as relationships:
        links = ET.parse(relationships).getroot()
    targets = [r.get("Target") for r in links if r.get("Id") == sheet_id and r.get("Type") == REL_NS + "/worksheet"
               and r.get("TargetMode", "Internal") == "Internal"]
    if not sheet_id or len(targets) != 1 or not targets[0]:
        raise ValueError
    target = targets[0]
    path = target[1:] if target.startswith("/") else "xl/" + target
    if not path.startswith("xl/worksheets/") or not path.endswith(".xml") or ".." in path.split("/"):
        raise ValueError
    return path


def count_data_rows(sheet):
    rows = 0
    sheet_data = None
    parser = ET.iterparse(sheet, events=("start", "end"))
    for event, element in parser:
        if event == "start" and element.tag == SHEET_NS + "sheetData":
            sheet_data = element
        elif event == "end" and sheet_data is not None:
            if element.tag == SHEET_NS + "row":
                rows += int(element.find(SHEET_NS + "c") is not None)
                sheet_data.remove(element)
                element.clear()
            elif element is sheet_data:
                sheet_data = None
    if parser.root.tag != SHEET_NS + "worksheet" or parser.root.find(SHEET_NS + "sheetData") is None or rows < 2:
        raise ValueError
    return rows - 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook")
    parser.add_argument("expected_rows", nargs="?", type=int)
    args = parser.parse_args()
    try:
        with zipfile.ZipFile(args.workbook) as book, book.open(worksheet_path(book)) as sheet:
            rows = count_data_rows(sheet)
        if args.expected_rows is not None and args.expected_rows != rows:
            raise ValueError
    except (OSError, KeyError, ValueError, RuntimeError, zipfile.BadZipFile, zlib.error, ET.ParseError):
        sys.exit("下载内容未通过 XLSX 格式或数据行数校验。")
    print(rows)


if __name__ == "__main__":
    main()
