# -*- coding: utf-8 -*-
"""دليل عربي مبسّط يشرح جداول قاعدة بيانات نظام دورك للمبتدئين."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

OUTPUT = Path(__file__).resolve().parent.parent / "شرح_جداول_قاعدة_البيانات.docx"

TEAL = "0F5C6B"
TEAL_SOFT = "E7F1F3"
SAND = "F7F4EE"
BLACK = RGBColor(0x1A, 0x1A, 0x1A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TABLE_WIDTH = 10080
TOKEN = re.compile(
    r"("
    r"\d{4}-\d{2}-\d{2}(?:\s+\d{2}:\d{2})?"
    r"|#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})"
    r"|\d{1,2}:\d{2}"
    r"|\d+(?:\.\d+)*\.?"
    r"|[A-Za-z][A-Za-z0-9_\-./:+#]*"
    r")"
)
ARABIC = re.compile(r"[\u0600-\u06FF]")

_bookmark_seq = 0
_used_bookmarks: set[str] = set()
_requested_bookmarks: list[str] = []


@dataclass(frozen=True)
class Column:
    name: str
    meaning: str
    example: str
    required: str


@dataclass(frozen=True)
class Chapter:
    bookmark: str
    heading: str
    summary: str
    why: str
    columns: tuple[Column, ...]
    example: tuple[tuple[str, str], ...]
    links: tuple[str, ...]
    note: str = ""


def _rfonts(run, name: str = "Arial") -> None:
    r_pr = run._element.get_or_add_rPr()
    fonts = r_pr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        r_pr.append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), name)


def _mark_rtl(run, *, arabic: bool) -> None:
    r_pr = run._element.get_or_add_rPr()
    rtl = r_pr.find(qn("w:rtl"))
    if rtl is None:
        rtl = OxmlElement("w:rtl")
        r_pr.append(rtl)
    rtl.set(qn("w:val"), "1" if arabic else "0")
    lang = r_pr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        r_pr.append(lang)
    lang.set(qn("w:val"), "ar-SA" if arabic else "en-US")
    lang.set(qn("w:bidi"), "ar-SA")


def _size(run, points: int, bold: bool, color: RGBColor = BLACK, *, arabic: bool = True) -> None:
    run.bold = bold
    run.font.size = Pt(points)
    run.font.color.rgb = color
    run.font.name = "Arial"
    _rfonts(run)
    r_pr = run._element.get_or_add_rPr()
    for tag in ("w:sz", "w:szCs"):
        node = r_pr.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            r_pr.append(node)
        node.set(qn("w:val"), str(points * 2))
    _mark_rtl(run, arabic=arabic)


def _paragraph_format(paragraph, *, align, before=0, after=6, center=False, tight=False) -> None:
    fmt = paragraph.paragraph_format
    if tight:
        fmt.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        fmt.line_spacing = 1.15
    else:
        fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else align
    p_pr = paragraph._p.get_or_add_pPr()
    bidi = p_pr.find(qn("w:bidi"))
    if bidi is None:
        bidi = OxmlElement("w:bidi")
        p_pr.append(bidi)
    bidi.set(qn("w:val"), "1")


def add_text(paragraph, text: str, size: int, bold: bool = False, color: RGBColor = BLACK) -> None:
    for part in TOKEN.split(text):
        if not part:
            continue
        arabic = bool(ARABIC.search(part))
        shown = part if arabic else f"\u200e{part}\u200e"
        run = paragraph.add_run(shown)
        _size(run, size, bold, color, arabic=arabic)


def body(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=2, after=6)
    add_text(paragraph, text, 14)


def bullet(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=0, after=2)
    add_text(paragraph, "•  " + text, 14)


def heading(doc: Document, text: str, bookmark: str | None = None) -> None:
    paragraph = doc.add_paragraph()
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=14, after=6)
    add_text(paragraph, text, 16, bold=True, color=RGBColor(0x0F, 0x3A, 0x45))
    p_pr = paragraph._p.get_or_add_pPr()
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), TEAL)
    border.append(bottom)
    p_pr.append(border)
    if bookmark:
        add_bookmark(paragraph, bookmark)


def add_bookmark(paragraph, name: str) -> None:
    global _bookmark_seq
    if name in _used_bookmarks:
        raise ValueError(f"إشارة مكررة: {name}")
    _used_bookmarks.add(name)
    _bookmark_seq += 1
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(_bookmark_seq))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(_bookmark_seq))
    properties = paragraph._p.find(qn("w:pPr"))
    if properties is not None:
        properties.addnext(start)
    else:
        paragraph._p.insert(0, start)
    paragraph._p.append(end)


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def _cell_width(cell, width: int) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = OxmlElement("w:tcW")
    tc_w.set(qn("w:w"), str(width))
    tc_w.set(qn("w:type"), "dxa")
    tc_pr.append(tc_w)
    v_align = OxmlElement("w:vAlign")
    v_align.set(qn("w:val"), "center")
    tc_pr.append(v_align)


def _prepare_table(doc: Document, rows: int, cols: int, *, borders: bool = True) -> object:
    grid = doc.add_table(rows=rows, cols=cols)
    grid.alignment = WD_TABLE_ALIGNMENT.RIGHT
    grid.autofit = False
    tbl_pr = grid._tbl.tblPr
    bidi = OxmlElement("w:bidiVisual")
    bidi.set(qn("w:val"), "1")
    tbl_pr.insert(0, bidi)
    table_jc = OxmlElement("w:jc")
    table_jc.set(qn("w:val"), "right")
    tbl_pr.append(table_jc)
    table_width = OxmlElement("w:tblW")
    table_width.set(qn("w:w"), str(TABLE_WIDTH))
    table_width.set(qn("w:type"), "dxa")
    tbl_pr.append(table_width)
    border_box = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        if borders:
            node.set(qn("w:val"), "single")
            node.set(qn("w:sz"), "4")
            node.set(qn("w:color"), "D0D7DE")
        else:
            node.set(qn("w:val"), "nil")
        border_box.append(node)
    tbl_pr.append(border_box)
    return grid


def _write_cell(cell, text: str, *, header: bool = False, fill: str | None = None) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    _paragraph_format(
        paragraph,
        align=WD_ALIGN_PARAGRAPH.RIGHT,
        before=1,
        after=1,
        tight=True,
    )
    add_text(paragraph, text, 12, bold=header, color=WHITE if header else BLACK)
    if header:
        shade(cell, TEAL)
    elif fill:
        shade(cell, fill)


def data_table(doc: Document, headers: list[str], rows: list[list[str]], widths: tuple[int, ...]) -> None:
    grid = _prepare_table(doc, 1 + len(rows), len(headers))
    for index, header in enumerate(headers):
        _write_cell(grid.rows[0].cells[index], header, header=True)
        _cell_width(grid.rows[0].cells[index], widths[index])
    for row_index, row in enumerate(rows):
        fill = SAND if row_index % 2 else None
        for col_index, value in enumerate(row):
            _write_cell(grid.rows[row_index + 1].cells[col_index], value, fill=fill)
            _cell_width(grid.rows[row_index + 1].cells[col_index], widths[col_index])
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def callout(doc: Document, title: str, text: str) -> None:
    grid = _prepare_table(doc, 1, 1)
    cell = grid.rows[0].cells[0]
    cell.text = ""
    shade(cell, TEAL_SOFT)
    _cell_width(cell, TABLE_WIDTH)
    title_p = cell.paragraphs[0]
    _paragraph_format(title_p, align=WD_ALIGN_PARAGRAPH.RIGHT, before=2, after=1, tight=True)
    add_text(title_p, title, 13, bold=True, color=RGBColor(0x0F, 0x5C, 0x6B))
    body_p = cell.add_paragraph()
    _paragraph_format(body_p, align=WD_ALIGN_PARAGRAPH.RIGHT, before=0, after=2, tight=True)
    add_text(body_p, text, 13)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _pageref(paragraph, bookmark: str) -> None:
    _requested_bookmarks.append(bookmark)
    run = paragraph.add_run()
    _size(run, 12, False, arabic=False)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" PAGEREF {bookmark} \\h "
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
    grid = _prepare_table(doc, 1 + len(entries), 3)
    widths = (900, 7380, 1800)
    for index, header in enumerate(["ت", "الموضوع", "الصفحة"]):
        _write_cell(grid.rows[0].cells[index], header, header=True)
        _cell_width(grid.rows[0].cells[index], widths[index])
    for row_index, (bookmark, title) in enumerate(entries, start=1):
        fill = SAND if row_index % 2 == 0 else None
        _write_cell(grid.rows[row_index].cells[0], str(row_index), fill=fill)
        _write_cell(grid.rows[row_index].cells[1], title, fill=fill)
        page_cell = grid.rows[row_index].cells[2]
        page_cell.text = ""
        if fill:
            shade(page_cell, fill)
        paragraph = page_cell.paragraphs[0]
        _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.CENTER, before=1, after=1, center=True, tight=True)
        _pageref(paragraph, bookmark)
        for cell, width in zip(grid.rows[row_index].cells, widths):
            _cell_width(cell, width)
    doc.add_paragraph()


def _page_field(paragraph) -> None:
    run = paragraph.add_run()
    _size(run, 11, True, RGBColor(0x0F, 0x5C, 0x6B), arabic=False)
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


def configure_document(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(14)
    p_pr = normal.element.get_or_add_pPr()
    bidi = OxmlElement("w:bidi")
    bidi.set(qn("w:val"), "1")
    p_pr.append(bidi)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "right")
    p_pr.append(jc)
    settings = doc.settings.element
    theme = settings.find(qn("w:themeFontLang"))
    if theme is None:
        theme = OxmlElement("w:themeFontLang")
        settings.append(theme)
    theme.set(qn("w:val"), "ar-SA")
    theme.set(qn("w:bidi"), "ar-SA")
    theme.set(qn("w:eastAsia"), "ar-SA")


def footer(section) -> None:
    footer_part = section.footer
    footer_part.is_linked_to_previous = False
    paragraph = footer_part.paragraphs[0]
    _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.RIGHT, before=0, after=0, tight=True)
    _page_field(paragraph)
    add_text(paragraph, "    شرح جداول قاعدة البيانات  —  تطبيق دورك", 11, color=RGBColor(0x0F, 0x5C, 0x6B))
    section.different_first_page_header_footer = True


def cover(doc: Document) -> None:
    banner = _prepare_table(doc, 4, 1, borders=False)
    lines = [
        (12, False, "دليل تعليمي للمبتدئين"),
        (26, True, "شرح جداول قاعدة البيانات"),
        (16, False, "نظام إدارة الطوابير الإلكتروني الموحد"),
        (14, False, "تطبيق دورك"),
    ]
    for index, (size, bold, text) in enumerate(lines):
        cell = banner.rows[index].cells[0]
        cell.text = ""
        shade(cell, TEAL if index < 3 else "0B3E49")
        _cell_width(cell, TABLE_WIDTH)
        paragraph = cell.paragraphs[0]
        _paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=6, center=True, tight=True)
        add_text(paragraph, text, size, bold=bold, color=WHITE)
    spacer = doc.add_paragraph()
    _paragraph_format(spacer, align=WD_ALIGN_PARAGRAPH.RIGHT, before=10, after=4)
    body(
        doc,
        "هذا الدليل يشرح الجداول التسعة التي يحفظ فيها النظام بياناته. كل جدول له صفحة واضحة: ماذا يحفظ، ماذا يعني كل عمود، مثال على صف واحد، وكيف يتصل ببقية الجداول.",
    )
    body(
        doc,
        "الأمثلة كلها مبنية على قصة واحدة: مواطن اسمه أحمد سالم يأخذ دوراً في بلدية الزاوية لاستخراج شهادة ميلاد، والموظفة سارة علي هي من تنهي خدمته.",
    )
    data_table(
        doc,
        ["ما ستتعلمه", "بأسلوب مباشر"],
        [
            ["قراءة أي جدول", "صف يعني حالة واحدة، وعمود يعني معلومة واحدة"],
            ["المفاتيح", "رقم الصف، والرقم الذي يشير إلى جدول آخر، والقيمة التي لا تتكرر"],
            ["الجداول التسعة", "من المستخدم والمؤسسة حتى التذكرة والإشعار وسجل العمليات"],
            ["ما لا يُخزَّن", "الترتيب والوقت المتوقع يُحسبان عند الطلب"],
        ],
        (3200, 6880),
    )
    body(doc, "الجداول التسعة في هذا الدليل:")
    data_table(
        doc,
        ["البيانات الأساسية", "دور المواطن", "ما حول الدور"],
        [
            ["المستخدمون", "التذاكر", "الأجهزة"],
            ["المؤسسات", "تعيين الموظفين", "سجل الإشعارات"],
            ["أنواع الخدمة", "إعلانات المؤسسة", "سجل العمليات"],
        ],
        (3360, 3360, 3360),
    )


CONTENTS = [
    ("sec_how", "1. كيف تقرأ هذا الدليل"),
    ("sec_what", "2. ما الجدول؟"),
    ("sec_keys", "3. ثلاثة مفاتيح"),
    ("sec_common", "4. عمودان موجودان في كل الجداول"),
    ("sec_map", "5. خريطة الجداول التسعة"),
    ("sec_users", "6. المستخدمون"),
    ("sec_institutions", "7. المؤسسات"),
    ("sec_services", "8. أنواع الخدمة"),
    ("sec_tickets", "9. التذاكر"),
    ("sec_staff", "10. تعيين الموظفين"),
    ("sec_announcements", "11. إعلانات المؤسسة"),
    ("sec_devices", "12. الأجهزة"),
    ("sec_notifications", "13. سجل الإشعارات"),
    ("sec_audit", "14. سجل العمليات"),
    ("sec_story", "15. قصة تذكرة من أولها إلى آخرها"),
    ("sec_values", "16. قاموس القيم الجاهزة"),
    ("sec_missing", "17. أشياء يبحث عنها المبتدئ ولا يجدها عموداً"),
    ("sec_faq", "18. أسئلة تتكرر"),
    ("sec_card", "19. بطاقة مراجعة سريعة"),
]


def front_contents(doc: Document) -> None:
    doc.add_page_break()
    heading(doc, "المحتويات", "sec_contents")
    body(doc, "كل موضوع في الجدول التالي عنوان مستقل. رقم الصفحة يوصلك إليه مباشرة.")
    index_table(doc, CONTENTS)


def concepts(doc: Document) -> None:
    doc.add_page_break()
    heading(doc, "1. كيف تقرأ هذا الدليل", "sec_how")
    bullet(doc, "ابدأ بهذا الفصل حتى تصبح كلمات «صف» و«عمود» و«مفتاح» مألوفة.")
    bullet(doc, "ثم خذ الجداول بالترتيب من المستخدم حتى سجل العمليات.")
    bullet(doc, "إذا أردت الصورة الكاملة دفعة واحدة، اقرأ قصة التذكرة في الفصل 15.")
    bullet(doc, "القاموس في الفصل 16 يجمع المعاني الجاهزة مثل حالة التذكرة ونوع المؤسسة.")
    callout(
        doc,
        "قاعدة القراءة",
        "إذا فهمت جدولاً واحداً فقد فهمت طريقة بقية الجداول: اسم الجدول يخبرك بمن يتحدث، وكل عمود يسأل سؤالاً واحداً عن ذلك الشخص أو ذلك الدور.",
    )

    heading(doc, "2. ما الجدول؟", "sec_what")
    body(doc, "الجدول دفتر منظم. كل صف فيه حالة واحدة، وكل عمود معلومة ثابتة عن تلك الحالة.")
    body(doc, "جدول المستخدمين مثلاً: الصف هو شخص واحد، والأعمدة هي اسمه ورقمه ودوره. إضافة مواطن جديد تعني إضافة صف، وتغيير اسمه تعني تعديل خانة في ذلك الصف.")
    data_table(
        doc,
        ["الفكرة", "في الحياة", "في قاعدة البيانات"],
        [
            ["الجدول", "دفتر الحضور", "users أو tickets"],
            ["الصف", "سطر لشخص واحد", "أحمد سالم"],
            ["العمود", "خانة الاسم أو الرقم", "full_name أو phone"],
            ["القيمة", "ما كُتب داخل الخانة", "0910000001"],
        ],
        (2200, 3940, 3940),
    )
    body(doc, "النظام يحفظ هذه الدفاتر معاً في قاعدة SQLite. الملف واحد، وداخله الجداول التسعة والعلاقات التي تربطها.")

    heading(doc, "3. ثلاثة مفاتيح", "sec_keys")
    body(doc, "ثلاث كلمات تكفي لقراءة العلاقات بين الجداول.")
    data_table(
        doc,
        ["الاسم", "معناه للمبتدئ", "مثال من دورك"],
        [
            ["المفتاح الأساسي", "رقم الصف، لا يتكرر داخل جدوله، وبه نشير إلى هذا الصف من أي مكان", "users.id = 15 يعني أحمد"],
            ["المفتاح الأجنبي", "عمود يحفظ رقم صف من جدول آخر، حتى لا نعيد كتابة كل بياناته", "tickets.user_id = 15 يشير إلى أحمد"],
            ["القيد الفريد", "قاعدة تمنع تكرار مجموعة قيم، حتى لو أُرسل الطلب مرتين في اللحظة نفسها", "رقم الهاتف لا يتكرر، ورقم التذكرة لا يتكرر داخل الخدمة في اليوم نفسه"],
        ],
        (2200, 4200, 3680),
    )
    callout(
        doc,
        "عند الحذف",
        "إذا حُذفت المؤسسة تُحذف معها خدماتها وتذاكرها وإعلاناتها وحسابات منسوبيها. إذا حُذف الموظف الذي أنهى خدمة تبقى التذكرة وتُفرَّغ خانة الموظف. سجل العمليات يبقى بعد حذف المؤسسة، ويحتفظ باسم من نفّذ الإجراء.",
    )

    heading(doc, "4. عمودان موجودان في كل الجداول", "sec_common")
    body(doc, "كل الجداول التسعة تحمل عمودين زمنيين، لذلك لن أكرر شرحهما داخل كل جدول.")
    data_table(
        doc,
        ["العمود", "المعنى", "متى يتغير"],
        [
            ["created_at", "لحظة إنشاء الصف", "تُكتب مرة عند الإضافة"],
            ["updated_at", "لحظة آخر تعديل على الصف", "تتجدد كلما تغيّرت بيانات الصف"],
        ],
        (2400, 4200, 3480),
    )
    body(doc, "الوقت يُحفظ بالتوقيت العالمي مع المنطقة الزمنية، حتى يبقى ترتيب الأحداث واضحاً إذا اختلفت ساعات الأجهزة.")


def map_chapter(doc: Document) -> None:
    doc.add_page_break()
    heading(doc, "5. خريطة الجداول التسعة", "sec_map")
    body(doc, "اقرأ هذه الخريطة مرة واحدة قبل التفاصيل. كل سطر جدول، والجملة التي بجانبه هي وظيفته كاملة.")
    data_table(
        doc,
        ["الجدول", "يحفظ", "يرتبط بـ"],
        [
            ["users", "كل شخص يدخل التطبيق", "مؤسسة الموظف أو المدير"],
            ["institutions", "الجهات التي تقدّم الخدمة", "مستخدميها وخدماتها وإعلاناتها"],
            ["service_types", "خدمات كل مؤسسة", "المؤسسة وتذاكرها"],
            ["tickets", "دور كل مواطن", "الخدمة والمؤسسة والمواطن والموظف"],
            ["staff_assignments", "أي موظف يعمل على أي خدمة", "المستخدم ونوع الخدمة"],
            ["institution_announcements", "عروض المؤسسة وتنبيهاتها", "المؤسسة"],
            ["devices", "هواتف المستخدم التي تستقبل الإشعار", "المستخدم"],
            ["notification_logs", "الإشعارات التي أُرسلت", "المستخدم"],
            ["audit_logs", "أثر عمليات الإدارة", "اسم المنفّذ، ويبقى بعد حذف المؤسسة"],
        ],
        (2800, 3640, 3640),
    )
    callout(
        doc,
        "ترتيبان آخران",
        "التقارير تُحسب من التذاكر والمؤسسات، ولها ميزة في النظام من غير جدول خاص. التحديث اللحظي عبر WebSocket يبقى في ذاكرة الخادم، ولا يُكتب في جدول.",
    )


SHARED = (
    Column("created_at", "لحظة إنشاء الصف", "2026-03-01 09:00", "مطلوب"),
    Column("updated_at", "لحظة آخر تعديل", "2026-03-01 09:10", "مطلوب"),
)


CHAPTERS: tuple[Chapter, ...] = (
    Chapter(
        "sec_users",
        "6. المستخدمون  users",
        "صف واحد هنا يعني شخصاً واحداً يستطيع تسجيل الدخول: مواطناً أو موظفاً أو مدير مؤسسة أو مديراً مركزياً.",
        "النظام يحتاج أن يعرف من يطلب الدور، ومن يستدعي المواطن، ومن يدير المؤسسة. هذه الهوية تُحفظ مرة واحدة، وبقية الجداول تشير إلى رقمها.",
        (
            Column("id", "رقم الشخص داخل النظام", "15", "مطلوب"),
            Column("full_name", "الاسم الظاهر في الشاشات", "أحمد سالم", "مطلوب"),
            Column("phone", "رقم الهاتف، وهو اسم الدخول، ولا يتكرر", "0910000001", "مطلوب"),
            Column("password_hash", "كلمة المرور بعد تجزئتها بـ bcrypt، والنص الأصلي لا يُحفظ", "نص مجزّأ", "مطلوب"),
            Column("role", "دور الحساب، وقيمه في الفصل 16", "citizen", "مطلوب"),
            Column("is_active", "الحساب مسموح له بالدخول", "نعم", "مطلوب"),
            Column("institution_id", "مؤسسة الموظف أو مديرها. المواطن والمدير المركزي بلا مؤسسة", "فارغ", "اختياري"),
            *SHARED,
        ),
        (
            ("full_name", "أحمد سالم"),
            ("phone", "0910000001"),
            ("role", "citizen"),
            ("institution_id", "فارغ"),
            ("is_active", "نعم"),
        ),
        (
            "الموظف ومدير المؤسسة يحملان رقم مؤسستهما، فيظهران ضمن أعضائها.",
            "التذكرة تشير إلى المواطن في user_id وإلى الموظف في served_by_id.",
            "الجهاز وسجل الإشعار وسجل العملية يشيرون إلى رقم المستخدم نفسه.",
        ),
        "إيقاف الحساب يتم بجعل is_active قيمتها لا. الصف يبقى، والدخول يتوقف.",
    ),
    Chapter(
        "sec_institutions",
        "7. المؤسسات  institutions",
        "صف واحد يعني جهة واحدة تظهر في دليل التطبيق، مثل بلدية أو مصرف أو مستشفى.",
        "المواطن يختار المؤسسة أولاً ثم يختار خدمتها. هذا الجدول يحفظ بطاقة التعريف: الاسم والعنوان وساعات العمل والتصنيف.",
        (
            Column("id", "رقم المؤسسة", "3", "مطلوب"),
            Column("name", "اسم الجهة، ولا يتكرر في النظام", "بلدية الزاوية", "مطلوب"),
            Column("address", "العنوان الذي يراه المواطن", "الزاوية، شارع الاستقلال", "مطلوب"),
            Column("description", "نبذة قصيرة عن الجهة", "خدمات شهادات وقيد", "اختياري"),
            Column("category", "تصنيف الدليل: بلدية، مصرف، صحة، اتصالات، جهة حكومية", "municipality", "مطلوب"),
            Column("opens_at", "ساعة بداية الدوام", "08:00", "مطلوب"),
            Column("closes_at", "ساعة نهاية الدوام", "14:00", "مطلوب"),
            Column("is_active", "المؤسسة ظاهرة ويمكن العمل عليها", "نعم", "مطلوب"),
            Column("logo_url", "رابط شعار الجهة", "رابط صورة", "اختياري"),
            Column("accent_color", "لون مميز بصيغة ست خانات", "#0F5C6B", "اختياري"),
            *SHARED,
        ),
        (
            ("name", "بلدية الزاوية"),
            ("category", "municipality"),
            ("opens_at", "08:00"),
            ("closes_at", "14:00"),
            ("is_active", "نعم"),
        ),
        (
            "خدمات المؤسسة وإعلاناتها وحسابات منسوبيها تحمل institution_id.",
            "حذف المؤسسة يحذف هذه التوابع معها.",
            "سجل العمليات يحفظ رقم المؤسسة كنص رقمي فقط، حتى يبقى السطر بعد الحذف.",
        ),
    ),
    Chapter(
        "sec_services",
        "8. أنواع الخدمة  service_types",
        "صف واحد يعني خدمة واحدة داخل مؤسسة، مثل استخراج شهادة ميلاد أو دفع فاتورة.",
        "الطابور يُفتح على الخدمة لا على المؤسسة كلها. من هنا تُؤخذ مدة الخدمة المتوقعة، ومنها يُحسب وقت الانتظار.",
        (
            Column("id", "رقم الخدمة", "8", "مطلوب"),
            Column("institution_id", "المؤسسة صاحبة الخدمة", "3", "مطلوب"),
            Column("name", "اسم الخدمة. لا يتكرر داخل المؤسسة نفسها", "استخراج شهادة ميلاد", "مطلوب"),
            Column("description", "شرح قصير يظهر للمواطن", "إحضار دفتر العائلة", "اختياري"),
            Column("default_service_minutes", "متوسط دقائق خدمة شخص واحد", "8", "مطلوب"),
            Column("is_active", "الخدمة ظاهرة في التطبيق", "نعم", "مطلوب"),
            Column("queue_state", "قبول أدوار جديدة: مفتوح أو متوقف أو مغلق", "open", "مطلوب"),
            Column("capacity", "سقف عدد الأدوار إن وُضع حد", "فارغ", "اختياري"),
            *SHARED,
        ),
        (
            ("name", "استخراج شهادة ميلاد"),
            ("institution_id", "3"),
            ("default_service_minutes", "8"),
            ("queue_state", "open"),
        ),
        (
            "كل تذكرة تحمل service_type_id، فنعرف أي طابور انضم إليه المواطن.",
            "تعيين الموظف يربط المستخدم بهذه الخدمة.",
            "اسم الخدمة فريد داخل المؤسسة، ويجوز أن تتسمى خدمتان بالاسم نفسه في مؤسستين مختلفتين.",
        ),
        "الوقت المتوقع لا يُحفظ هنا. المعادلة: عدد من أمام المواطن × default_service_minutes.",
    ),
    Chapter(
        "sec_tickets",
        "9. التذاكر  tickets",
        "صف واحد يعني دوراً واحداً لمواطن واحد في خدمة واحدة في يوم واحد.",
        "هذا أهم جدول في النظام. منه يُعرف رقم الدور، وحالته، ومن صاحبه، ومن خدمه، ومتى استُدعي ومتى انتهى.",
        (
            Column("id", "رقم الصف الداخلي، وهو غير رقم التذكرة الظاهر", "240", "مطلوب"),
            Column("service_type_id", "الخدمة التي انضم إليها المواطن", "8", "مطلوب"),
            Column("institution_id", "المؤسسة، محفوظة هنا لتسريع عرض أدوارها", "3", "مطلوب"),
            Column("user_id", "المواطن صاحب الدور", "15", "مطلوب"),
            Column("served_by_id", "الموظف الذي تولى الخدمة", "22", "اختياري"),
            Column("ticket_number", "الرقم الذي يراه المواطن على الشاشة", "12", "مطلوب"),
            Column("service_date", "يوم هذا الطابور. غداً تبدأ الأرقام من جديد", "2026-03-01", "مطلوب"),
            Column("status", "مرحلة الدور: انتظار، استدعاء، خدمة، إنهاء، تخطي، إلغاء", "waiting", "مطلوب"),
            Column("called_at", "لحظة الاستدعاء", "فارغ حتى الاستدعاء", "اختياري"),
            Column("finished_at", "لحظة إنهاء الخدمة", "فارغ حتى الإنهاء", "اختياري"),
            *SHARED,
        ),
        (
            ("ticket_number", "12"),
            ("service_date", "2026-03-01"),
            ("status", "waiting"),
            ("user_id", "15"),
            ("served_by_id", "فارغ"),
        ),
        (
            "القيد الفريد يمنع تكرار الرقم 12 داخل الخدمة نفسها في اليوم نفسه.",
            "للمواطن تذكرة نشطة واحدة: انتظار أو استدعاء أو خدمة.",
            "حذف المواطن يحذف تذاكره. حذف الموظف يُبقي التذكرة ويفرغ served_by_id.",
        ),
        "الترتيب position ليس عموداً. يُحسب بعدد التذاكر المنتظرة أمام هذه التذكرة، ثم يُضاف واحد.",
    ),
    Chapter(
        "sec_staff",
        "10. تعيين الموظفين  staff_assignments",
        "صف واحد يعني أن هذا الموظف مكلَّف بهذه الخدمة.",
        "حساب الموظف يقول إنه يعمل في المؤسسة. هذا الجدول يحدد على أي شباك أو أي خدمة يقف. الموظف الواحد يمكن أن يُعيَّن على أكثر من خدمة.",
        (
            Column("id", "رقم التعيين", "5", "مطلوب"),
            Column("user_id", "رقم الموظف في جدول المستخدمين", "22", "مطلوب"),
            Column("service_type_id", "رقم الخدمة التي يعمل عليها", "8", "مطلوب"),
            *SHARED,
        ),
        (
            ("user_id", "22  —  سارة علي"),
            ("service_type_id", "8  —  استخراج شهادة ميلاد"),
        ),
        (
            "الزوج (الموظف، الخدمة) لا يتكرر، فالتعيين نفسه لا يُسجل مرتين.",
            "حذف الموظف أو حذف الخدمة يحذف صف التعيين.",
            "من هذا الجدول يعرف النظام أي طوابير يجوز للموظف استدعاء الدور منها.",
        ),
    ),
    Chapter(
        "sec_announcements",
        "11. إعلانات المؤسسة  institution_announcements",
        "صف واحد يعني رسالة تنشرها المؤسسة: عرضاً أو تنبيهاً أو خبر إغلاق.",
        "المواطن يرى هذه الرسائل في صفحة المؤسسة قبل أن يأخذ دوراً، فيعرف إن كان هناك عرض أو إن كان الدوام متوقفاً.",
        (
            Column("id", "رقم الإعلان", "4", "مطلوب"),
            Column("institution_id", "المؤسسة صاحبة الرسالة", "3", "مطلوب"),
            Column("title", "عنوان قصير", "إغلاق يوم الخميس", "مطلوب"),
            Column("body", "نص الرسالة", "الدوام يتوقف الخميس للصيانة", "مطلوب"),
            Column("kind", "نوع الرسالة: عرض أو تنبيه أو إغلاق", "closure", "مطلوب"),
            Column("is_active", "الرسالة ظاهرة الآن", "نعم", "مطلوب"),
            Column("is_pinned", "الرسالة مثبتة في الأعلى", "نعم", "مطلوب"),
            Column("starts_at", "بداية ظهورها", "2026-03-05 08:00", "اختياري"),
            Column("expires_at", "نهاية ظهورها", "2026-03-05 14:00", "اختياري"),
            *SHARED,
        ),
        (
            ("title", "إغلاق يوم الخميس"),
            ("kind", "closure"),
            ("is_pinned", "نعم"),
            ("institution_id", "3"),
        ),
        (
            "الإعلان يتبع المؤسسة، ويُحذف إذا حُذفت.",
            "ترك وقت البداية أو النهاية فارغاً يعني أن الظهور يعتمد على is_active.",
        ),
    ),
    Chapter(
        "sec_devices",
        "12. الأجهزة  devices",
        "صف واحد يعني جهازاً واحداً مسجلاً لاستقبال إشعار، والشخص الواحد قد يملك أكثر من جهاز.",
        "عندما يقترب دور أحمد يرسل الخادم الإشعار إلى رمز الجهاز. هذا الجدول يحفظ ذلك الرمز ويعرف إن كان الجهاز هاتفاً أو متصفحاً.",
        (
            Column("id", "رقم الجهاز في النظام", "9", "مطلوب"),
            Column("user_id", "صاحب الجهاز", "15", "مطلوب"),
            Column("fcm_token", "رمز Firebase الخاص بهذا الجهاز، ولا يتكرر", "رمز طويل", "مطلوب"),
            Column("platform", "نوع الجهاز: أندرويد أو آيفون أو متصفح", "android", "مطلوب"),
            Column("is_active", "الجهاز ما زال يستقبل الإشعارات", "نعم", "مطلوب"),
            *SHARED,
        ),
        (
            ("user_id", "15  —  أحمد سالم"),
            ("platform", "android"),
            ("is_active", "نعم"),
        ),
        (
            "حذف المستخدم يحذف أجهزته.",
            "إذا سجّل أحمد هاتفه ومتصفحه يظهر له صفان، ويصل الإشعار إلى الجهاز الفعّال.",
        ),
        "الرمز fcm_token مفتاح تسليم، ويُعامل كبيان خاص بالجهاز.",
    ),
    Chapter(
        "sec_notifications",
        "13. سجل الإشعارات  notification_logs",
        "صف واحد يعني إشعاراً واحداً بُني لمستخدم، سواء وصل أو بقي في السجل للمراجعة.",
        "هذا الجدول دفتر الصادر. منه نعرف ماذا أُرسل لأحمد، ولأي سبب، وهل سُجّل التسليم.",
        (
            Column("id", "رقم السجل", "31", "مطلوب"),
            Column("user_id", "المستلم", "15", "مطلوب"),
            Column("title", "عنوان الإشعار", "اقترب دورك", "مطلوب"),
            Column("body", "نص الإشعار", "تبقى 5 أشخاص قبل تذكرتك 12", "مطلوب"),
            Column("event", "سبب الإرسال، مثل اقتراب الدور", "turn_approaching", "مطلوب"),
            Column("is_delivered", "الإشعار سُلّم إلى مزود الإرسال", "نعم", "مطلوب"),
            *SHARED,
        ),
        (
            ("title", "اقترب دورك"),
            ("event", "turn_approaching"),
            ("user_id", "15"),
            ("is_delivered", "نعم"),
        ),
        (
            "السجل يشير إلى المستخدم، والجهاز الذي استلم الرسالة موجود في جدول الأجهزة.",
            "الإشعار الافتراضي عند اقتراب الدور يُرسل عندما يبقى أمام المواطن 5 أشخاص.",
            "حذف المستخدم يحذف سجل إشعاراته.",
        ),
    ),
    Chapter(
        "sec_audit",
        "14. سجل العمليات  audit_logs",
        "صف واحد يعني أثراً إدارياً واحداً: من فعل الفعل، وماذا فعل، وعلى أي مؤسسة.",
        "هذا دفتر لا يُمسح مع المؤسسة. إذا حُذفت بلدية الزاوية يبقى سطر يقول من أنشأها ومن حذفها.",
        (
            Column("id", "رقم الأثر", "18", "مطلوب"),
            Column("actor_id", "رقم المستخدم الذي نفّذ العملية", "1", "اختياري"),
            Column("actor_name", "اسم المنفّذ كما كان وقت العملية", "الإدارة المركزية", "مطلوب"),
            Column("action", "نوع العملية في كلمة قصيرة", "create_institution", "مطلوب"),
            Column("institution_id", "رقم المؤسسة المعنية، من غير ارتباط يحذف السجل", "3", "اختياري"),
            Column("summary", "جملة تشرح ماذا حدث", "إنشاء مؤسسة بلدية الزاوية", "مطلوب"),
            *SHARED,
        ),
        (
            ("actor_name", "الإدارة المركزية"),
            ("action", "create_institution"),
            ("summary", "إنشاء مؤسسة بلدية الزاوية"),
            ("institution_id", "3"),
        ),
        (
            "actor_id قد يصبح فارغاً إذا حُذف الحساب، ويبقى actor_name مقروءاً.",
            "institution_id هنا رقم فقط، عن قصد، حتى لا يختفي السجل مع المؤسسة.",
        ),
        "اكتب في summary جملة يفهمها شخص يعود إلى السجل بعد أشهر.",
    ),
)


def render_chapter(doc: Document, chapter: Chapter) -> None:
    heading(doc, chapter.heading, chapter.bookmark)
    callout(doc, "في جملة", chapter.summary)
    body(doc, chapter.why)
    body(doc, "أعمدة الجدول:")
    data_table(
        doc,
        ["العمود", "ماذا يعني؟", "مثال", "الحالة"],
        [[item.name, item.meaning, item.example, item.required] for item in chapter.columns],
        (2300, 4780, 1800, 1200),
    )
    body(doc, "مثال على صف واحد من قصة أحمد:")
    data_table(
        doc,
        ["العمود", "القيمة"],
        [[name, value] for name, value in chapter.example],
        (3600, 6480),
    )
    body(doc, "ارتباطه ببقية النظام:")
    for line in chapter.links:
        bullet(doc, line)
    if chapter.note:
        callout(doc, "لاحظ", chapter.note)


def story(doc: Document) -> None:
    doc.add_page_break()
    heading(doc, "15. قصة تذكرة من أولها إلى آخرها", "sec_story")
    body(doc, "الأرقام في هذه القصة هي أرقام المثال السابق: المؤسسة 3، الخدمة 8، أحمد 15، سارة 22، التذكرة الظاهرة رقم 12.")
    data_table(
        doc,
        ["الخطوة", "ماذا يحدث", "الجدول"],
        [
            ["1", "الإدارة المركزية تنشئ بلدية الزاوية", "institutions"],
            ["2", "مدير المؤسسة يضيف استخراج شهادة ميلاد بمدة 8 دقائق", "service_types"],
            ["3", "يُنشأ حساب سارة ويُربَط بهذه الخدمة", "users ثم staff_assignments"],
            ["4", "أحمد ينشئ حسابه بهاتفه، بلا مؤسسة", "users"],
            ["5", "يسجّل هاتفه لاستقبال الإشعار", "devices"],
            ["6", "ينضم للطابور فيأخذ الرقم 12 وحالة انتظار", "tickets"],
            ["7", "عندما يبقى 5 أشخاص أمامه يصله إشعار", "notification_logs"],
            ["8", "سارة تستدعيه، فتُملأ لحظة الاستدعاء", "tickets"],
            ["9", "تبدأ الخدمة ثم تنهيها، فتُكتب لحظة الإنهاء", "tickets"],
            ["10", "المؤسسة تنشر تنبيه إغلاق الخميس", "institution_announcements"],
            ["11", "أثر إنشاء المؤسسة يبقى للمراجعة", "audit_logs"],
        ],
        (900, 6480, 2700),
    )
    callout(
        doc,
        "ماذا يرى أحمد على الشاشة؟",
        "رقم التذكرة 12 من tickets. اسم الخدمة والمؤسسة يأتيان من الجدولين المرتبطين. الترتيب يُحسب من عدد المنتظرين أمامه. الوقت المتوقع يساوي هذا العدد مضروباً في 8 دقائق. هذان الرقمان يظهران للمواطن ويُعاد حسابهما، ولا يوجد لهما عمود محفوظ.",
    )
    body(doc, "مسار حالة التذكرة بالترتيب الطبيعي:")
    data_table(
        doc,
        ["الحالة", "المعنى على الشباك", "ماذا يُملأ"],
        [
            ["waiting", "أحمد ينتظر في الطابور", "التذكرة جديدة"],
            ["called", "سارة نادت الرقم 12", "called_at واسم الموظف"],
            ["serving", "أحمد أمام الشباك الآن", "الحالة فقط"],
            ["done", "انتهت المعاملة", "finished_at"],
            ["skipped", "نُودي ولم يحضر فتُخطّى", "تبقى التذكرة في السجل"],
            ["cancelled", "أحمد ألغى دوره بنفسه", "تخرج من الأدوار النشطة"],
        ],
        (1800, 4680, 3600),
    )


def values_and_closing(doc: Document) -> None:
    doc.add_page_break()
    heading(doc, "16. قاموس القيم الجاهزة", "sec_values")
    body(doc, "بعض الأعمدة لا تقبل أي نص، بل تقبل كلمات محددة. هذه هي الكلمات كما تُحفظ، ومعناها بالعربية.")
    body(doc, "أدوار المستخدم في users.role:")
    data_table(
        doc,
        ["القيمة", "من هو"],
        [
            ["citizen", "مواطن يأخذ دوراً ويتابع تذكرته"],
            ["staff", "موظف يستدعي الدور التالي وينهي الخدمة"],
            ["institution_admin", "مدير مؤسسة يدير خدماتها وموظفيها وإعلاناتها"],
            ["system_admin", "الإدارة المركزية تنشئ المؤسسات وتراجع السجلات"],
        ],
        (3200, 6880),
    )
    body(doc, "تصنيف المؤسسة في institutions.category:")
    data_table(
        doc,
        ["القيمة", "المعنى"],
        [
            ["municipality", "بلدية"],
            ["bank", "مصرف"],
            ["hospital", "جهة صحية"],
            ["telecom", "اتصالات"],
            ["government", "جهة حكومية"],
        ],
        (3200, 6880),
    )
    body(doc, "حالة الطابور في service_types.queue_state:")
    data_table(
        doc,
        ["القيمة", "المعنى"],
        [
            ["open", "يستقبل أدواراً جديدة"],
            ["paused", "متوقف مؤقتاً"],
            ["closed", "مغلق"],
        ],
        (3200, 6880),
    )
    body(doc, "نوع الإعلان، ومنصة الجهاز:")
    data_table(
        doc,
        ["العمود", "القيمة", "المعنى"],
        [
            ["kind", "offer", "عرض"],
            ["kind", "notice", "تنبيه"],
            ["kind", "closure", "إغلاق"],
            ["platform", "android", "هاتف أندرويد"],
            ["platform", "ios", "آيفون"],
            ["platform", "web", "متصفح"],
        ],
        (2400, 2800, 4880),
    )

    heading(doc, "17. أشياء يبحث عنها المبتدئ ولا يجدها عموداً", "sec_missing")
    data_table(
        doc,
        ["ما يبحث عنه", "أين هو في الحقيقة"],
        [
            ["position الترتيب", "يُحسب من تذاكر الانتظار التي أمامه ثم يُضاف 1"],
            ["estimated_wait_minutes", "عدد من أمامه × دقائق الخدمة"],
            ["people_ahead", "عدد تذاكر waiting الأقدم في الخدمة واليوم نفسه"],
            ["جدول التقارير", "التقارير تُقرأ من التذاكر والمؤسسات بلا جدول جديد"],
            ["جدول WebSocket", "الاتصال اللحظي يعيش في ذاكرة الخادم"],
            ["كلمة المرور الأصلية", "يُحفظ ناتج bcrypt في password_hash"],
        ],
        (3600, 6480),
    )

    heading(doc, "18. أسئلة تتكرر", "sec_faq")
    body(doc, "لماذا الدخول برقم الهاتف؟")
    body(doc, "لأن phone هو هوية الدخول، وهو فريد. شخصان لا يملكان الرقم نفسه، فيكفي للتعرف على الحساب.")
    body(doc, "لماذا تُحفظ المؤسسة داخل التذكرة مع أنها معروفة من الخدمة؟")
    body(doc, "الخدمة أصلاً تتبع مؤسسة. حفظ institution_id في التذكرة يجعل عرض أدوار المؤسسة أسرع، من غير المرور على جدول الخدمة في كل مرة.")
    body(doc, "لماذا يبقى سجل العمليات بعد حذف المؤسسة؟")
    body(doc, "لأن رقمه فيها ليس مفتاحاً أجنبياً. الحذف يزيل الجهة الحية، ويبقي جملة الأثر واسم من نفّذها.")
    body(doc, "ما الفرق بين رقم الصف ورقم التذكرة؟")
    body(doc, "id رقم داخلي دائم. ticket_number هو الرقم الذي يسمعه المواطن، ويعود للعد من جديد في يوم جديد أو في خدمة أخرى.")

    heading(doc, "19. بطاقة مراجعة سريعة", "sec_card")
    body(doc, "احتفظ بهذا الجدول كملخص أخير. كل سطر جدول، والجملة وظيفته إذا سُئلت عنها في مناقشة.")
    data_table(
        doc,
        ["الجدول", "جملة واحدة"],
        [
            ["users", "من يدخل التطبيق، وبأي دور، وبأي هاتف"],
            ["institutions", "جهة الخدمة وساعاتها وتصنيفها"],
            ["service_types", "شباك الخدمة ومدة الانتظار وحالة طابوره"],
            ["tickets", "دور المواطن اليوم: رقمه وحالته ومن خدمه"],
            ["staff_assignments", "الموظف المكلَّف بهذه الخدمة"],
            ["institution_announcements", "رسالة المؤسسة: عرض أو تنبيه أو إغلاق"],
            ["devices", "الهاتف الذي يصله الإشعار"],
            ["notification_logs", "ماذا أُرسل، ولمن، وهل سُلّم"],
            ["audit_logs", "من فعل ماذا، وتبقى الجملة بعد الحذف"],
        ],
        (3200, 6880),
    )
    callout(
        doc,
        "جملة الختام",
        "اقرأ الصف كقصة قصيرة. إذا استطعت أن تقول بصوت عالٍ: هذا الصف هو أحمد، وهذا العمود رقمه، وهذا الرقم يشير إلى بلدية الزاوية، فقد أصبحت تقرأ الجداول.",
    )


def build() -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.right_margin = Mm(16)
    section.left_margin = Mm(16)
    section.top_margin = Mm(16)
    section.bottom_margin = Mm(16)
    section._sectPr.append(OxmlElement("w:bidi"))
    configure_document(doc)
    footer(section)
    cover(doc)
    front_contents(doc)
    concepts(doc)
    map_chapter(doc)
    for chapter in CHAPTERS:
        render_chapter(doc, chapter)
    story(doc)
    values_and_closing(doc)
    missing = [name for name in _requested_bookmarks if name not in _used_bookmarks]
    if missing:
        raise SystemExit("إشارات بلا عنوان: " + ", ".join(missing))
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
