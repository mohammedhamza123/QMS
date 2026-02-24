# -*- coding: utf-8 -*-
"""يبني وثيقة مشروع نظام إدارة الطوابير بنفس مراحل وثيقة التخرج المرجعية."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
UI = ASSETS / "ui"
OUTPUT = ROOT.parent / "نظام_إدارة_الطوابير_الإلكتروني_الموحد_QMS.docx"

TEAL = "0F5C6B"
NAVY = RGBColor(0x0F, 0x3A, 0x45)
BLACK = RGBColor(0x1A, 0x1A, 0x1A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

LATIN = re.compile(r"[A-Za-z][A-Za-z0-9\-\./:+_#]*")
TOKEN = re.compile(r"(\d+(?:\.\d+)+|[A-Za-z][A-Za-z0-9\-\./:+_#]*)")


def _rfonts(run, name: str = "Arial") -> None:
    r_pr = run._element.get_or_add_rPr()
    fonts = r_pr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        r_pr.append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), name)


def _mark_rtl(run) -> None:
    r_pr = run._element.get_or_add_rPr()
    rtl = r_pr.find(qn("w:rtl"))
    if rtl is None:
        rtl = OxmlElement("w:rtl")
        r_pr.append(rtl)
    rtl.set(qn("w:val"), "1")
    lang = r_pr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        r_pr.append(lang)
    lang.set(qn("w:val"), "ar-SA")
    lang.set(qn("w:bidi"), "ar-SA")


def _toggle(r_pr, tag: str, enabled: bool) -> None:
    node = r_pr.find(qn(tag))
    if not enabled:
        if node is not None:
            r_pr.remove(node)
        return
    if node is None:
        node = OxmlElement(tag)
        r_pr.append(node)
    if qn("w:val") in node.attrib:
        del node.attrib[qn("w:val")]


def _size(run, points: int, bold: bool) -> None:
    run.font.size = Pt(points)
    run.font.color.rgb = BLACK
    run.font.name = "Arial"
    _rfonts(run)
    r_pr = run._element.get_or_add_rPr()
    # العربية خط مركّب: w:b وحدها لا تُغلّظ النص، فيلزم w:bCs معها
    _toggle(r_pr, "w:b", bold)
    _toggle(r_pr, "w:bCs", bold)
    for tag in ("w:sz", "w:szCs"):
        node = r_pr.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            r_pr.append(node)
        node.set(qn("w:val"), str(points * 2))
    _mark_rtl(run)


def _paragraph_format(paragraph, *, align, before=0, after=8, center=False, rtl=True) -> None:
    fmt = paragraph.paragraph_format
    fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    paragraph.alignment = align
    p_pr = paragraph._p.get_or_add_pPr()
    bidi = p_pr.find(qn("w:bidi"))
    if rtl:
        if bidi is None:
            bidi = OxmlElement("w:bidi")
            p_pr.append(bidi)
        bidi.set(qn("w:val"), "1")
    elif bidi is not None:
        p_pr.remove(bidi)
    if center:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_text(paragraph, text: str, size: int, bold: bool = False, english_size: int | None = None) -> None:
    """يكتب النص من اليمين، ويبقي الرقم في أول السطر قبل العنوان."""
    en_size = size if english_size is None else english_size
    for part in TOKEN.split(text):
        if not part:
            continue
        run = paragraph.add_run(part)
        is_english = bool(LATIN.fullmatch(part))
        _size(run, en_size if is_english else size, bold)


def body(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=2, after=8)
    add_text(paragraph, text, 14, english_size=12)


def bullet(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=1, after=4)
    add_text(paragraph, "•  " + text, 14, english_size=12)


_bookmark_seq = 0
_used_bookmarks: set[str] = set()
_requested_bookmarks: list[str] = []

HEADING_BOOKMARKS = {
    "الإهداء": "toc_ded",
    "الشكر والتقدير": "toc_thanks",
    "فهرس المحتويات": "toc_contents",
    "فهرس الأشكال": "toc_figures",
    "فهرس الجداول": "toc_tables",
    "جدول الاختصارات": "toc_abbr",
    "الملخص": "toc_abstract",
    "Abstract": "toc_en_abstract",
    "الفصل الأول": "toc_ch1",
    "الفصل الثاني": "toc_ch2",
    "الفصل الثالث": "toc_ch3",
    "الفصل الرابع": "toc_ch4",
    "الفصل الخامس": "toc_ch5",
    "المراجع": "toc_refs",
    "2.3 الأسئلة الموجهة للمستخدمين": "toc_ch2_2_3",
    "2.3 مخطط الكيان والعلاقة": "toc_ch3_2_3",
    "2.4 ممثلو النظام": "toc_ch2_2_4",
    "2.4 الواجهات": "toc_ch4_2_4",
    "2.5 مخطط حالات الاستخدام": "toc_ch2_2_5",
    "2.5 الاختبار الوظيفي": "toc_ch5_2_5",
}


def _next_bookmark_id() -> str:
    global _bookmark_seq
    _bookmark_seq += 1
    return str(_bookmark_seq)


def add_bookmark(paragraph, name: str) -> None:
    if name in _used_bookmarks:
        raise ValueError(f"إشارة مكررة: {name}")
    _used_bookmarks.add(name)
    bookmark_id = _next_bookmark_id()
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), bookmark_id)
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), bookmark_id)
    properties = paragraph._p.find(qn("w:pPr"))
    if properties is not None:
        properties.addnext(start)
    else:
        paragraph._p.insert(0, start)
    paragraph._p.append(end)


def heading_bookmark(text: str) -> str | None:
    if text in HEADING_BOOKMARKS:
        return HEADING_BOOKMARKS[text]
    match = re.match(r"^(\d+\.\d+)\s", text)
    if match is None:
        return None
    return "toc_" + match.group(1).replace(".", "_")


def heading(doc: Document, text: str, *, center: bool = False) -> None:
    paragraph = doc.add_paragraph()
    _paragraph_format(
        paragraph,
        align=WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.RIGHT,
        before=14,
        after=8,
        center=center,
    )
    add_text(paragraph, text, 16, bold=True, english_size=16)
    name = heading_bookmark(text)
    if name is not None:
        add_bookmark(paragraph, name)


def caption_bookmark(text: str) -> str | None:
    figure = re.match(r"^شكل \((\d+\.\d+)\):", text)
    if figure is not None:
        return "fig_" + figure.group(1).replace(".", "_")
    numbered_table = re.match(r"^جدول \((\d+\.\d+)\):", text)
    if numbered_table is not None:
        return "tbl_" + numbered_table.group(1).replace(".", "_")
    if text == "جدول الاختصارات":
        return "tbl_abbr"
    return None


def caption(doc: Document, text: str, *, before: int = 10, after: int = 4) -> None:
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.CENTER, before=before, after=after, center=True)
    add_text(paragraph, text, 14, bold=True, english_size=14)
    name = caption_bookmark(text)
    if name is not None:
        add_bookmark(paragraph, name)


def center_line(doc: Document, text: str, *, size=16, bold=True, after=6, before=0) -> None:
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.CENTER, before=before, after=after, center=True)
    add_text(paragraph, text, size, bold=bold, english_size=size)


def page_break(doc: Document) -> None:
    doc.add_page_break()


def picture(doc: Document, path: Path, width_cm: float) -> None:
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.CENTER, before=2, after=8, center=True)
    run = paragraph.add_run()
    run.add_picture(str(path), width=Cm(width_cm))


def figure(doc: Document, path: Path, width_cm: float, title: str) -> None:
    caption(doc, title)
    picture(doc, path, width_cm)


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell(cell, text: str, *, header: bool = False) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=1, after=1)
    add_text(paragraph, text, 12, bold=header, english_size=12)
    if header:
        for run in paragraph.runs:
            run.font.color.rgb = WHITE
        shade(cell, TEAL)
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    v_align = OxmlElement("w:vAlign")
    v_align.set(qn("w:val"), "center")
    tc_pr.append(v_align)


def table(doc: Document, headers: list[str], rows: list[list[str]], title: str) -> None:
    caption(doc, title)
    grid = doc.add_table(rows=1 + len(rows), cols=len(headers))
    grid.alignment = WD_TABLE_ALIGNMENT.RIGHT
    grid.autofit = True
    tbl_pr = grid._tbl.tblPr
    bidi = OxmlElement("w:bidiVisual")
    bidi.set(qn("w:val"), "1")
    tbl_pr.insert(0, bidi)
    table_jc = tbl_pr.find(qn("w:jc"))
    if table_jc is None:
        table_jc = OxmlElement("w:jc")
        tbl_pr.append(table_jc)
    table_jc.set(qn("w:val"), "right")
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "4")
        node.set(qn("w:color"), "D0D7DE")
        borders.append(node)
    tbl_pr.append(borders)
    for index, header in enumerate(headers):
        set_cell(grid.rows[0].cells[index], header, header=True)
    for row_index, row in enumerate(rows):
        for col_index, value in enumerate(row):
            set_cell(grid.rows[row_index + 1].cells[col_index], value)
            if row_index % 2 == 1:
                shade(grid.rows[row_index + 1].cells[col_index], "F4F7F8")
    doc.add_paragraph()


def use_case(doc: Document, title: str, rows: list[tuple[str, str]]) -> None:
    table(doc, ["العنصر", "الوصف"], [[name, value] for name, value in rows], title)


def _pageref(paragraph, bookmark: str) -> None:
    run = paragraph.add_run()
    _size(run, 12, False)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" PAGEREF {bookmark} \\h "
    _requested_bookmarks.append(bookmark)
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    shown = OxmlElement("w:t")
    shown.text = " "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(shown)
    run._r.append(end)


def index_table(doc: Document, entries: list[tuple[str, str]]) -> None:
    """جدول فهرس: التسلسل والعنوان يميناً، ورقم الصفحة يساراً."""
    grid = doc.add_table(rows=1 + len(entries), cols=3)
    grid.alignment = WD_TABLE_ALIGNMENT.RIGHT
    grid.autofit = True
    tbl_pr = grid._tbl.tblPr
    bidi = OxmlElement("w:bidiVisual")
    bidi.set(qn("w:val"), "1")
    tbl_pr.insert(0, bidi)
    table_jc = tbl_pr.find(qn("w:jc"))
    if table_jc is None:
        table_jc = OxmlElement("w:jc")
        tbl_pr.append(table_jc)
    table_jc.set(qn("w:val"), "right")
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "4")
        node.set(qn("w:color"), "D0D7DE")
        borders.append(node)
    tbl_pr.append(borders)
    for index, header in enumerate(["ت", "العنوان", "رقم الصفحة"]):
        set_cell(grid.rows[0].cells[index], header, header=True)
    for row_index, (bookmark, title) in enumerate(entries, start=1):
        set_cell(grid.rows[row_index].cells[0], str(row_index))
        set_cell(grid.rows[row_index].cells[1], title)
        page_cell = grid.rows[row_index].cells[2]
        page_cell.text = ""
        paragraph = page_cell.paragraphs[0]
        _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.CENTER, before=1, after=1, center=True)
        _pageref(paragraph, bookmark)
        page_align = OxmlElement("w:vAlign")
        page_align.set(qn("w:val"), "center")
        page_cell._tc.get_or_add_tcPr().append(page_align)
        if row_index % 2 == 0:
            for cell in grid.rows[row_index].cells:
                shade(cell, "F4F7F8")
    column_widths = (900, 6900, 1800)
    table_width = OxmlElement("w:tblW")
    table_width.set(qn("w:w"), str(sum(column_widths)))
    table_width.set(qn("w:type"), "dxa")
    tbl_pr.append(table_width)
    for row in grid.rows:
        for cell, width in zip(row.cells, column_widths):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = OxmlElement("w:tcW")
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            tc_pr.append(tc_w)
    doc.add_paragraph()


def _page_field(paragraph) -> None:
    run = paragraph.add_run()
    _size(run, 12, True)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    shown = OxmlElement("w:t")
    shown.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(shown)
    run._r.append(end)


def footer(section) -> None:
    footer_part = section.footer
    footer_part.is_linked_to_previous = False
    paragraph = footer_part.paragraphs[0]
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=0, after=0)
    _page_field(paragraph)
    add_text(paragraph, "   —   نظام إدارة الطوابير الإلكتروني الموحد", 12, english_size=12)
    section.different_first_page_header_footer = True


def configure_document_rtl(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal_pr = normal.element.get_or_add_pPr()
    if normal_pr.find(qn("w:bidi")) is None:
        normal_pr.append(OxmlElement("w:bidi"))
    normal_jc = normal_pr.find(qn("w:jc"))
    if normal_jc is None:
        normal_jc = OxmlElement("w:jc")
        normal_pr.append(normal_jc)
    normal_jc.set(qn("w:val"), "right")

    settings = doc.settings.element
    theme = settings.find(qn("w:themeFontLang"))
    if theme is None:
        theme = OxmlElement("w:themeFontLang")
        settings.append(theme)
    theme.set(qn("w:val"), "ar-SA")
    theme.set(qn("w:bidi"), "ar-SA")
    theme.set(qn("w:eastAsia"), "ar-SA")


def build() -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.right_margin = Mm(20)
    section.left_margin = Mm(20)
    section.top_margin = Mm(18)
    section.bottom_margin = Mm(18)
    sect_pr = section._sectPr
    sect_pr.append(OxmlElement("w:bidi"))
    configure_document_rtl(doc)
    footer(section)

    cover(doc)
    page_break(doc)
    front_matter(doc)
    chapter_one(doc)
    chapter_two(doc)
    chapter_three(doc)
    chapter_four(doc)
    chapter_five(doc)
    references(doc)
    missing = [name for name in _requested_bookmarks if name not in _used_bookmarks]
    if missing:
        raise SystemExit("إشارات فهرس بلا عنوان: " + ", ".join(missing))
    doc.save(OUTPUT)
    print(OUTPUT)


def cover(doc: Document) -> None:
    center_line(doc, "دولة ليبيا", before=36, after=4)
    center_line(doc, "جامعة الزاوية  /  كلية تقنية المعلومات", after=18)
    center_line(doc, "مشروع لنيل درجة البكالوريوس في تقنيات الحاسوب بعنوان:", size=14, bold=False, after=12)
    center_line(doc, "نظام إدارة الطوابير الإلكتروني الموحد", after=4)
    center_line(doc, "( QMS )", after=4)
    center_line(doc, "تطبيق دورك", after=18)
    center_line(doc, "إعداد الطلبة:", after=8)
    for name in (
        "محمد القيتوري",
        "لجين عبدالسلام رجب",
        "هندا عادل لاغا",
    ):
        center_line(doc, name, size=14, bold=False, after=4)
    center_line(doc, "إشراف:", before=14, after=4)
    center_line(doc, "أ. نسرين الصواني", size=14, bold=False, after=16)
    center_line(doc, "2026", after=6)


def front_matter(doc: Document) -> None:
    heading(doc, "الإهداء", center=True)
    body(doc, "بسم الله الرحمن الرحيم")
    body(doc, "نُهدي هذا العمل المتواضع إلى الذين كان لهم الفضل الأكبر في مسيرتنا العلمية والحياتية:")
    for line in (
        "إلى أمهاتنا وآبائنا، الذين لم يبخلوا علينا يوماً بالدعم والعطاء والدعاء الصادق، فكانوا الدافع الأول لبلوغ هذه المرحلة.",
        "إلى إخوتنا وأخواتنا، الذين أسهموا بمساندتهم ومؤازرتهم في مختلف الظروف.",
        "إلى أصدقائنا وزملائنا الذين شاركونا هذه الرحلة بكل ما احتوته من تعب واجتهاد.",
        "إلى أساتذتنا الكرام، الذين أضاؤوا طريقنا بعلمهم وتوجيهاتهم القيّمة.",
        "إلى كل من ساهم ولو بكلمة طيبة أو دعم صغير في إنجاز هذا العمل، نشكركم جميعاً.",
    ):
        body(doc, line)

    page_break(doc)
    heading(doc, "الشكر والتقدير", center=True)
    body(doc, "الحمد لله رب العالمين، والصلاة والسلام على سيدنا محمد وعلى آله وصحبه أجمعين.")
    body(doc, "نتقدم بخالص الشكر والامتنان إلى كل من أسهم في إنجاز هذا المشروع وإخراجه بهذه الصورة.")
    body(doc, "ونخص بالذكر والشكر الجزيل الأستاذة نسرين الصواني على ما قدّمته من توجيه مستمر ومتابعة دقيقة، وكان لذلك الأثر الواضح في تطوير هذا العمل وإثرائه.")
    body(doc, "كما نتقدم بالشكر الوافر إلى أساتذة وطاقم كلية تقنية المعلومات – جامعة الزاوية، على ما قدّموه من نصح وتوجيه طوال سنوات الدراسة.")
    body(doc, "نسأل الله العلي القدير أن يجزيهم عنا خير الجزاء، وأن يوفّق الجميع.")

    page_break(doc)
    heading(doc, "فهرس المحتويات", center=True)
    index_table(
        doc,
        [
            ("toc_ded", "الإهداء"),
            ("toc_thanks", "الشكر والتقدير"),
            ("toc_contents", "فهرس المحتويات"),
            ("toc_figures", "فهرس الأشكال"),
            ("toc_tables", "فهرس الجداول"),
            ("toc_abbr", "جدول الاختصارات"),
            ("toc_abstract", "الملخص"),
            ("toc_en_abstract", "Abstract"),
            ("toc_ch1", "الفصل الأول: الدراسة التمهيدية"),
            ("toc_1_1", "1.1 المقدمة"),
            ("toc_2_1", "2.1 الدراسات السابقة"),
            ("toc_3_1", "3.1 وصف النظام الجديد المقترح"),
            ("toc_4_1", "4.1 مميزات النظام المقترح"),
            ("toc_5_1", "5.1 أهداف المشروع"),
            ("toc_6_1", "6.1 المرحلة المنهجية"),
            ("toc_7_1", "7.1 المنهجية المتبعة في المشروع"),
            ("toc_8_1", "8.1 الجدول الزمني لإنجاز المشروع"),
            ("toc_9_1", "9.1 دراسة الجدوى"),
            ("toc_10_1", "10.1 تحليل المخاطر"),
            ("toc_11_1", "11.1 المتطلبات الوظيفية وغير الوظيفية"),
            ("toc_12_1", "12.1 خاتمة الفصل"),
            ("toc_ch2", "الفصل الثاني: المرحلة التحليلية"),
            ("toc_1_2", "1.2 المقدمة"),
            ("toc_2_2", "2.2 آلية العمل"),
            ("toc_ch2_2_3", "2.3 الأسئلة الموجهة للمستخدمين"),
            ("toc_ch2_2_4", "2.4 ممثلو النظام"),
            ("toc_ch2_2_5", "2.5 مخطط حالات الاستخدام"),
            ("toc_6_2", "6.2 مخططات النشاط"),
            ("toc_7_2", "7.2 مخطط الأصناف"),
            ("toc_8_2", "8.2 خاتمة الفصل"),
            ("toc_ch3", "الفصل الثالث: المرحلة التصميمية"),
            ("toc_1_3", "1.3 مقدمة"),
            ("toc_ch3_2_3", "2.3 مخطط الكيان والعلاقة"),
            ("toc_3_3", "3.3 جداول قاعدة البيانات"),
            ("toc_4_3", "4.3 العلاقات وقواعد السلامة"),
            ("toc_5_3", "5.3 خاتمة الفصل"),
            ("toc_ch4", "الفصل الرابع: مرحلة التنفيذ"),
            ("toc_1_4", "1.4 مقدمة"),
            ("toc_ch4_2_4", "2.4 الواجهات"),
            ("toc_3_4", "3.4 خاتمة الفصل"),
            ("toc_ch5", "الفصل الخامس: مرحلة الاختبار"),
            ("toc_1_5", "1.5 مقدمة"),
            ("toc_ch5_2_5", "2.5 الاختبار الوظيفي"),
            ("toc_3_5", "3.5 اختبار الواجهة"),
            ("toc_4_5", "4.5 بيئة الاختبار"),
            ("toc_5_5", "5.5 خاتمة الفصل"),
            ("toc_refs", "المراجع"),
        ],
    )

    page_break(doc)
    heading(doc, "فهرس الأشكال", center=True)
    index_table(
        doc,
        [
            ("fig_2_1", "شكل (2.1): مخطط حالات الاستخدام العام للنظام"),
            ("fig_2_2", "شكل (2.2): مخطط نشاط المواطن"),
            ("fig_2_3", "شكل (2.3): مخطط نشاط الموظف"),
            ("fig_2_4", "شكل (2.4): مخطط نشاط مدير المؤسسة"),
            ("fig_2_5", "شكل (2.5): مخطط نشاط الإدارة المركزية"),
            ("fig_2_6", "شكل (2.6): مخطط الأصناف"),
            ("fig_3_1", "شكل (3.1): مخطط الكيانات والعلاقات"),
            ("fig_4_1", "شكل (4.1): واجهة تسجيل الدخول"),
            ("fig_4_2", "شكل (4.2): واجهة دليل المؤسسات"),
            ("fig_4_3", "شكل (4.3): واجهة تفاصيل المؤسسة والخدمات"),
            ("fig_4_4", "شكل (4.4): واجهة التذكرة والترتيب"),
            ("fig_4_5", "شكل (4.5): واجهة الإشعارات"),
            ("fig_4_6", "شكل (4.6): واجهة الملف الشخصي"),
        ],
    )

    page_break(doc)
    heading(doc, "فهرس الجداول", center=True)
    index_table(
        doc,
        [
            ("tbl_abbr", "جدول الاختصارات"),
            ("tbl_1_1", "جدول (1.1): مقارنة بين الدراسات السابقة ومشروع دورك"),
            ("tbl_1_2", "جدول (1.2): أهداف المشروع الوظيفية والتقنية"),
            ("tbl_1_3", "جدول (1.3): مراحل المشروع ومخرجاتها"),
            ("tbl_1_4", "جدول (1.4): الجدول الزمني التقريبي للمشروع"),
            ("tbl_1_5", "جدول (1.5): المخاطر وإجراءات التخفيف"),
            ("tbl_1_6", "جدول (1.6): المتطلبات غير الوظيفية"),
            ("tbl_2_1", "جدول (2.1): تحليل حالة الاستخدام (تسجيل الدخول)"),
            ("tbl_2_2", "جدول (2.2): تحليل حالة الاستخدام (الانضمام إلى الطابور)"),
            ("tbl_2_3", "جدول (2.3): تحليل حالة الاستخدام (متابعة الترتيب وإلغاؤه)"),
            ("tbl_2_4", "جدول (2.4): تحليل حالة الاستخدام (استدعاء العميل التالي)"),
            ("tbl_2_5", "جدول (2.5): تحليل حالة الاستخدام (إنهاء الخدمة أو تخطيها أو تأخيرها)"),
            ("tbl_2_6", "جدول (2.6): تحليل حالة الاستخدام (إدارة خدمات المؤسسة)"),
            ("tbl_2_7", "جدول (2.7): تحليل حالة الاستخدام (إنشاء مؤسسة)"),
            ("tbl_3_1", "جدول (3.1): المستخدمون users"),
            ("tbl_3_2", "جدول (3.2): المؤسسات institutions"),
            ("tbl_3_3", "جدول (3.3): أنواع الخدمة service_types"),
            ("tbl_3_4", "جدول (3.4): التذاكر tickets"),
            ("tbl_3_5", "جدول (3.5): تعيين الموظفين staff_assignments"),
            ("tbl_3_6", "جدول (3.6): إعلانات المؤسسة institution_announcements"),
            ("tbl_3_7", "جدول (3.7): الأجهزة devices"),
            ("tbl_3_8", "جدول (3.8): سجل الإشعارات notification_logs"),
            ("tbl_3_9", "جدول (3.9): سجل العمليات audit_logs"),
            ("tbl_3_10", "جدول (3.10): ملخص العلاقات"),
            ("tbl_5_1", "جدول (5.1): نتائج الاختبار الوظيفي لمسار المواطن"),
            ("tbl_5_2", "جدول (5.2): استجابة مسار الصحة على الجهاز المحلي"),
        ],
    )

    page_break(doc)
    heading(doc, "جدول الاختصارات", center=True)
    table(
        doc,
        ["الاختصار", "المصطلح الكامل"],
        [
            ["QMS", "Queue Management System"],
            ["Flutter", "Flutter Mobile Development"],
            ["FastAPI", "Fast Application Programming Interface"],
            ["JWT", "JSON Web Token"],
            ["FCM", "Firebase Cloud Messaging"],
            ["REST", "Representational State Transfer"],
            ["WebSocket", "WebSocket Protocol"],
            ["BLoC", "Business Logic Component"],
            ["CRUD", "Create Read Update Delete"],
            ["SQLite", "SQLite Database"],
            ["UI", "User Interface"],
            ["SQL", "Structured Query Language"],
            ["ERD", "Entity Relationship Diagram"],
            ["UML", "Unified Modeling Language"],
            ["API", "Application Programming Interface"],
        ],
        "جدول الاختصارات",
    )

    page_break(doc)
    heading(doc, "الملخص", center=True)
    body(doc, "يهدف هذا المشروع إلى تصميم وتطوير نظام موحّد لإدارة الطوابير في المؤسسات الخدمية، يتيح للمواطن الانضمام إلى الطابور إلكترونياً دون الحضور المبكر، ومتابعة ترتيبه والوقت المتوقع للانتظار لحظياً، واستقبال إشعار عند اقتراب دوره. يتألف النظام من تطبيق جوّال واحد باسم دورك، مطوَّر بتقنية Flutter، يعمل مع خادم مركزي مبني على إطار FastAPI وقاعدة بيانات SQLite.")
    body(doc, "يخدم التطبيق أربعة أدوار بصلاحيات دقيقة: المواطن، وموظف المؤسسة، ومدير المؤسسة، والإدارة المركزية. ينضم المواطن إلى خدمة محددة ويحصل على رقم تذكرة وترتيب ووقت انتظار تقديري يتحدّث عبر WebSocket. ويستدعي الموظف العميل التالي أو ينهي الخدمة أو يتخطاها أو يبلغ عن تأخير. ويدير مدير المؤسسة خدمات مؤسسته وموظفيها وإعلاناتها وساعات عملها. وتنشئ الإدارة المركزية المؤسسات وتتابع التقارير وسجل العمليات والاتصالات اللحظية.")
    body(doc, "يعتمد الأمان على رمزي JWT للوصول والتجديد، وتجزئة كلمات المرور، والتحقق من الدور على كل مسار حساس. وتُرسل الإشعارات عبر Firebase Cloud Messaging عندما يقترب دور المواطن. ويقدّم المشروع بذلك حلاً عملياً يخفف الازدحام في المؤسسات الحكومية والبلدية والمصرفية والصحية والاتصالات، ويرفع شفافية الانتظار للمواطن والموظف والإدارة. [4، 5، 6، 7]")

    heading(doc, "Abstract", center=True)
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=2, after=8)
    add_text(
        paragraph,
        "This project designs and develops a unified electronic queue management system. A citizen can join an institution queue remotely, follow the ticket position and the estimated waiting time in real time, and receive a notification when the turn is near. The solution consists of one Flutter application, named Dorak, integrated with a FastAPI server and an SQLite database.",
        12,
        english_size=12,
    )
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=2, after=8)
    add_text(
        paragraph,
        "The application serves four roles: citizen, staff, institution administrator, and system administrator. Queue updates are pushed over WebSocket. Security relies on access and refresh JSON Web Tokens, password hashing, and role checks on every sensitive route. Firebase Cloud Messaging delivers the approaching-turn alert. The system targets government offices, municipalities, banks, hospitals, and telecom centers.",
        12,
        english_size=12,
    )


def chapter_one(doc: Document) -> None:
    page_break(doc)
    heading(doc, "الفصل الأول", center=True)
    heading(doc, "الدراسة التمهيدية", center=True)
    heading(doc, "1.1 المقدمة")
    body(doc, "تُعدّ المرحلة التمهيدية لأي مشروع برمجي الأساس الذي يُحدّد مشكلته وأهدافه وحدود حله. وفي المؤسسات الخدمية الليبية، ما يزال المواطن يضطر إلى الحضور المبكر والوقوف في طابور مادي حتى يصل دوره، من غير معرفة بعدد المنتظرين أو الوقت المتوقع، ومن غير إشعار يتيح له الابتعاد عن قاعة الانتظار حتى يقترب دوره.")
    body(doc, "يظهر هذا الواقع في البلديات والمصارف والمستشفيات ومراكز الاتصالات والمكاتب الحكومية. يترتب عليه ازدحام في قاعات الاستقبال، وصعوبة على الموظف في تنظيم الاستدعاء، وضعف قدرة الإدارة على قياس زمن الخدمة ومستوى الضغط. ويستدعي ذلك نظاماً رقمياً يفصل حضور المواطن الجسدي عن لحظة حجز الدور، ويبقي الترتيب مرئياً للطرفين.")
    body(doc, "يقدّم هذا الفصل دراسة تمهيدية لمشروع نظام إدارة الطوابير الإلكتروني الموحد (QMS)، المعروف في التطبيق باسم دورك. يتناول المشكلة، والدراسات السابقة، ووصف النظام المقترح ومميزاته وأهدافه، ثم المنهجية والجدول الزمني ودراسة الجدوى والمخاطر، وينتهي بالمتطلبات الوظيفية وغير الوظيفية. [1، 2، 3]")

    heading(doc, "2.1 الدراسات السابقة")
    body(doc, "في إطار مراجعة الأنظمة التي تنظّم الانتظار في المؤسسات الخدمية، وُجدت دراسات تتقاطع مع هذا المشروع في هدف تقليل الازدحام، وتختلف عنه في نطاق المؤسسات والتحديث اللحظي وتعدد الأدوار.")
    body(doc, "الدراسة الأولى: نظام طابور ذكي مدعوم بالهاتف للمستشفيات. عنوانها Mobile-Augmented Smart Queue Management System for Hospitals، ونُشرت في مؤتمر IEEE CBMS عام 2020. قدّمت واجهات على الهاتف لإصدار التذكرة واستهلاكها، وربطت الطابور بنظام معلومات المستشفى، واستخدمت تذكرة واحدة للمريض عبر عدة نقاط خدمة. أثبتت الدراسة جدوى الطابور الإلكتروني في البيئة الصحية، غير أنها بقيت مرتبطة بمستشفى واحد وبنظام معلومات قائم، ولم تتناول دليلاً عاماً لمؤسسات متعددة ولا إشعاراً مستقلاً باقتراب الدور عبر قناة رسائل سحابية. [1]")
    body(doc, "الدراسة الثانية: تصميم وتنفيذ نظام طابور إلكتروني في مركز والينرانغ الصحي. طوّرت تطبيقاً يتيح أخذ الرقم ومتابعة الحالة والاطلاع على الخدمات، واعتمدت منهجية الشلال وقاعدة MySQL. بلغت درجة تحقق الخبراء 95.17 بالمئة ورضا المستخدمين 94 من 100. بقي النطاق مركزاً صحياً واحداً، ولم يفصل النظام بين إدارة مركزية تدير عدة مؤسسات وبين إدارة محلية تدير خدمات مركزها. [2]")
    body(doc, "الدراسة الثالثة: محاكاة تطبيق صراف مصرفي على الهاتف لإدارة وقت انتظار العملاء، نُشرت في Journal of Computer Science عام 2023. اعتمدت خوارزمية القادم أولاً يُخدم أولاً، وعرضت رقم الانتظار والوقت التقديري وفرع المصرف. ظل التطبيق محاكاة مصرفية ولم يُنفَّذ بوصفه منصة موحّدة تغطي الحكومة والبلدية والصحة والاتصالات معاً، ولم يربط شاشة عرض عامة للقاعة بتحديث WebSocket. [3]")
    body(doc, "يبني مشروع دورك على هذه النتائج: حجز عن بُعد، وترتيب ظاهر، ووقت تقديري. ويضيف دليلاً لمؤسسات متعددة التصنيف، وأربعة أدوار متدرجة، وتحديثاً لحظياً، وإشعاراً عند بقاء عدد محدد من المنتظرين أمام المواطن، وشاشة عرض عامة وشاشة استقبال.")

    table(
        doc,
        ["وجه المقارنة", "مشروع دورك", "الدراسة المصرفية", "الدراسة الصحية", "دراسة المستشفى"],
        [
            ["مجال الاستخدام", "مؤسسات متعددة التصنيف", "مصرف", "مركز صحي", "مستشفى"],
            ["منصة التطبيق", "Flutter", "تطبيق محاكاة", "Android", "هاتف مع نظام المستشفى"],
            ["الانضمام عن بُعد", "نعم", "نعم", "نعم", "نعم"],
            ["الوقت المتوقع", "نعم، من متوسط الخدمة", "نعم", "متابعة الحالة", "ضمن تدفق المريض"],
            ["إشعار اقتراب الدور", "FCM", "غير مذكور", "غير محور الدراسة", "غير مستقل"],
            ["تعدد المؤسسات", "دليل موحّد", "فروع مصرف", "مركز واحد", "مستشفى واحد"],
            ["الأدوار", "أربعة أدوار متدرجة", "عميل وصراف", "مريض وموظف", "مريض ونقاط خدمة"],
            ["التحديث اللحظي", "WebSocket", "محاكاة", "تحديث الحالة", "تكامل داخلي"],
        ],
        "جدول (1.1): مقارنة بين الدراسات السابقة ومشروع دورك",
    )

    heading(doc, "3.1 وصف النظام الجديد المقترح")
    body(doc, "نظام إدارة الطوابير الإلكتروني الموحد بنية من تطبيق عميل واحد وخادم مركزي. الخادم هو مرجع البيانات الوحيد، والتطبيق عميل يتحدث معه عبر REST بصيغة JSON، ويستقبل تغييرات الطابور عبر WebSocket. لا يحتفظ التطبيق بمنطق الترتيب؛ يحسب الخادم رقم التذكرة والترتيب والوقت المتوقع.")
    body(doc, "يختار المواطن مؤسسة من الدليل، ويطّلع على ساعات العمل وحالة الطابور والإعلانات، ثم ينضم إلى نوع خدمة واحد في اليوم. يحصل على رقم تذكرة، ويرى ترتيبه وعدد المنتظرين أمامه والوقت التقديري. يساوي الوقت التقديري عدد الأشخاص الأمام مضروباً في متوسط دقائق الخدمة. يستطيع إلغاء الانتظار ما دام الدور لم يُستدعَ.")
    body(doc, "يفتح الموظف خدمات مؤسسته، ويستدعي الأقدم، ثم ينهي الخدمة أو يتخطى العميل أو يرسل إبلاغاً بالتأخير من غير تغيير الترتيب. ويضبط مدير المؤسسة الخدمات وحالتها بين مفتوح ومتوقف ومغلق، ويعين الموظفين، وينشر الإعلانات، ويحدد ساعات العمل، ويتابع مؤشرات الأداء وشاشة الاستقبال. وتنشئ الإدارة المركزية المؤسسة وحساب مديرها، وتعدلها أو توقفها أو تحذفها، وتستعرض الدليل والتقارير وسجل العمليات والاتصالات اللحظية.")

    heading(doc, "4.1 مميزات النظام المقترح")
    for item in (
        "انضمام إلكتروني من الهاتف، فيغني المواطن عن الحضور المبكر لمجرد حجز الدور.",
        "رقم تذكرة وترتيب ووقت انتظار تقديري يتحدّثان لحظياً عبر WebSocket. [9]",
        "إشعار Firebase عندما يصبح عدد المنتظرين أمام المواطن ضمن حد الاقتراب، ومقداره خمسة أشخاص. [8]",
        "دليل مؤسسات مصنّف: حكومي، وبلدية، ومصرف، ومستشفى، واتصالات، مع ساعات العمل وحالة الازدحام.",
        "أربعة أدوار متدرجة. الموظف ومدير المؤسسة لا يريان إلا بيانات مؤسستهما.",
        "حالات تذكرة واضحة: في الانتظار، وتم الاستدعاء، وجارٍ الخدمة، وتم الإنهاء، وتم التخطي، وأُلغي.",
        "تحكم في قبول الطابور: مفتوح، أو متوقف، أو مغلق، مع سبب رفض يظهر للمواطن.",
        "إعلانات المؤسسة بثلاثة أنواع: عرض، وتنبيه، وإغلاق.",
        "سجل عمليات للإدارة المركزية يبقى بعد حذف المؤسسة.",
        "واجهات عربية باتجاه من اليمين إلى اليسار، ورسائل خطأ عربية من الخادم مع رمز إنجليزي.",
    ):
        bullet(doc, item)

    heading(doc, "5.1 أهداف المشروع")
    table(
        doc,
        ["الهدف", "الوصف التفصيلي"],
        [
            ["تقليل الحضور المبكر", "تمكين المواطن من حجز الدور ومتابعته عن بُعد حتى يقترب استدعاؤه."],
            ["شفافية الانتظار", "عرض رقم التذكرة والترتيب والوقت المتوقع وحالة الدور بصورة لحظية."],
            ["تنظيم عمل الموظف", "استدعاء الأقدم وإنهاء الخدمة أو تخطيها أو الإبلاغ عن التأخير من شاشة واحدة."],
            ["إدارة المؤسسة", "التحكم في الخدمات والموظفين والإعلانات وساعات العمل ومؤشرات الأداء."],
            ["إدارة مركزية", "إنشاء المؤسسات وتعيين مديريها ومتابعة التقارير والسجل والاتصالات."],
            ["الإشعار في الوقت المناسب", "إرسال إشعار اقتراب الدور عبر FCM دون مطالبة المواطن بفتح التطبيق باستمرار."],
            ["صلاحيات دقيقة", "منع أي دور من تجاوز نطاقه، وحصر الموظف والمدير في مؤسستهما."],
        ],
        "جدول (1.2): أهداف المشروع الوظيفية والتقنية",
    )

    heading(doc, "6.1 المرحلة المنهجية")
    body(doc, "اعتمد الفريق المنهجية التكرارية. تُبنى المنظومة في دورات متتابعة، تبدأ كل دورة بتحليل الجزء المستهدف ثم تصميمه وتنفيذه واختباره، قبل الانتقال إلى دورة أوسع. يناسب هذا الأسلوب مشروعاً أكاديمياً تتضح تفاصيله مع تقدّم البناء، ويُظهر الخلل مبكراً قبل أن يتراكم. [11]")
    body(doc, "بدأت الدورة الأولى بتثبيت الأدوار والمصطلحات ومسار المواطن. ثم بُني الخادم وقاعدة البيانات. ثم واجهات المواطن. ثم شاشات الموظف ومدير المؤسسة والإدارة المركزية. ثم الإشعارات والتحديث اللحظي. وخُتمت الدورة بالاختبار وهذه الوثيقة.")

    heading(doc, "7.1 المنهجية المتبعة في المشروع")
    table(
        doc,
        ["المرحلة", "المخرجات الرئيسية"],
        [
            ["التحليل والتصميم المبدئي", "بيان المشكلة، والأهداف، والدراسات السابقة، ومخططات UML، ودراسة الجدوى."],
            ["تطوير الخادم والبيانات", "نماذج SQLAlchemy، ومنطق الطابور، والأدوار، وJWT، وتوثيق المسارات."],
            ["تجربة المواطن", "الدليل، وتفاصيل المؤسسة، والانضمام، والتذكرة، والإشعارات، والملف الشخصي."],
            ["تجربة التشغيل", "شاشة الموظف، وإدارة الخدمات والموظفين، والإعلانات، وساعات العمل، والتقارير."],
            ["الإشعار والتحديث اللحظي", "WebSocket لشاشة الطابور، وFCM لاقتراب الدور، وسجل الإرسال."],
            ["الاختبار والتوثيق", "سيناريوهات الاستخدام، وفحص استجابة الخادم، ووثيقة المشروع."],
        ],
        "جدول (1.3): مراحل المشروع ومخرجاتها",
    )

    heading(doc, "8.1 الجدول الزمني لإنجاز المشروع")
    table(
        doc,
        ["المرحلة", "المدة التقريبية", "الفريق المسؤول"],
        [
            ["التحليل والتوثيق الأولي", "شهر 10", "جميع الأعضاء"],
            ["تطوير الخادم وقاعدة البيانات", "شهرا 11 و12", "محمد القيتوري"],
            ["واجهات المواطن في التطبيق", "أشهر 1 و2 و3", "لجين عبدالسلام رجب"],
            ["واجهات الموظف والإدارة", "شهرا 4 و5", "هندا عادل لاغا"],
            ["الإشعارات والتحديث اللحظي", "شهر 6", "جميع الأعضاء"],
            ["الاختبار والوثيقة النهائية", "شهر 7", "جميع الأعضاء"],
        ],
        "جدول (1.4): الجدول الزمني التقريبي للمشروع",
    )

    heading(doc, "9.1 دراسة الجدوى")
    body(doc, "أولاً: الجدوى التقنية. يعتمد المشروع على أدوات ناضجة وواسعة الاستخدام: Flutter لواجهة عربية متعددة المنصات، وFastAPI لمسارات غير متزامنة مع توثيق تلقائي، وSQLite المناسب للعرض الأكاديمي ولكاتب واحد في اللحظة الواحدة، وJWT للمصادقة، وFirebase للإشعار، وWebSocket للتحديث اللحظي. يمكن تشغيل الخادم على جهاز واحد بعملية عاملة واحدة، وهذا يوافق قيد SQLite. [4، 5، 6، 7، 9]")
    body(doc, "ثانياً: الجدوى الاقتصادية. الأدوات مفتوحة المصدر ولا تتطلب ترخيصاً لأجهزة طابور أو طابعات تذاكر. يكتفي المواطن بهاتفه، وتكتفي المؤسسة بشاشة للموظف وشاشة عرض اختيارية في القاعة. التكلفة المباشرة هي جهاز الخادم والاتصال، ويقابلها وقت انتظار أقل وقاعة استقبال أقل ازدحاماً.")
    body(doc, "ثالثاً: الجدوى التشغيلية. الواجهات عربية ومختصرة: دليل، وتذكرة، واستدعاء، ومؤشرات. لا يحتاج المواطن إلى تدريب يتجاوز إنشاء الحساب والانضمام. ويستطيع الموظف العمل من قائمة المنتظرين. ويمكن لاحقاً نقل قاعدة البيانات إلى محرك أقوى من غير تغيير عقد المسارات.")

    heading(doc, "10.1 تحليل المخاطر")
    table(
        doc,
        ["المخاطرة", "مستوى الخطورة", "الإجراء الوقائي"],
        [
            ["تعقيد ربط التطبيق بالخادم", "متوسط", "عقد مسارات موحّد، وتوثيق Swagger، وتجربة المسارات الرئيسية يدوياً."],
            ["كاتب واحد في SQLite", "متوسط", "عملية عاملة واحدة، ومعاملات كتابة قصيرة، وتوثيق مسار الانتقال لاحقاً."],
            ["انقطاع خدمة الإشعار", "منخفض", "حفظ سجل الإرسال، وإبقاء التحديث اللحظي داخل التطبيق حتى لو تأخر الإشعار."],
            ["تجاوز صلاحية بين المؤسسات", "متوسط", "إعلان الدور على كل مسار، والتحقق من رقم المؤسسة داخل الخدمة."],
            ["تنسيق العمل بين الأعضاء", "متوسط", "تقسيم الميزات، ومصطلحات موحّدة، وإدارة النسخ عبر Git."],
            ["ضيق وقت الاختبار", "متوسط", "تخصيص الشهر الأخير للسيناريوهات الأساسية وقياس استجابة الخادم."],
        ],
        "جدول (1.5): المخاطر وإجراءات التخفيف",
    )

    heading(doc, "11.1 المتطلبات الوظيفية وغير الوظيفية")
    body(doc, "أولاً: المتطلبات الوظيفية")
    for item in (
        "إنشاء حساب مواطن، وتسجيل الدخول، وإصدار رمزي وصول وتجديد.",
        "استعراض دليل المؤسسات مع التصنيف وساعات العمل وحالة الفتح والبحث.",
        "عرض خدمات المؤسسة وإعلاناتها ومستوى الازدحام قبل الانضمام.",
        "الانضمام إلى طابور خدمة مفتوحة، ومنع تكرار الدور النشط للمواطن نفسه.",
        "عرض رقم التذكرة والترتيب والوقت المتوقع والحالة، وتحديثها لحظياً.",
        "إلغاء الانتظار طالما لم يبدأ الاستدعاء.",
        "استدعاء الموظف للعميل التالي، ثم إنهاء الخدمة أو تخطيها أو الإبلاغ عن تأخير.",
        "إدارة أنواع الخدمة وتعيين الموظفين وتحديد ساعات العمل ونشر الإعلانات.",
        "إنشاء المؤسسة وحساب مديرها، وتعديلها أو إيقافها أو حذفها من الإدارة المركزية.",
        "عرض تقارير المؤسسة وتقرير النظام وسجل العمليات ومراقبة الاتصالات اللحظية.",
        "تسجيل جهاز المواطن وإرسال إشعار اقتراب الدور.",
    ):
        bullet(doc, item)
    body(doc, "ثانياً: المتطلبات غير الوظيفية")
    table(
        doc,
        ["المعيار", "الوصف"],
        [
            ["الأمان", "تجزئة كلمة المرور، وJWT بنوع وصول وتجديد، وفحص الدور على كل مسار حساس."],
            ["الأداء", "مسارات غير متزامنة، وفهارس على أعمدة البحث والترتيب، وصفحات للقوائم."],
            ["اللحظية", "بث حالة الطابور من الذاكرة عبر WebSocket بدل الاستعلام المتكرر."],
            ["قابلية الصيانة", "الخادم مقسّم إلى ميزات، والتطبيق مقسّم إلى طبقات البيانات والمجال والعرض."],
            ["تجربة المستخدم", "عربية، واتجاه من اليمين إلى اليسار، ورسائل خطأ واضحة، وحالات فراغ وتحميل."],
            ["الموثوقية", "التحقق من المدخلات قبل التنفيذ، ورفض الانضمام إذا كان الطابور متوقفاً أو مغلقاً."],
            ["قابلية التوسع", "عقد المسارات ثابت، فيمكن استبدال SQLite لاحقاً من غير تغيير التطبيق."],
        ],
        "جدول (1.6): المتطلبات غير الوظيفية",
    )

    heading(doc, "12.1 خاتمة الفصل")
    body(doc, "أظهر هذا الفصل أن مشكلة المشروع هي الانتظار الأعمى في المؤسسات الخدمية: حضور مبكر، وقاعة مزدحمة، وموظف بلا ترتيب واضح، وإدارة بلا قياس. وبيّنت الدراسات السابقة أن الطابور الإلكتروني ينجح في المستشفى والمركز الصحي والمصرف، وأن مشروع دورك يوسّع الفكرة إلى منصة واحدة متعددة المؤسسات والأدوار، مع تحديث لحظي وإشعار عند الاقتراب.")
    body(doc, "وأثبتت دراسة الجدوى أن الأدوات المتاحة كافية للتنفيذ الأكاديمي والتشغيل المحلي، وأن المخاطر المعروفة لها إجراءات تخفيف. وبتحديد المتطلبات الوظيفية وغير الوظيفية تصبح المرحلة التالية قادرة على تحويل هذه المتطلبات إلى ممثلين وحالات استخدام ومخططات نشاط وأصناف.")


def chapter_two(doc: Document) -> None:
    page_break(doc)
    heading(doc, "الفصل الثاني", center=True)
    heading(doc, "المرحلة التحليلية", center=True)
    heading(doc, "1.2 المقدمة")
    body(doc, "تهدف مرحلة التحليل إلى تحويل الاحتياج الذي ظهر في الدراسة التمهيدية إلى وصف دقيق لسلوك النظام. دُرست عملية الانتظار كما تحدث اليوم: يصل المواطن، ويأخذ دوراً ورقياً أو يقف في صف، وينتظر من غير تقدير موثوق، ثم يُستدعى حين يتفرغ الشباك. ونُظر إلى ما يحتاجه الموظف حتى لا يقفز الترتيب، وما تحتاجه المؤسسة حتى تفتح خدمة أو توقفها، وما تحتاجه الإدارة المركزية حتى تضيف مؤسسة من غير التدخل في طابورها اليومي.")
    body(doc, "استُخدمت مخططات UML لجعل هذا السلوك قابلاً للمراجعة قبل كتابة الشيفرة: مخطط حالات الاستخدام لحدود النظام، ومخططات النشاط لمسار كل دور، ومخطط الأصناف لبنية المفاهيم. [10]")

    heading(doc, "2.2 آلية العمل")
    body(doc, "1.2.2 دراسة النظام التقليدي")
    bullet(doc, "تحليل انتظار المواطن في قاعة المؤسسة من لحظة الوصول حتى إنهاء الخدمة.")
    bullet(doc, "رصد غياب رقم ترتيب موثوق وغياب وقت متوقع يمكن الاعتماد عليه.")
    bullet(doc, "رصد صعوبة معرفة الموظف بمن هو الأقدم عندما تتعدد الشبابيك.")
    body(doc, "2.2.2 جمع متطلبات المستخدمين")
    bullet(doc, "المواطن: الانضمام، ورؤية الترتيب، والإلغاء، والإشعار.")
    bullet(doc, "الموظف: قائمة المنتظرين، والاستدعاء، والإنهاء، والتخطي، والتأخير.")
    bullet(doc, "مدير المؤسسة: الخدمات، والموظفون، والإعلانات، والدوام، والمؤشرات.")
    bullet(doc, "الإدارة المركزية: المؤسسات، والتقارير، والسجل، والمراقبة.")
    body(doc, "3.2.2 تحليل البيانات والمشكلات")
    bullet(doc, "الازدحام ناتج عن الحضور المبكر لا عن طول الخدمة وحدها.")
    bullet(doc, "الترتيب يجب أن يُحسب على الخادم حتى لا يختلف بين جهازين.")
    bullet(doc, "الإشعار مكمّل للشاشة اللحظية، وليس بديلاً عنها إذا انقطع الاتصال السحابي.")

    heading(doc, "2.3 الأسئلة الموجهة للمستخدمين")
    for question in (
        "ما أبرز ما يضيع وقتكم في الطابور التقليدي؟",
        "هل يكفيكم معرفة عدد المنتظرين، أم تحتاجون وقتاً تقديرياً أيضاً؟",
        "متى تفضّلون استلام الإشعار: عند الحجز، أم عند اقتراب الدور، أم عند الاستدعاء؟",
        "هل تحتاج المؤسسة إلى إيقاف طابور خدمة من غير إيقاف بقية الخدمات؟",
        "هل يجوز للموظف رؤية منتظري مؤسسة أخرى؟",
        "ما المعلومات التي يجب أن تبقى في السجل حتى بعد حذف مؤسسة؟",
    ):
        bullet(doc, question)
    body(doc, "قادت الإجابات إلى فصل الصلاحيات، وإلى حساب الوقت من متوسط الخدمة، وإلى إشعار يُرسل عندما يبقى خمسة منتظرين أمام المواطن، وإلى سجل عمليات لا يُحذف مع المؤسسة.")

    heading(doc, "2.4 ممثلو النظام")
    body(doc, "المواطن: ينشئ حسابه، ويستعرض الدليل، ويعرض خدمات المؤسسة وإعلاناتها، وينضم إلى الطابور، ويتابع ترتيبه ووقته المتوقع، ويلغي الانتظار.")
    body(doc, "الموظف: يستدعي العميل التالي، وينهي الخدمة، ويتخطى العميل، ويبلغ عن تأخير من غير تغيير الترتيب، ويعرض قائمة المنتظرين وشاشة الطابور.")
    body(doc, "مدير المؤسسة: يدير أنواع الخدمات، ويعين الموظفين على الطوابير، ويدير الإعلانات، ويحدد وقت العمل، ويعرض تقرير الأداء، ويفتح شاشة الاستقبال. يرث صلاحيات الموظف داخل مؤسسته.")
    body(doc, "الإدارة المركزية: تنشئ المؤسسة وحساب مديرها، وتعدل بيانات المؤسسة أو توقفها أو تحذفها، وتستعرض الدليل، وتعرض تقرير النظام وسجل العمليات، وتراقب الاتصالات اللحظية.")
    body(doc, "ويجمع الممثلين مستخدم النظام. المواطن أصله. والموظف أصل لمدير المؤسسة. والإدارة المركزية فرع مستقل من المستخدم. هذا التدرج هو ما يظهر في وراثة الأدوار داخل مخطط حالات الاستخدام.")

    heading(doc, "2.5 مخطط حالات الاستخدام")
    body(doc, "يجمع المخطط حالات الاستخدام في أربعة أطر ملونة وفق الدور، ويربطها بالممثل المناسب. وفي الوسط تظهر وراثة الأدوار: مستخدم النظام أصل، ويتفرع منه المواطن والموظف والإدارة المركزية، ويرث مدير المؤسسة الموظف. وبهذا لا تُرسم حالات الموظف مرة أخرى تحت مدير المؤسسة، لأنها تدخل في صلاحياته بالإضافة إلى حالات إدارة المؤسسة.")
    figure(doc, ASSETS / "usecase.png", 16.2, "شكل (2.1): مخطط حالات الاستخدام العام للنظام")

    use_case(
        doc,
        "جدول (2.1): تحليل حالة الاستخدام (تسجيل الدخول)",
        [
            ("حالة الاستخدام", "تسجيل الدخول"),
            ("الممثلون", "جميع المستخدمين"),
            ("الوصف", "يدخل المستخدم برقم هاتف بصيغة 09XXXXXXXX وكلمة مرور لا تقل عن ستة أحرف."),
            ("الأحداث السابقة", "وجود حساب فعّال."),
            ("توصيف الأحداث", "يتحقق الخادم من كلمة المرور، ثم يصدر رمزي وصول وتجديد، وينتقل التطبيق إلى الصفحة الرئيسية للدور."),
            ("الأحداث اللاحقة", "فتح دليل المؤسسات للمواطن، أو الطوابير للموظف، أو المؤشرات لمدير المؤسسة، أو المؤسسات للإدارة المركزية."),
            ("الاستثناءات", "هاتف أو كلمة مرور غير صحيحة، أو حساب موقوف، أو تعذر الاتصال بالخادم."),
        ],
    )
    use_case(
        doc,
        "جدول (2.2): تحليل حالة الاستخدام (الانضمام إلى الطابور)",
        [
            ("حالة الاستخدام", "الانضمام إلى الطابور"),
            ("الممثلون", "المواطن"),
            ("الوصف", "إصدار تذكرة لخدمة واحدة داخل مؤسسة مفتوحة."),
            ("الأحداث السابقة", "تسجيل الدخول، واختيار خدمة طابورها مفتوح، وعدم وجود دور نشط."),
            ("توصيف الأحداث", "يتحقق الخادم من حالة الطابور ومن عدم تكرار الدور، ثم يصدر رقم التذكرة ويرجع الترتيب والوقت المتوقع."),
            ("الأحداث اللاحقة", "ظهور التذكرة في شاشة دوري، وبدء متابعتها لحظياً."),
            ("الاستثناءات", "الطابور متوقف أو مغلق، أو لدى المواطن دور نشط، أو الخدمة غير موجودة."),
        ],
    )
    use_case(
        doc,
        "جدول (2.3): تحليل حالة الاستخدام (متابعة الترتيب وإلغاؤه)",
        [
            ("حالة الاستخدام", "متابعة الترتيب والوقت المتوقع وإلغاء الانتظار"),
            ("الممثلون", "المواطن"),
            ("الوصف", "عرض الترتيب الحالي والوقت التقديري، مع إمكانية إلغاء الدور قبل الاستدعاء."),
            ("الأحداث السابقة", "وجود تذكرة في حالة الانتظار."),
            ("توصيف الأحداث", "يستقبل التطبيق تحديثات WebSocket. وعند الإلغاء تتغير الحالة إلى أُلغي ويتقدم من خلفه."),
            ("الأحداث اللاحقة", "إخلاء الدور النشط، فيستطيع المواطن الانضمام إلى خدمة أخرى."),
            ("الاستثناءات", "محاولة إلغاء تذكرة جرى استدعاؤها، أو انقطاع التحديث اللحظي مع بقاء إعادة الجلب ممكنة."),
        ],
    )
    use_case(
        doc,
        "جدول (2.4): تحليل حالة الاستخدام (استدعاء العميل التالي)",
        [
            ("حالة الاستخدام", "استدعاء العميل التالي"),
            ("الممثلون", "الموظف، ومدير المؤسسة"),
            ("الوصف", "استدعاء أقدم منتظر في الخدمة وإشعاره."),
            ("الأحداث السابقة", "وجود منتظرين، وانتماء الموظف إلى مؤسسة الخدمة."),
            ("توصيف الأحداث", "يختار الخادم أقدم تذكرة في الانتظار، ويغيّر حالتها إلى تم الاستدعاء، ويبث التحديث، ويرسل الإشعار."),
            ("الأحداث اللاحقة", "ظهور الرقم على شاشة المواطن وشاشة العرض، وتقدم ترتيب من خلفه."),
            ("الاستثناءات", "لا يوجد منتظرون، أو الخدمة ليست من مؤسسة الموظف."),
        ],
    )
    use_case(
        doc,
        "جدول (2.5): تحليل حالة الاستخدام (إنهاء الخدمة أو تخطيها أو تأخيرها)",
        [
            ("حالة الاستخدام", "إنهاء الخدمة أو تخطي العميل أو الإبلاغ عن تأخير"),
            ("الممثلون", "الموظف، ومدير المؤسسة"),
            ("الوصف", "إغلاق الدور الحالي أو تجاوزه، أو تنبيه المنتظرين من غير تغيير ترتيبهم."),
            ("الأحداث السابقة", "وجود دور قيد الخدمة أو تم استدعاؤه."),
            ("توصيف الأحداث", "الإنهاء يختم التذكرة. والتخطي يعلّمها متخطاة ويستدعي من يليها. والتأخير يرسل إشعاراً ويبقي الترتيب."),
            ("الأحداث اللاحقة", "تحديث القائمة والوقت المتوقع لمن بقي في الانتظار."),
            ("الاستثناءات", "لا يوجد دور قيد المعالجة عند طلب الإنهاء أو التخطي."),
        ],
    )
    use_case(
        doc,
        "جدول (2.6): تحليل حالة الاستخدام (إدارة خدمات المؤسسة)",
        [
            ("حالة الاستخدام", "إدارة أنواع الخدمات وتعيين الموظفين"),
            ("الممثلون", "مدير المؤسسة"),
            ("الوصف", "إضافة خدمة أو تعديلها أو حذفها، وتعيين موظف على طابور، وضبط حالة الطابور."),
            ("الأحداث السابقة", "تسجيل الدخول بصفة مدير المؤسسة."),
            ("توصيف الأحداث", "تُحفظ الخدمة باسم فريد داخل المؤسسة، مع دقائق الخدمة الافتراضية وحالة الطابور والسعة عند وجودها."),
            ("الأحداث اللاحقة", "ظهور الخدمة في دليل المواطن إذا كانت فعالة وطابورها مفتوحاً."),
            ("الاستثناءات", "تكرار اسم الخدمة داخل المؤسسة، أو تعيين موظف من مؤسسة أخرى."),
        ],
    )
    use_case(
        doc,
        "جدول (2.7): تحليل حالة الاستخدام (إنشاء مؤسسة)",
        [
            ("حالة الاستخدام", "إنشاء مؤسسة وحساب مديرها"),
            ("الممثلون", "الإدارة المركزية"),
            ("الوصف", "إضافة مؤسسة إلى الدليل مع تصنيفها وعنوانها وساعاتها ومديرها."),
            ("الأحداث السابقة", "تسجيل الدخول بصفة إدارة مركزية."),
            ("توصيف الأحداث", "يُنشأ سجل المؤسسة وحساب المدير المرتبط بها، ويُكتب أثر العملية في سجل العمليات."),
            ("الأحداث اللاحقة", "قدرة المدير على إضافة الخدمات والموظفين."),
            ("الاستثناءات", "اسم مؤسسة مكرر، أو رقم هاتف مستخدم لحساب آخر."),
        ],
    )

    heading(doc, "6.2 مخططات النشاط")
    body(doc, "مخطط النشاط يرسم تسلسل الخطوات والقرارات داخل عملية واحدة. استُخدم مخطط لكل دور حتى يظهر المسار الناجح والمسار البديل، وخصوصاً رفض تسجيل الدخول ورفض الانضمام وإفراغ قائمة المنتظرين. [10]")

    heading(doc, "1.6.2 مخطط نشاط المواطن")
    body(doc, "يبدأ المواطن بتسجيل الدخول. إذا كانت البيانات غير صحيحة أو الحساب غير نشط يعود إلى الشاشة نفسها. وبعد النجاح يستعرض المؤسسات ويختار الخدمة. إن كان له دور نشط تُعرض تذكرته. وإن لم يكن، يُفحص قبول الطابور: عند الرفض يُعرض السبب ويعود إلى الدليل، وعند القبول يُصدر رقم التذكرة ثم يُعرض الترتيب والوقت المتوقع. تبقى المتابعة لحظية حتى يقرر الإلغاء أو البقاء إلى الاستدعاء، ثم يستطيع تسجيل الخروج.")
    figure(doc, ASSETS / "activity_citizen.png", 12.4, "شكل (2.2): مخطط نشاط المواطن")

    heading(doc, "2.6.2 مخطط نشاط الموظف")
    body(doc, "بعد تسجيل الدخول يعرض النظام خدمات مؤسسته. يختار الموظف خدمة فيظهر منتظروها. إن وُجد دور قيد الخدمة يقرر الموظف بين الإنهاء والتخطي. وإن لم يوجد، يستدعي الأقدم إن وُجد منتظر، وإلا تبقى القائمة فارغة. ويمكنه إرسال إبلاغ تأخير من غير تغيير الترتيب. تعود الحلقة إلى متابعة الخدمة إلى أن يختار الخروج.")
    figure(doc, ASSETS / "activity_staff.png", 12.4, "شكل (2.3): مخطط نشاط الموظف")

    heading(doc, "3.6.2 مخطط نشاط مدير المؤسسة")
    body(doc, "بعد التحقق من الدخول تتفرع الجلسة إلى أعمال متوازية في صلاحيتها: إدارة أنواع الخدمات إضافةً وتعديلاً وحذفاً، وإدارة الموظفين وتعيينهم على الطوابير، وإدارة الإعلانات، وتحديد وقت العمل، وعرض تقرير الأداء وشاشة الاستقبال، وتشغيل الطابور استدعاءً وإنهاءً وتخطياً. تبقى هذه الأعمال متاحة حتى إنهاء الجلسة.")
    figure(doc, ASSETS / "activity_admin.png", 16.2, "شكل (2.4): مخطط نشاط مدير المؤسسة")

    heading(doc, "4.6.2 مخطط نشاط الإدارة المركزية")
    body(doc, "بعد تسجيل الدخول تستطيع الإدارة المركزية، في الجلسة نفسها، إنشاء مؤسسة وحساب مديرها، أو تعديل مؤسسة أو إيقافها أو حذفها، أو استعراض الدليل، أو عرض تقرير النظام وسجل العمليات، أو مراقبة الاتصالات اللحظية. ثم تسجّل الخروج.")
    figure(doc, ASSETS / "activity_system.png", 16.2, "شكل (2.5): مخطط نشاط الإدارة المركزية")

    heading(doc, "7.2 مخطط الأصناف")
    body(doc, "يصف مخطط الأصناف مفاهيم النظام وعملياتها والعلاقات بينها، لا جداول القاعدة نفسها. المستخدم يحمل الاسم والهاتف والدور والحالة والمؤسسة، ويعرف التسجيل والدخول وتعديل الملف وتغيير كلمة المرور. المؤسسة تحمل الاسم والتصنيف والعنوان والوقتين والحالة، وتعرف الإنشاء والتعديل وتحديد الساعات والحذف. نوع الخدمة يحمل الاسم والوصف ودقائق الخدمة وحالة الطابور. التذكرة تحمل الرقم والترتيب والحالة والوقت المتوقع، وتعرف الانضمام والإلغاء والإنهاء والتخطي.")
    body(doc, "ترتبط المؤسسة بأنواع خدماتها واحداً إلى كثير، ونوع الخدمة بتذاكره واحداً إلى كثير. ويرتبط المستخدم بتذاكره وأجهزته وسجل إشعاراته. ويجمع تعيين الموظف بين المستخدم ونوع الخدمة. وسجل العمليات يحفظ اسم المنفّذ والإجراء والملخص حتى لو زال حسابه لاحقاً. وتظهر في أسفل المخطط قوائم القيم المعتمدة: أدوار المستخدم، وحالات التذكرة، وتصنيفات المؤسسة، وحالات الطابور، وأنواع الإعلان، ومنصات الجهاز.")
    figure(doc, ASSETS / "classes.png", 16.2, "شكل (2.6): مخطط الأصناف")

    heading(doc, "8.2 خاتمة الفصل")
    body(doc, "ثبّتت مرحلة التحليل ممثلين أربعة، ووزّعت الأعمال بينهم من غير تداخل في رؤية البيانات. وأظهر مخطط حالات الاستخدام حدود كل دور ووراثة مدير المؤسسة للموظف. وأظهرت مخططات النشاط أين يُرفض الدخول، وأين يُرفض الانضمام، وأين يتفرع عمل الموظف بين الإنهاء والتخطي والتأخير. وأعطى مخطط الأصناف أسماء المفاهيم التي ستتحول في الفصل التالي إلى جداول وعلاقات.")


def chapter_three(doc: Document) -> None:
    page_break(doc)
    heading(doc, "الفصل الثالث", center=True)
    heading(doc, "المرحلة التصميمية", center=True)
    heading(doc, "1.3 مقدمة")
    body(doc, "ينقل هذا الفصل المفاهيم التي استقرت في التحليل إلى مخطط قاعدة بيانات قابل للتنفيذ. الهدف حفظ المؤسسات والخدمات والتذاكر والمستخدمين والإشعارات وسجل العمليات من غير تكرار رقم التذكرة، ومن غير السماح لمواطن بدورين نشطين، ومن غير فقدان أثر الإدارة إذا حُذفت مؤسسة.")
    body(doc, "استُخدم مخطط الكيانات والعلاقات لبيان الجداول والمفاتيح والحدود. وأُضيفت إلى كل جدول أعمدة الإنشاء والتعديل. ومفاتيح SQLite الأجنبية مفعّلة على كل اتصال، لأن المحرك يعطّلها افتراضياً.")

    heading(doc, "2.3 مخطط الكيان والعلاقة")
    body(doc, "يتمركز المخطط حول المؤسسة. تتصل بها الخدمات والإعلانات والأعضاء، وتتصل الخدمة بالتذاكر وبتعيينات الموظفين. ويتصل المستخدم بالتذاكر التي حجزها وبالأجهزة وسجل الإشعارات. ويبقى سجل العمليات مرتبطاً بالمنفّذ من غير مفتاح أجنبي إلى المؤسسة، حتى لا يختفي السطر عند حذفها. ويمنع قيد فريد تكرار رقم التذكرة داخل الخدمة في اليوم نفسه، ويمنع قيد آخر تكرار تعيين الموظف على الخدمة نفسها.")
    figure(doc, ASSETS / "erd.png", 16.2, "شكل (3.1): مخطط الكيانات والعلاقات")

    heading(doc, "3.3 جداول قاعدة البيانات")
    body(doc, "فيما يلي الجداول كما نُفذت. الأنواع مختصرة، والقيود تذكر ما يحمي سلامة البيانات. وكل جدول يضم كذلك created_at و updated_at بتوقيت مخزّن مع المنطقة الزمنية.")

    table(
        doc,
        ["الحقل", "النوع", "القيد", "الوصف"],
        [
            ["id", "INTEGER", "مفتاح أساسي", "معرّف المستخدم"],
            ["full_name", "VARCHAR(120)", "إلزامي", "الاسم الكامل"],
            ["phone", "VARCHAR(20)", "فريد وإلزامي", "رقم الهاتف وهو اسم الدخول"],
            ["password_hash", "VARCHAR(255)", "إلزامي", "تجزئة كلمة المرور ولا تُعاد في أي استجابة"],
            ["role", "VARCHAR(20)", "إلزامي", "citizen أو staff أو institution_admin أو system_admin"],
            ["is_active", "BOOLEAN", "إلزامي", "إيقاف الحساب من غير حذفه"],
            ["institution_id", "INTEGER", "مفتاح أجنبي يقبل الفراغ", "مؤسسة الموظف أو مديرها، وتبقى فارغة للمواطن والإدارة المركزية"],
        ],
        "جدول (3.1): المستخدمون users",
    )
    table(
        doc,
        ["الحقل", "النوع", "القيد", "الوصف"],
        [
            ["id", "INTEGER", "مفتاح أساسي", "معرّف المؤسسة"],
            ["name", "VARCHAR(150)", "فريد وإلزامي", "اسم المؤسسة في الدليل"],
            ["address", "VARCHAR(255)", "إلزامي", "العنوان"],
            ["description", "VARCHAR(500)", "اختياري", "وصف مختصر"],
            ["category", "VARCHAR(20)", "إلزامي ومفهرس", "government أو municipality أو bank أو hospital أو telecom"],
            ["opens_at", "TIME", "إلزامي", "بداية الدوام"],
            ["closes_at", "TIME", "إلزامي", "نهاية الدوام"],
            ["is_active", "BOOLEAN", "إلزامي ومفهرس", "ظهور المؤسسة في الدليل"],
            ["logo_url", "VARCHAR(500)", "اختياري", "شعار المؤسسة"],
            ["accent_color", "VARCHAR(7)", "اختياري", "لون مميز بصيغة سداسية عشرية"],
        ],
        "جدول (3.2): المؤسسات institutions",
    )
    table(
        doc,
        ["الحقل", "النوع", "القيد", "الوصف"],
        [
            ["id", "INTEGER", "مفتاح أساسي", "معرّف نوع الخدمة"],
            ["institution_id", "INTEGER", "مفتاح أجنبي إلزامي", "المؤسسة المالكة"],
            ["name", "VARCHAR(120)", "فريد داخل المؤسسة", "اسم الخدمة"],
            ["description", "VARCHAR(400)", "اختياري", "شرح الخدمة"],
            ["default_service_minutes", "INTEGER", "إلزامي", "أساس حساب الوقت المتوقع"],
            ["is_active", "BOOLEAN", "إلزامي", "إتاحة الخدمة"],
            ["queue_state", "VARCHAR(20)", "إلزامي", "open أو paused أو closed"],
            ["capacity", "INTEGER", "اختياري", "حد الانتظار إن وُجد"],
        ],
        "جدول (3.3): أنواع الخدمة service_types",
    )
    table(
        doc,
        ["الحقل", "النوع", "القيد", "الوصف"],
        [
            ["id", "INTEGER", "مفتاح أساسي", "معرّف التذكرة"],
            ["service_type_id", "INTEGER", "مفتاح أجنبي إلزامي", "الخدمة"],
            ["institution_id", "INTEGER", "مفتاح أجنبي إلزامي", "نسخة من مؤسسة الخدمة لتسريع التصفية"],
            ["user_id", "INTEGER", "مفتاح أجنبي إلزامي", "المواطن صاحب الدور"],
            ["served_by_id", "INTEGER", "مفتاح أجنبي يقبل الفراغ", "الموظف الذي خدم التذكرة"],
            ["ticket_number", "INTEGER", "فريد مع الخدمة واليوم", "رقم التذكرة الظاهر"],
            ["service_date", "DATE", "إلزامي", "يوم الطابور"],
            ["status", "VARCHAR(12)", "إلزامي", "waiting أو called أو serving أو done أو skipped أو cancelled"],
            ["called_at", "DATETIME", "اختياري", "وقت الاستدعاء"],
            ["finished_at", "DATETIME", "اختياري", "وقت الإنهاء"],
        ],
        "جدول (3.4): التذاكر tickets",
    )
    table(
        doc,
        ["الحقل", "النوع", "القيد", "الوصف"],
        [
            ["id", "INTEGER", "مفتاح أساسي", "معرّف التعيين"],
            ["user_id", "INTEGER", "مفتاح أجنبي إلزامي", "الموظف"],
            ["service_type_id", "INTEGER", "فريد مع المستخدم", "الخدمة التي يعمل عليها"],
        ],
        "جدول (3.5): تعيين الموظفين staff_assignments",
    )
    table(
        doc,
        ["الحقل", "النوع", "القيد", "الوصف"],
        [
            ["id", "INTEGER", "مفتاح أساسي", "معرّف الإعلان"],
            ["institution_id", "INTEGER", "مفتاح أجنبي إلزامي", "المؤسسة"],
            ["title", "VARCHAR(120)", "إلزامي", "عنوان الإعلان"],
            ["body", "VARCHAR(500)", "إلزامي", "نص الإعلان"],
            ["kind", "VARCHAR(20)", "إلزامي", "offer أو notice أو closure"],
            ["is_active", "BOOLEAN", "إلزامي", "إظهار الإعلان"],
            ["is_pinned", "BOOLEAN", "إلزامي", "تثبيت الإعلان"],
            ["starts_at", "DATETIME", "اختياري", "بداية الظهور"],
            ["expires_at", "DATETIME", "اختياري", "نهاية الظهور"],
        ],
        "جدول (3.6): إعلانات المؤسسة institution_announcements",
    )
    table(
        doc,
        ["الحقل", "النوع", "القيد", "الوصف"],
        [
            ["id", "INTEGER", "مفتاح أساسي", "معرّف الجهاز"],
            ["user_id", "INTEGER", "مفتاح أجنبي إلزامي", "صاحب الجهاز"],
            ["fcm_token", "VARCHAR(512)", "فريد وإلزامي", "رمز الإشعار ولا يُسجل في السجلات"],
            ["platform", "VARCHAR(10)", "إلزامي", "android أو ios أو web"],
            ["is_active", "BOOLEAN", "إلزامي", "قبول الإرسال إلى الجهاز"],
        ],
        "جدول (3.7): الأجهزة devices",
    )
    table(
        doc,
        ["الحقل", "النوع", "القيد", "الوصف"],
        [
            ["id", "INTEGER", "مفتاح أساسي", "معرّف السجل"],
            ["user_id", "INTEGER", "مفتاح أجنبي إلزامي", "المرسل إليه"],
            ["title", "VARCHAR(120)", "إلزامي", "عنوان الإشعار"],
            ["body", "VARCHAR(400)", "إلزامي", "نص الإشعار"],
            ["event", "VARCHAR(40)", "إلزامي ومفهرس", "نوع الحدث مثل الحجز أو الاقتراب أو الاستدعاء"],
            ["is_delivered", "BOOLEAN", "إلزامي", "هل سُلّم الإرسال"],
        ],
        "جدول (3.8): سجل الإشعارات notification_logs",
    )
    table(
        doc,
        ["الحقل", "النوع", "القيد", "الوصف"],
        [
            ["id", "INTEGER", "مفتاح أساسي", "معرّف العملية"],
            ["actor_id", "INTEGER", "مفتاح أجنبي يقبل الفراغ", "المنفّذ إن بقي حسابه"],
            ["actor_name", "VARCHAR(120)", "إلزامي", "الاسم المحفوظ وقت التنفيذ"],
            ["action", "VARCHAR(40)", "إلزامي ومفهرس", "نوع العملية"],
            ["institution_id", "INTEGER", "مفهرس بلا مفتاح أجنبي", "يبقى بعد حذف المؤسسة"],
            ["summary", "VARCHAR(300)", "إلزامي", "ملخص مقروء للعملية"],
        ],
        "جدول (3.9): سجل العمليات audit_logs",
    )

    heading(doc, "4.3 العلاقات وقواعد السلامة")
    body(doc, "العلاقات الأساسية من واحد إلى كثير: المؤسسة إلى أعضائها وخدماتها وإعلاناتها، والخدمة إلى تذاكرها، والمستخدم إلى تذاكره وأجهزته وإشعاراته. وعلاقة التعيين كثير إلى كثير بين الموظف والخدمة عبر جدول تعيين يحمل قيداً فريداً على الزوجين. وحذف المؤسسة يتبعه حذف خدماتها وتذاكرها وإعلاناتها وأعضائها. أما سجل العمليات فيحتفظ بالملخص واسم المنفّذ.")
    table(
        doc,
        ["العلاقة", "الأصل", "الفرع", "قاعدة الحذف"],
        [
            ["تمتلك", "المؤسسات", "أنواع الخدمة", "حذف متتابع"],
            ["تصدر", "أنواع الخدمة", "التذاكر", "حذف متتابع"],
            ["يحجز", "المستخدمون", "التذاكر", "حذف متتابع"],
            ["يخدم", "المستخدمون", "التذاكر عبر الموظف", "تفريغ المرجع عند حذف الموظف"],
            ["تعلن", "المؤسسات", "الإعلانات", "حذف متتابع"],
            ["يُعيَّن", "المستخدم والخدمة", "تعيين الموظفين", "حذف متتابع ومنع التكرار"],
            ["يستقبل", "المستخدمون", "الأجهزة وسجل الإشعارات", "حذف متتابع"],
            ["يوثّق", "المستخدمون", "سجل العمليات", "تفريغ المرجع والإبقاء على الاسم والملخص"],
        ],
        "جدول (3.10): ملخص العلاقات",
    )
    body(doc, "ويُفهرس ما يدخل في التصفية أو الترتيب: هاتف المستخدم، ودوره مع مؤسسته، وترتيب الطابور بحسب الخدمة واليوم والحالة، وتذاكر المستخدم حسب الحالة، وتصنيف المؤسسة، وحدث الإشعار، وإجراء السجل. والعدّ في التقارير يتم باستعلام تجميع لا بجلب كل الصفوف ثم عدّها في التطبيق.")

    heading(doc, "5.3 خاتمة الفصل")
    body(doc, "أصبح للنظام تسع جداول مترابطة تغطي الهوية والمؤسسة والخدمة والتذكرة والتشغيل والإعلان والإشعار والأثر الإداري. وتحمي القيود الفريدة رقم التذكرة اليومي واسم الخدمة وتعيين الموظف ورمز الجهاز. وبهذا يمكن الانتقال إلى التنفيذ مطمئنين إلى أن الشاشات ستقرأ بنية واحدة لا تقديرات موزعة بين الأجهزة.")


def chapter_four(doc: Document) -> None:
    page_break(doc)
    heading(doc, "الفصل الرابع", center=True)
    heading(doc, "مرحلة التنفيذ", center=True)
    heading(doc, "1.4 مقدمة")
    body(doc, "يحوّل هذا الفصل التصميم إلى نظام يعمل. الخادم تطبيق FastAPI منظّم في ميزات مستقلة: المصادقة، والمستخدمون، والمؤسسات، ودليل الخدمات، والطابور، والموظف، والإشعارات، والتقارير، والتحديث اللحظي، وسجل العمليات. كل ميزة تضم المسارات والنماذج ومخططات الإدخال والإخراج ومنطق الأعمال. والتطبيق Flutter باسم دورك، معماريته طبقات البيانات والمجال والعرض، وحالته تُدار بـ BLoC، والتنقل بمسارات حسب الدور.")
    body(doc, "الواجهات عربية واتجاهها من اليمين إلى اليسار. اللون الأساسي أخضر مزرق، ورقم التذكرة والعبارة القصيرة تحت الشعار بالذهبي. الشعار ثلاث دوائر في صف، والدائرة الحالية مميزة، وهو اختصار بصري لفكرة الدور. وتعرض اللقطات التالية المسار الأساسي كما يظهر على الهاتف: الدخول، والدليل، والمؤسسة، والتذكرة، والإشعارات، والملف الشخصي.")

    heading(doc, "2.4 الواجهات")
    body(doc, "يبدأ كل مستخدم من شاشة واحدة، ثم يفتح التطبيق الوجهة التي تناسب دوره. المواطن يصل إلى الدليل. والموظف يصل إلى الطوابير. ومدير المؤسسة يصل إلى المؤشرات. والإدارة المركزية تصل إلى المؤسسات. والشاشات المشتركة، وهي الإشعارات والملف الشخصي، متاحة للجميع.")

    heading(doc, "1.2.4 واجهة تسجيل الدخول")
    body(doc, "تظهر الشاشة عند فتح التطبيق وقبل وجود جلسة. في أعلاها شعار دورك والاسم والعبارة وقتك أثمن. ثم حقل الهاتف وحقل كلمة المرور مع إظهارها أو إخفاؤها، ثم زر الدخول، ثم انتقال إلى إنشاء حساب. يرفض التطبيق الهاتف الذي لا يطابق 09XXXXXXXX، وكلمة المرور الأقصر من ستة أحرف، قبل إرسال الطلب. وإذا رفض الخادم البيانات تظهر الرسالة العربية التي أعادها.")
    figure(doc, UI / "login.png", 7.2, "شكل (4.1): واجهة تسجيل الدخول")

    heading(doc, "2.2.4 دليل المؤسسات")
    body(doc, "هي الصفحة الرئيسية للمواطن. عنوانها دليل المؤسسات، وتحتها عبارة تطلب اختيار المؤسسة والاطلاع على حالة الطابور قبل الانضمام. في الأعلى بحث، ثم مرشحات التصنيف: الكل، وحكومي، وبلدية، وبنك، ومستشفى، واتصالات. كل بطاقة تعرض الاسم والتصنيف والعنوان وساعات العمل وحالة الفتح. وتظهر إعلانات المؤسسة المثبتة داخل البطاقة، مثل تنبيه مشاكل المواطنين في مركز الخدمات الحكومية.")
    figure(doc, UI / "institutions.png", 7.2, "شكل (4.2): واجهة دليل المؤسسات")

    heading(doc, "3.2.4 تفاصيل المؤسسة وخدماتها")
    body(doc, "بعد اختيار المؤسسة تظهر بياناتها: التصنيف، والعنوان، وساعات العمل، وشارة مفتوح، وشريط حالة الطابور وعدد المنتظرين والوقت التقريبي. ثم الإعلانات، ثم الخدمات المتاحة. كل خدمة تعرض اسمها ووصفها وعدد المنتظرين وزر خذ دوراً. ومن هذه الشاشة انضم الحساب التجريبي إلى خدمة إصدار وثائق.")
    figure(doc, UI / "institution.png", 7.2, "شكل (4.3): واجهة تفاصيل المؤسسة والخدمات")

    heading(doc, "4.2.4 التذكرة")
    body(doc, "شاشة تذكرتي تعرض رقم الدور في بطاقة واضحة. في التشغيل الذي وُثّق هنا كان الرقم 1 لخدمة إصدار وثائق في مركز الخدمات الحكومية بطرابلس. تحت البطاقة شريط التقدم، ثم الترتيب، والوقت المتوقع بالدقائق، والدور الحالي، والحالة في الانتظار. وإذا لم توجد تذكرة تظهر حالة فارغة تدعو المواطن إلى الانضمام من الدليل، ويبقى زر إلغاء الانتظار متاحاً ما دام الدور نشطاً ولم يُستدعَ.")
    figure(doc, UI / "ticket.png", 7.2, "شكل (4.4): واجهة التذكرة والترتيب")

    heading(doc, "5.2.4 الإشعارات")
    body(doc, "تجمع الشاشة ما أُرسل إلى المستخدم: تأكيد حجز الدور، وتنبيه أن الدور حان، وتنبيه أن المستخدم هو التالي. كل بطاقة تعرض العنوان والنص والوقت، وأيقونة باللون الأخضر للحجز أو الذهبي للاقتراب والاستدعاء. ويوجد زر تحديث لإعادة الجلب. هذه الشاشة هي السجل المحلي، بينما يصل الإشعار نفسه إلى الجهاز عبر FCM عندما تكون خدمة الإرسال مهيأة.")
    figure(doc, UI / "notifications.png", 7.2, "شكل (4.5): واجهة الإشعارات")

    heading(doc, "6.2.4 الملف الشخصي")
    body(doc, "تعرض الشاشة الاسم والدور. في الحساب التجريبي يظهر مواطن تجريبي بدور مواطن. ويمكن تعديل الاسم والهاتف وحفظهما، وتغيير كلمة المرور بعد إدخال الحالية والجديدة، وتسجيل الخروج. الخروج يمسح رمزي الجلسة محلياً ويعيد المستخدم إلى شاشة الدخول.")
    figure(doc, UI / "profile.png", 7.2, "شكل (4.6): واجهة الملف الشخصي")

    heading(doc, "7.2.4 واجهات التشغيل والإدارة")
    body(doc, "بالإضافة إلى مسار المواطن، نُفذت شاشات التشغيل والإدارة داخل التطبيق نفسه وتظهر حسب الدور بعد الدخول. شاشة الموظف تعرض خدمات مؤسسته ثم قائمة المنتظرين، ومنها الاستدعاء والإنهاء والتخطي والإبلاغ عن التأخير، مع فتح شاشة العرض العامة للقاعة. وشاشات مدير المؤسسة هي المؤشرات، والخدمات، والموظفون، والإعلانات، والدوام، إلى جانب حسابه. وشاشات الإدارة المركزية هي المؤسسات، والتقارير، والسجل، والمراقبة، والحساب. المنع على مستوى الواجهة تجربة استخدام فقط، والمنع الملزم يبقى في الخادم على كل مسار.")

    heading(doc, "3.4 خاتمة الفصل")
    body(doc, "أصبح المسار الأساسي قابلاً للاستخدام من الهاتف: دخول، واختيار مؤسسة، ورؤية خدماتها وإعلاناتها، وأخذ دور، ومتابعة رقمه وترتيبه ووقته، واستلام أثر ذلك في الإشعارات، وإدارة الحساب والخروج. وارتبطت هذه الشاشات بخادم يتحقق من الدور ويحسب الترتيب ويبث التغيير. وتكاملت معها شاشات الموظف ومدير المؤسسة والإدارة المركزية لإكمال دورة العمل التي رُسمت في التحليل.")


def chapter_five(doc: Document) -> None:
    page_break(doc)
    heading(doc, "الفصل الخامس", center=True)
    heading(doc, "مرحلة الاختبار", center=True)
    heading(doc, "1.5 مقدمة")
    body(doc, "الاختبار هنا يتحقق من أن السلوك الذي حُدّد في المتطلبات يظهر فعلاً في التطبيق والخادم. اعتُمد مستويان: اختبار وظيفي لمسار المواطن على الواجهة، وقياس استجابة لمسار صحة الخادم على الجهاز المحلي. لم يُبنَ الاختبار ليكون تجربة حمل إنتاجية، بل ليؤكد أن المسار الأساسي يعمل وأن الخادم يجيب في زمن قصير عندما يكون الطلب خفيفاً.")

    heading(doc, "2.5 الاختبار الوظيفي")
    body(doc, "نُفّذ المسار على تطبيق دورك في المتصفح وهو متصل بالخادم المحلي، وبحساب المواطن التجريبي. رُوقبت النتيجة على الشاشة لا على وصف الشيفرة وحده.")
    table(
        doc,
        ["السيناريو", "ما تم تنفيذه", "النتيجة المشاهدة"],
        [
            ["تسجيل الدخول", "فتح شاشة دورك وإدخال هاتف المواطن التجريبي وكلمة المرور.", "الانتقال من شاشة الدخول إلى دليل المؤسسات."],
            ["الدليل", "استعراض البطاقات والمرشحات والإعلانات.", "ظهور المؤسسات مع ساعات العمل وشارة مفتوح ونص الإعلان."],
            ["تفاصيل الخدمة", "فتح مركز الخدمات الحكومية بطرابلس.", "ظهور العنوان والحالة والإعلانات وأزرار خذ دوراً."],
            ["التذكرة", "الانضمام ثم فتح تذكرتي.", "رقم الدور 1 لخدمة إصدار وثائق، والحالة في الانتظار، والوقت المتوقع ظاهر."],
            ["الإشعارات", "فتح شاشة الإشعارات.", "ظهور إشعار حجز الدور وإشعارات الاقتراب والاستدعاء مع الوقت."],
            ["الملف والخروج", "فتح حسابي.", "ظهور الاسم والدور، وحقول التعديل، وزر تسجيل الخروج."],
            ["منع الدور المكرر", "طلب انضمام ثانٍ والحساب يملك دوراً نشطاً.", "رفض الخادم برمز ACTIVE_TICKET_EXISTS ورسالة عربية تطلب إنهاء الدور أو إلغاءه."],
        ],
        "جدول (5.1): نتائج الاختبار الوظيفي لمسار المواطن",
    )
    body(doc, "الرسالة العربية المرافقة لرفض الدور المكرر هي: لديك دور نشط بالفعل، أنهه أو ألغه قبل الانضمام لطابور آخر. وهذا يطابق متطلب منع أكثر من دور نشط للمواطن نفسه.")

    heading(doc, "2.5.1 استجابة الواجهة الخلفية")
    body(doc, "قِيس مسار الصحة GET /health على الخادم المحلي http://127.0.0.1:8000 بمئة طلب متتابعة من الجهاز نفسه. الهدف معرفة أن العملية تعمل وأن الزمن المحلي منخفض، لا استنتاج سعة إنتاجية. SQLite والخادم يعملان بعملية واحدة، والقياس لم يشمل تسجيل الدخول ولا الانضمام ولا الإشعار.")
    table(
        doc,
        ["المؤشر", "القيمة"],
        [
            ["المسار", "GET /health"],
            ["عدد الطلبات", "100"],
            ["عدد الإخفاقات", "0"],
            ["المدة الكلية", "0.30 ثانية"],
            ["المعدل", "328 طلباً في الثانية"],
            ["أقل زمن", "0.6 ميلي ثانية"],
            ["الوسيط", "0.7 ميلي ثانية"],
            ["الشريحة 95", "16.5 ميلي ثانية"],
            ["أعلى زمن", "29.8 ميلي ثانية"],
            ["المتوسط", "3.0 ميلي ثانية"],
        ],
        "جدول (5.2): استجابة مسار الصحة على الجهاز المحلي",
    )
    body(doc, "النتيجة المناسبة لهذا القياس أن المسار يجيب، وأن الوسيط أقل من ميلي ثانية واحدة على الجهاز المحلي. لا يُستنتج منها سلوك الخادم تحت عشرات المستخدمين المتزامنين، ولا زمن تسجيل الدخول الذي يتضمن التحقق من كلمة المرور. توسيع القياس لاحقاً يكون بأداة حمل على مسارات الدخول والدليل والانضمام بعد نقل القاعدة إلى محرك يتحمل كتاباً متزامنين.")

    heading(doc, "3.5 اختبار الواجهة")
    body(doc, "واجهة Flutter تُراجع على ثلاثة مستويات مكمّلة للاختبار اليدوي. اختبار الوحدة يفحص قراراً خالصاً مثل صلاحية المسار لكل دور. واختبار الودجت يفحص أن شاشة الدخول تُبنى وتعرض حقولها. واختبار المسار اليدوي، وهو ما نُفّذ في هذا الفصل، يفحص الرحلة كاملة مع الخادم الحقيقي. يوجد في المشروع اختبار لوحدة صلاحيات المسارات واختبار ودجت للتطبيق، وهما خط الدفاع السريع عند تعديل التنقل أو الشاشات. [4]")

    heading(doc, "4.5 بيئة الاختبار")
    bullet(doc, "الخادم: FastAPI على Python عبر Uvicorn، بعنوان 127.0.0.1 والمنفذ 8000، وبعملية عاملة واحدة.")
    bullet(doc, "قاعدة البيانات: SQLite في ملف qms.db، مع بيانات تجريبية للمؤسسات الأربع الأدوار.")
    bullet(doc, "التطبيق: Flutter Web على المنفذ 8090، بعرض هاتف، والنصوص عربية والاتجاه من اليمين إلى اليسار.")
    bullet(doc, "الحساب المستخدم في اللقطات: مواطن تجريبي ضمن البيانات الأولية للمشروع.")
    bullet(doc, "التوثيق التفاعلي للمسارات متاح على /docs لمراجعة عقد كل مسار أثناء الاختبار.")

    heading(doc, "5.5 خاتمة الفصل")
    body(doc, "اجتاز المسار الأساسي الفحص البصري: الدخول، والدليل، وتفاصيل المؤسسة، وتذكرة برقم وترتيب ووقت وحالة، والإشعارات، والملف الشخصي. ورفض الخادم الانضمام المكرر برسالة عربية ورمز واضح. وأجاب مسار الصحة عن مئة طلب من غير إخفاق وبمتوسط ثلاثة ميلي ثانية على الجهاز المحلي.")
    body(doc, "وبذلك تكون المنظومة جاهزة للعرض الأكاديمي وللاستخدام التجريبي داخل مؤسسة واحدة على خادم محلي. التوسعة التالية هي قياس الحمل على مسارات الكتابة، ثم نقل التخزين عند الحاجة إلى محرك يخدم أكثر من كاتب، من غير تغيير شاشات دورك ولا أسماء المسارات.")


def references(doc: Document) -> None:
    page_break(doc)
    heading(doc, "المراجع", center=True)
    items = [
        "[1] IEEE. (2020). Mobile-Augmented Smart Queue Management System for Hospitals. Proceedings of the IEEE Symposium on Computer-Based Medical Systems. https://doi.org/10.1109/cbms49503.2020.00086",
        "[2] Design and Implementation of Electronic Queue System at Walenrang Health Center for Service Optimization. Brilliance: Research of Artificial Intelligence. https://jurnal.itscience.org/index.php/brilliance/article/view/6929",
        "[3] A Simulation of Mobile-Based Bank Teller Application for Managing Waiting Time of Customers. (2023). Journal of Computer Science. https://doi.org/10.3844/jcssp.2023.315.325",
        "[4] Google. Flutter documentation. https://flutter.dev",
        "[5] Ramírez, S. FastAPI documentation. https://fastapi.tiangolo.com",
        "[6] SQLite Consortium. SQLite documentation. https://www.sqlite.org/docs.html",
        "[7] Jones, M., Bradley, J., & Sakimura, N. (2015). JSON Web Token (JWT), RFC 7519. https://datatracker.ietf.org/doc/html/rfc7519",
        "[8] Google. Firebase Cloud Messaging documentation. https://firebase.google.com/docs/cloud-messaging",
        "[9] Fette, I., & Melnikov, A. (2011). The WebSocket Protocol, RFC 6455. https://datatracker.ietf.org/doc/html/rfc6455",
        "[10] Object Management Group. (2017). Unified Modeling Language (UML), Version 2.5.1. https://www.omg.org/spec/UML",
        "[11] Pressman, R. S., & Maxim, B. R. (2019). Software Engineering: A Practitioner's Approach (9th ed.). McGraw-Hill Education.",
    ]
    for item in items:
        paragraph = doc.add_paragraph()
        _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=2, after=6)
        add_text(paragraph, item, 12, english_size=12)


if __name__ == "__main__":
    build()
