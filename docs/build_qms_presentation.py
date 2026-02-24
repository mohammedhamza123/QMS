# -*- coding: utf-8 -*-
"""عرض تقديمي لمشروع دورك بنفس مراحل العرض المرجعي للكلية."""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
UI = ASSETS / "ui"
OUTPUT = ROOT / "عرض_نظام_إدارة_الطوابير_QMS.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

NAVY = RGBColor(0x00, 0x18, 0x60)
BLUE = RGBColor(0x1D, 0x6F, 0xA4)
TEAL = RGBColor(0x0F, 0x5C, 0x6B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x2A, 0x33)
MUTED = RGBColor(0x5C, 0x6B, 0x73)
PALE = RGBColor(0xF3, 0xF7, 0xF8)
LINE = RGBColor(0xD5, 0xE2, 0xE6)

STUDENTS = ("محمد القيتوري", "لجين عبدالسلام رجب", "هندا عادل لاغا")
SUPERVISOR = "أ. نسرين الصواني"


def _font(run, size: int, bold: bool, color: RGBColor, arabic: bool = True) -> None:
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Arial"
    r_pr = run._r.get_or_add_rPr()
    r_pr.set("lang", "ar-SA" if arabic else "en-US")
    for tag in ("a:latin", "a:cs", "a:ea"):
        node = r_pr.find(qn(tag))
        if node is None:
            node = r_pr.makeelement(qn(tag), {})
            r_pr.append(node)
        node.set("typeface", "Arial")


def _rtl(paragraph, align: PP_ALIGN) -> None:
    paragraph.alignment = align
    paragraph._p.get_or_add_pPr().set("rtl", "1")


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text: str,
    size: int,
    *,
    bold: bool = False,
    color: RGBColor = INK,
    align: PP_ALIGN = PP_ALIGN.RIGHT,
    anchor=MSO_ANCHOR.TOP,
) -> None:
    shape = slide.shapes.add_textbox(left, top, width, height)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = Inches(0.04)
    frame.margin_right = Inches(0.04)
    frame.margin_top = 0
    frame.margin_bottom = 0
    try:
        frame._txBody.bodyPr.set("anchor", {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[anchor])
    except Exception:
        pass
    paragraph = frame.paragraphs[0]
    _rtl(paragraph, align)
    run = paragraph.add_run()
    run.text = text
    _font(run, size, bold, color, arabic=not text.isascii())
    return shape


def write_lines(shape, lines: list[str], size: int, color: RGBColor, *, bold: bool = False, space: int = 6, top: float = 0.12) -> None:
    frame = shape.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame._txBody.bodyPr.set("anchor", "t")
    frame.margin_left = Inches(0.14)
    frame.margin_right = Inches(0.16)
    frame.margin_top = Inches(top)
    frame.margin_bottom = Inches(0.08)
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.clear()
        paragraph.space_after = Pt(space)
        _rtl(paragraph, PP_ALIGN.RIGHT)
        run = paragraph.add_run()
        run.text = line
        _font(run, size, bold, color, arabic=not line.isascii())


def rect(slide, left, top, width, height, fill: RGBColor, *, rounded: bool = False, line: RGBColor | None = None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1)
    if rounded:
        shape.adjustments[0] = 0.08
    return shape


def blank(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])


def chrome(slide, title: str, number: int) -> None:
    rect(slide, 0, 0, SLIDE_W, Inches(0.08), TEAL)
    add_text(slide, Inches(0.4), Inches(0.18), Inches(12.5), Inches(0.52), title, 28, bold=True, color=NAVY)
    rect(slide, Inches(10.78), Inches(0.78), Inches(2.1), Inches(0.045), TEAL)
    add_text(
        slide,
        Inches(2.0),
        Inches(7.12),
        Inches(10.9),
        Inches(0.28),
        "نظام إدارة الطوابير الإلكتروني الموحد  —  تطبيق دورك",
        11,
        color=MUTED,
    )
    add_text(slide, Inches(0.4), Inches(7.12), Inches(1.2), Inches(0.28), str(number), 12, bold=True, color=TEAL, align=PP_ALIGN.LEFT)


def card(slide, left, top, width, height, title: str, body: str, *, accent: RGBColor = TEAL) -> None:
    shape = rect(slide, left, top, width, height, WHITE, rounded=True, line=LINE)
    rect(slide, left + width - Inches(0.08), top + Inches(0.14), Inches(0.07), height - Inches(0.28), accent)
    write_lines(shape, [title, body], 14, INK, space=4)
    # title is first paragraph; restyle it
    title_run = shape.text_frame.paragraphs[0].runs[0]
    _font(title_run, 16, True, NAVY)


def fit_image(slide, path: Path, left, top, max_w, max_h):
    with Image.open(path) as image:
        aspect = image.width / image.height
    box = max_w / max_h
    if aspect > box:
        width, height = max_w, Emu(int(max_w / aspect))
    else:
        height, width = max_h, Emu(int(max_h * aspect))
    slide.shapes.add_picture(str(path), left + (max_w - width) // 2, top + (max_h - height) // 2, width, height)


def cover(prs: Presentation) -> None:
    slide = blank(prs)
    rect(slide, 0, 0, SLIDE_W, SLIDE_H, NAVY)
    rect(slide, Inches(12.95), 0, Inches(0.38), SLIDE_H, TEAL)
    add_text(slide, Inches(0.8), Inches(0.42), Inches(11.5), Inches(0.35), "دولة ليبيا", 16, color=RGBColor(0xB7, 0xD4, 0xDC), align=PP_ALIGN.RIGHT)
    add_text(slide, Inches(0.8), Inches(0.78), Inches(11.5), Inches(0.4), "جامعة الزاوية    /    كلية تقنية المعلومات", 20, bold=True, color=WHITE)
    rect(slide, Inches(8.4), Inches(1.4), Inches(3.9), Inches(0.045), TEAL)
    add_text(slide, Inches(0.8), Inches(1.7), Inches(11.5), Inches(0.35), "مشروع لنيل درجة البكالوريوس في تقنيات الحاسوب", 16, color=RGBColor(0xD5, 0xE6, 0xEA))
    add_text(slide, Inches(0.8), Inches(2.2), Inches(11.5), Inches(1.15), "نظام إدارة الطوابير الإلكتروني الموحد", 36, bold=True, color=WHITE)
    add_text(slide, Inches(0.8), Inches(3.4), Inches(11.5), Inches(0.4), "تطبيق دورك     QMS", 22, color=RGBColor(0x9F, 0xD6, 0xC8))
    add_text(slide, Inches(0.8), Inches(4.15), Inches(11.5), Inches(0.32), "إعداد الطلبة", 14, color=RGBColor(0xB7, 0xD4, 0xDC))
    add_text(slide, Inches(0.8), Inches(4.5), Inches(11.5), Inches(0.7), "    •    ".join(STUDENTS), 18, bold=True, color=WHITE)
    add_text(slide, Inches(0.8), Inches(5.45), Inches(11.5), Inches(0.35), f"إشراف:  {SUPERVISOR}", 18, color=WHITE)
    add_text(slide, Inches(0.8), Inches(6.5), Inches(11.5), Inches(0.35), "2026", 16, color=RGBColor(0xB7, 0xD4, 0xDC))


def title_repeat(prs: Presentation) -> None:
    slide = blank(prs)
    rect(slide, 0, 0, Inches(0.28), SLIDE_H, TEAL)
    rect(slide, 0, 0, SLIDE_W, Inches(0.08), NAVY)
    add_text(slide, Inches(0.7), Inches(0.45), Inches(12), Inches(0.35), "جامعة الزاوية  —  كلية تقنية المعلومات", 16, color=BLUE)
    add_text(slide, Inches(0.7), Inches(1.5), Inches(12), Inches(1.2), "نظام إدارة الطوابير الإلكتروني الموحد", 34, bold=True, color=NAVY)
    add_text(slide, Inches(0.7), Inches(2.75), Inches(12), Inches(0.4), "تطبيق دورك", 22, bold=True, color=TEAL)
    add_text(slide, Inches(0.7), Inches(3.3), Inches(12), Inches(0.4), "Unified Electronic Queue Management System", 16, color=MUTED, align=PP_ALIGN.RIGHT)
    rect(slide, Inches(0.75), Inches(3.95), Inches(2.2), Inches(0.05), TEAL)
    for index, name in enumerate(STUDENTS):
        add_text(slide, Inches(0.7), Inches(4.3 + index * 0.42), Inches(8), Inches(0.38), name, 20, bold=True, color=INK)
    add_text(slide, Inches(0.7), Inches(5.7), Inches(8), Inches(0.4), f"إشراف:  {SUPERVISOR}", 18, color=NAVY)
    add_text(slide, Inches(0.7), Inches(6.6), Inches(8), Inches(0.3), "2026", 14, color=MUTED)


def introduction(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "المقدمة", 3)
    add_text(
        slide,
        Inches(0.45),
        Inches(1.05),
        Inches(12.4),
        Inches(1.15),
        "في المؤسسات الخدمية يصل المواطن مبكراً ليمسك مكانه في طابور لا يرى نهايته. ينقل هذا المشروع الانتظار إلى الهاتف: ينضم المواطن عن بُعد، ويتابع ترتيبه والوقت المتوقع، ويصله إشعار عندما يقترب دوره.",
        18,
        color=INK,
    )
    items = [
        ("حضور مبكر", "المواطن يحضر قبل موعده بوقت طويل لمجرد حجز الدور."),
        ("انتظار غير شفاف", "لا يظهر الترتيب ولا الوقت المتوقع للبقاء في القاعة."),
        ("بلا إشعار", "لا يعرف المواطن أن دوره اقترب إلا إذا بقي أمام الشباك."),
        ("ازدحام القاعة", "يتكدس المنتظرون في المؤسسة طوال ساعات الدوام."),
    ]
    for index, (title, body) in enumerate(items):
        left = Inches(0.4 + (3 - index) * 3.2)
        card(slide, left, Inches(2.7), Inches(3.05), Inches(2.35), title, body)


def problem(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "المشكلة والدافع", 4)
    problems = [
        "لا توجد قناة رسمية للانضمام إلى الطابور قبل الوصول.",
        "الإجراءات اليدوية تُبطئ الاستدعاء وتفتح باب التجاوز.",
        "المواطن لا يعرف هل طابور الخدمة مفتوح أو متوقف أو مغلق.",
        "المؤسسة لا ترى طول الطابور ولا زمن الخدمة من شاشة واحدة.",
    ]
    shape = rect(slide, Inches(6.85), Inches(1.15), Inches(6.05), Inches(5.55), PALE, rounded=True)
    write_lines(shape, ["واقع الانتظار اليوم", *problems], 16, INK, space=10)
    shape.text_frame.paragraphs[0].runs[0].font.size = Pt(20)
    _font(shape.text_frame.paragraphs[0].runs[0], 20, True, NAVY)
    answers = [
        ("تطبيق واحد", "دورك يخدم المواطن والموظف ومدير المؤسسة والإدارة المركزية."),
        ("ترتيب لحظي", "رقم التذكرة والوقت المتوقع يتحدّثان عبر WebSocket."),
        ("إشعار الاقتراب", "يصل تنبيه عندما يبقى خمسة أشخاص أمام الدور."),
    ]
    for index, (title, body) in enumerate(answers):
        card(slide, Inches(0.4), Inches(1.15 + index * 1.85), Inches(6.2), Inches(1.72), title, body, accent=BLUE)


def solution(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "الحل المقترح", 5)
    add_text(
        slide,
        Inches(0.45),
        Inches(1.05),
        Inches(12.4),
        Inches(0.85),
        "منظومة من تطبيق جوّال واحد وخادم مركزي. الخادم هو مرجع البيانات: يحسب رقم التذكرة والترتيب والوقت المتوقع، والتطبيق يعرض النتيجة ويتلقى التحديث.",
        17,
    )
    points = [
        ("انضمام عن بُعد", "يختار المواطن المؤسسة والخدمة ويأخذ دوره من هاتفه."),
        ("دليل مصنّف", "بلدية، مصرف، صحة، اتصالات، وجهة حكومية، مع ساعات العمل."),
        ("تحكم بالطابور", "الخدمة تكون مفتوحة أو متوقفة أو مغلقة، ويظهر السبب للمواطن."),
        ("تشغيل الشباك", "الموظف يستدعي الأقدم، ثم ينهي الخدمة أو يتخطاها أو يبلغ عن تأخير."),
        ("إدارة المؤسسة", "الخدمات والموظفون والإعلانات وساعات العمل ومؤشرات الأداء."),
        ("إدارة مركزية", "إنشاء المؤسسات والتقارير وسجل العمليات الذي يبقى بعد الحذف."),
    ]
    for index, (title, body) in enumerate(points):
        column = index % 3
        row = index // 3
        left = Inches(0.4 + (2 - column) * 4.25)
        card(slide, left, Inches(2.15 + row * 2.35), Inches(4.08), Inches(2.18), title, body)


def objectives(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "الأهداف الرئيسية للمشروع", 6)
    goals = [
        ("تقليل الحضور المبكر", "حجز الدور ومتابعته عن بُعد حتى يقترب الاستدعاء."),
        ("شفافية الانتظار", "رقم التذكرة والترتيب والوقت المتوقع وحالة الدور."),
        ("تنظيم الشباك", "استدعاء الأقدم وإنهاء الخدمة أو تخطيها من شاشة واحدة."),
        ("إدارة المؤسسة", "الخدمات والموظفون والإعلانات وساعات العمل."),
        ("إدارة مركزية", "إنشاء المؤسسات والتقارير والسجل والاتصالات."),
        ("إشعار في وقته", "تنبيه اقتراب الدور من غير إبقاء التطبيق مفتوحاً."),
    ]
    for index, (title, body) in enumerate(goals):
        column = index % 3
        row = index // 3
        left = Inches(0.4 + (2 - column) * 4.25)
        card(slide, left, Inches(1.25 + row * 2.75), Inches(4.08), Inches(2.5), title, body)


def requirements(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "المتطلبات", 7)
    functional = [
        "تسجيل الدخول برقم الهاتف وإدارة حالة الحساب.",
        "الانضمام إلى خدمة واحدة في اليوم نفسه.",
        "عرض التذكرة والترتيب وإلغاء الانتظار قبل الاستدعاء.",
        "استدعاء العميل التالي وإنهاء الخدمة أو تخطيها.",
        "إدارة الخدمات والموظفين والإعلانات.",
        "تقارير المؤسسة والإدارة المركزية وسجل العمليات.",
    ]
    non_functional = [
        "مصادقة JWT وتجزئة كلمة المرور بـ bcrypt.",
        "تحديث لحظي للترتيب عبر WebSocket.",
        "إشعار Firebase عند بقاء خمسة أشخاص.",
        "واجهة عربية واتجاه من اليمين إلى اليسار.",
        "صلاحيات تحصر الموظف والمدير في مؤسستهما.",
        "عملية خادم واحدة توافق قيد الكتابة في SQLite.",
    ]
    left = rect(slide, Inches(6.85), Inches(1.15), Inches(6.05), Inches(5.6), WHITE, rounded=True, line=LINE)
    right = rect(slide, Inches(0.4), Inches(1.15), Inches(6.2), Inches(5.6), WHITE, rounded=True, line=LINE)
    write_lines(left, ["المتطلبات الوظيفية", *functional], 15, INK, space=8)
    write_lines(right, ["المتطلبات غير الوظيفية", *non_functional], 15, INK, space=8)
    _font(left.text_frame.paragraphs[0].runs[0], 20, True, NAVY)
    _font(right.text_frame.paragraphs[0].runs[0], 20, True, TEAL)


def methodology(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "المنهجية المتبعة في المشروع", 8)
    add_text(
        slide,
        Inches(0.45),
        Inches(1.05),
        Inches(12.4),
        Inches(0.85),
        "اعتمد الفريق المنهجية التكرارية. كل دورة تحلّل جزءاً ثم تصممه وتنفذه وتختبره قبل توسيع النطاق، فيظهر الخلل مبكراً.",
        17,
    )
    stages = [
        ("1", "التحليل", "المشكلة والأهداف ومخططات UML"),
        ("2", "الخادم", "النماذج والطابور والأدوار وJWT"),
        ("3", "المواطن", "الدليل والانضمام والتذكرة"),
        ("4", "التشغيل", "الموظف ومدير المؤسسة والإدارة"),
        ("5", "اللحظة", "WebSocket وإشعار اقتراب الدور"),
        ("6", "الاختبار", "المسارات والاستجابة والوثيقة"),
    ]
    for index, (number, title, body) in enumerate(stages):
        left = Inches(0.35 + (5 - index) * 2.15)
        shape = rect(slide, left, Inches(2.35), Inches(2.02), Inches(3.15), WHITE, rounded=True, line=LINE)
        rect(slide, left, Inches(2.35), Inches(2.02), Inches(0.68), NAVY if index % 2 == 0 else TEAL)
        add_text(slide, left, Inches(2.46), Inches(2.02), Inches(0.48), number, 22, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        write_lines(shape, [title, body], 14, INK, space=4, top=0.82)
        _font(shape.text_frame.paragraphs[0].runs[0], 16, True, NAVY)


def diagrams_intro(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "مرحلة التحليل والمخططات", 9)
    add_text(slide, Inches(0.45), Inches(1.1), Inches(12.4), Inches(0.6), "استُخدمت ثلاثة أنواع من مخططات UML لوصف النظام قبل البناء.", 18)
    kinds = [
        ("حالات الاستخدام", "من يفعل ماذا: مواطن، موظف، مدير مؤسسة، وإدارة مركزية."),
        ("مخططات النشاط", "مسار كل دور من الدخول حتى إنهاء العمل أو مغادرة الطابور."),
        ("مخطط الأصناف", "الكائنات والعلاقات التي أصبحت لاحقاً جداول قاعدة البيانات."),
    ]
    for index, (title, body) in enumerate(kinds):
        card(slide, Inches(0.45 + (2 - index) * 4.2), Inches(2.05), Inches(4.0), Inches(2.3), title, body)
    stack = rect(slide, Inches(0.45), Inches(4.6), Inches(12.4), Inches(2.15), PALE, rounded=True)
    write_lines(
        stack,
        [
            "التقنيات في سطر واحد",
            "Flutter و BLoC في التطبيق   •   FastAPI و SQLAlchemy و SQLite في الخادم   •   JWT للأمان   •   WebSocket للترتيب   •   FCM للإشعار",
        ],
        16,
        INK,
        space=8,
    )
    _font(stack.text_frame.paragraphs[0].runs[0], 18, True, NAVY)


def technologies(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "التقنيات المستخدمة", 10)
    backend = [
        "FastAPI لمسارات غير متزامنة وتوثيقها.",
        "SQLAlchemy 2 للنماذج والاستعلامات.",
        "SQLite بكاتب واحد وعملية خادم واحدة.",
        "JWT للوصول والتجديد.",
        "WebSocket لتحديث ترتيب الطابور.",
        "Firebase Cloud Messaging للإشعار.",
    ]
    frontend = [
        "Flutter لواجهة عربية على أكثر من منصة.",
        "flutter_bloc لإدارة حالة الشاشات.",
        "get_it لحقن الاعتماديات.",
        "Dio للاتصال بالخادم.",
        "go_router للتنقل بين الشاشات.",
        "dartz للتعامل مع النجاح والخطأ.",
    ]
    left = rect(slide, Inches(6.85), Inches(1.15), Inches(6.05), Inches(5.6), WHITE, rounded=True, line=LINE)
    right = rect(slide, Inches(0.4), Inches(1.15), Inches(6.2), Inches(5.6), WHITE, rounded=True, line=LINE)
    write_lines(left, ["الخادم", *backend], 16, INK, space=8)
    write_lines(right, ["التطبيق", *frontend], 16, INK, space=8)
    _font(left.text_frame.paragraphs[0].runs[0], 22, True, NAVY)
    _font(right.text_frame.paragraphs[0].runs[0], 22, True, TEAL)


def security(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "الأمان والمصادقة", 11)
    blocks = [
        ("JWT", "رمز وصول ورمز تجديد. كل مسار حساس يتحقق من الهوية قبل تنفيذ الطلب."),
        ("كلمة المرور", "تُحفظ بعد تجزئتها بخوارزمية bcrypt، ولا يُكتب النص الأصلي في الجدول."),
        ("أربعة أدوار", "مواطن، موظف، مدير مؤسسة، وإدارة مركزية. كل دور يرى ما يخصه فقط."),
        ("عزل المؤسسة", "الموظف ومدير المؤسسة لا يصلان إلى بيانات مؤسسة أخرى."),
        ("سجل العمليات", "يبقى أثر الإنشاء والتعديل والحذف حتى بعد حذف المؤسسة."),
        ("تذكرة نشطة واحدة", "لا يجمع المواطن أكثر من دور نشط في الوقت نفسه."),
    ]
    for index, (title, body) in enumerate(blocks):
        column = index % 3
        row = index // 3
        left = Inches(0.4 + (2 - column) * 4.25)
        card(slide, left, Inches(1.2 + row * 2.8), Inches(4.08), Inches(2.55), title, body)


def section_divider(prs: Presentation, kicker: str, title: str, items: tuple[str, str, str], number: int) -> None:
    slide = blank(prs)
    rect(slide, 0, 0, SLIDE_W, SLIDE_H, NAVY)
    rect(slide, Inches(12.95), 0, Inches(0.38), SLIDE_H, TEAL)
    add_text(slide, Inches(0.8), Inches(1.5), Inches(11.4), Inches(0.4), kicker, 18, color=RGBColor(0x9F, 0xD6, 0xC8))
    add_text(slide, Inches(0.8), Inches(2.15), Inches(11.4), Inches(1.1), title, 40, bold=True, color=WHITE)
    for index, item in enumerate(items):
        left = Inches(0.8 + (2 - index) * 3.8)
        pill = rect(slide, left, Inches(4.3), Inches(3.5), Inches(0.85), TEAL, rounded=True)
        write_lines(pill, [item], 16, WHITE, bold=True, space=0)
        pill.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    add_text(slide, Inches(0.55), Inches(6.75), Inches(1.2), Inches(0.3), str(number), 14, bold=True, color=WHITE, align=PP_ALIGN.LEFT)


def diagram_slide(prs: Presentation, title: str, image: Path, number: int, caption: str) -> None:
    slide = blank(prs)
    chrome(slide, title, number)
    add_text(slide, Inches(0.45), Inches(0.95), Inches(12.4), Inches(0.35), caption, 14, color=MUTED)
    fit_image(slide, image, Inches(0.35), Inches(1.35), Inches(12.6), Inches(5.55))


def architecture(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "معمارية النظام", 21)
    layers = [
        ("التطبيق", "Flutter\nأربعة أدوار في تطبيق واحد"),
        ("الاتصال", "REST\nWebSocket"),
        ("الخادم", "FastAPI\nحساب الدور والإشعار"),
        ("البيانات", "SQLite\nتسعة جداول"),
    ]
    for index, (title, body) in enumerate(layers):
        left = Inches(0.4 + (3 - index) * 3.22)
        shape = rect(slide, left, Inches(1.15), Inches(3.05), Inches(1.7), NAVY if index % 2 == 0 else TEAL, rounded=True)
        write_lines(shape, [title, body.replace("\n", " — ")], 15, WHITE, space=4)
        _font(shape.text_frame.paragraphs[0].runs[0], 18, True, WHITE)
    shots = [
        (UI / "login.png", "الدخول"),
        (UI / "institutions.png", "الدليل"),
        (UI / "ticket.png", "التذكرة"),
        (UI / "notifications.png", "الإشعار"),
    ]
    for index, (path, label) in enumerate(shots):
        left = Inches(0.55 + (3 - index) * 3.2)
        fit_image(slide, path, left, Inches(3.15), Inches(2.5), Inches(3.35))
        add_text(slide, left, Inches(6.55), Inches(2.5), Inches(0.32), label, 13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)


def challenges(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "التحديات والحلول", 22)
    rows = [
        ("ربط التطبيق بالخادم", "عقد مسارات موحّد وتوثيق Swagger وتجربة المسار الأساسي يدوياً."),
        ("كاتب واحد في SQLite", "عملية عاملة واحدة ومعاملات كتابة قصيرة حتى لا يتزاحم الحفظ."),
        ("تأخر الإشعار", "يبقى تحديث الترتيب داخل التطبيق عبر WebSocket، ويُحفظ سجل الإرسال."),
        ("تجاوز مؤسسة أخرى", "يُفحص الدور ورقم المؤسسة في كل مسار حساس قبل تنفيذ العملية."),
    ]
    for index, (title, body) in enumerate(rows):
        top = Inches(1.15 + index * 1.4)
        rect(slide, Inches(0.45), top, Inches(12.4), Inches(1.25), WHITE, rounded=True, line=LINE)
        add_text(slide, Inches(7.3), top + Inches(0.28), Inches(5.2), Inches(0.7), title, 18, bold=True, color=NAVY)
        add_text(slide, Inches(0.7), top + Inches(0.28), Inches(6.4), Inches(0.75), body, 15, color=INK)


def summary(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "الملخص", 23)
    add_text(
        slide,
        Inches(0.55),
        Inches(1.25),
        Inches(12.2),
        Inches(2.2),
        "يقدّم المشروع منصة موحّدة لإدارة الطوابير. ينضم المواطن إلى خدمة محددة، ويحصل على رقم وتقدير للانتظار يتحدّث لحظياً، ويصله إشعار عند اقتراب دوره. ويدير الموظف الشباك، ويدير مدير المؤسسة خدماتها، وتنشئ الإدارة المركزية المؤسسات وتراجع السجل.",
        20,
    )
    facts = [
        ("4", "أدوار بصلاحيات منفصلة"),
        ("9", "جداول في قاعدة البيانات"),
        ("5", "أشخاص قبل إشعار الاقتراب"),
        ("1", "تطبيق لكل الأدوار"),
    ]
    for index, (value, label) in enumerate(facts):
        left = Inches(0.45 + (3 - index) * 3.2)
        shape = rect(slide, left, Inches(3.9), Inches(3.02), Inches(2.35), PALE, rounded=True)
        add_text(slide, left, Inches(4.1), Inches(3.02), Inches(0.8), value, 36, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
        add_text(slide, left + Inches(0.15), Inches(5.0), Inches(2.72), Inches(0.8), label, 16, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        del shape


def conclusion(prs: Presentation) -> None:
    slide = blank(prs)
    chrome(slide, "الخاتمة", 24)
    add_text(
        slide,
        Inches(0.5),
        Inches(1.15),
        Inches(12.3),
        Inches(1.3),
        "عرض هذا التقديم مسار المشروع من المشكلة إلى التصميم ثم البناء: تحليل الأدوار، ومخططات UML، وتسعة جداول، وتطبيق عربي يتحدث مع خادم FastAPI.",
        18,
    )
    done = [
        "وُصف الانتظار اليدوي وحُددت الأهداف والمتطلبات.",
        "رُسمت حالات الاستخدام والنشاط والأصناف وكيانات البيانات.",
        "بُني الخادم والتطبيق ومسار التذكرة من الانضمام حتى الإنهاء.",
        "أُضيف التحديث اللحظي وإشعار الاقتراب وسجل العمليات.",
    ]
    for index, line in enumerate(done):
        top = Inches(2.7 + index * 0.95)
        rect(slide, Inches(0.5), top, Inches(12.3), Inches(0.82), WHITE, rounded=True, line=LINE)
        add_text(slide, Inches(0.75), top + Inches(0.18), Inches(11.8), Inches(0.5), line, 18, color=INK)


def thanks(prs: Presentation) -> None:
    slide = blank(prs)
    rect(slide, 0, 0, SLIDE_W, SLIDE_H, NAVY)
    rect(slide, 0, Inches(7.15), SLIDE_W, Inches(0.35), TEAL)
    add_text(slide, Inches(0.8), Inches(1.35), Inches(11.6), Inches(0.9), "شكراً لكم", 54, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, Inches(0.8), Inches(2.4), Inches(11.6), Inches(0.5), "هل لديكم أسئلة؟", 28, color=RGBColor(0x9F, 0xD6, 0xC8), align=PP_ALIGN.CENTER)
    add_text(slide, Inches(0.8), Inches(3.5), Inches(11.6), Inches(0.7), "    •    ".join(STUDENTS), 16, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, Inches(0.8), Inches(4.4), Inches(11.6), Inches(0.4), f"إشراف:  {SUPERVISOR}", 18, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, Inches(0.8), Inches(5.3), Inches(11.6), Inches(0.4), "نظام إدارة الطوابير الإلكتروني الموحد  —  تطبيق دورك", 16, color=RGBColor(0xB7, 0xD4, 0xDC), align=PP_ALIGN.CENTER)


def build() -> None:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    prs.core_properties.title = "نظام إدارة الطوابير الإلكتروني الموحد"
    prs.core_properties.subject = "تطبيق دورك"
    cover(prs)
    title_repeat(prs)
    introduction(prs)
    problem(prs)
    solution(prs)
    objectives(prs)
    requirements(prs)
    methodology(prs)
    diagrams_intro(prs)
    technologies(prs)
    security(prs)
    section_divider(prs, "UML", "مرحلة التحليل والمخططات", ("حالات الاستخدام", "مخططات النشاط", "مخطط الأصناف"), 12)
    diagram_slide(prs, "مخطط حالات الاستخدام", ASSETS / "usecase.png", 13, "الأدوار الأربعة وما يستطيع كل دور أن يفعله في النظام.")
    diagram_slide(prs, "مخطط نشاط المواطن", ASSETS / "activity_citizen.png", 14, "من تسجيل الدخول حتى أخذ التذكرة أو إلغاء الانتظار.")
    diagram_slide(prs, "مخطط نشاط الموظف", ASSETS / "activity_staff.png", 15, "استدعاء العميل التالي ثم إنهاء الخدمة أو تخطيها أو الإبلاغ عن تأخير.")
    diagram_slide(prs, "مخطط نشاط مدير المؤسسة", ASSETS / "activity_admin.png", 16, "الخدمات والموظفون والإعلانات وساعات العمل.")
    diagram_slide(prs, "مخطط نشاط الإدارة المركزية", ASSETS / "activity_system.png", 17, "إنشاء المؤسسات ومتابعة التقارير وسجل العمليات.")
    section_divider(prs, "SQLite", "قاعدة البيانات", ("المستخدم والمؤسسة", "الخدمة والتذكرة", "الإشعار والسجل"), 18)
    diagram_slide(prs, "مخطط الكيانات والعلاقات", ASSETS / "erd.png", 19, "تسعة جداول تربط المؤسسة بالخدمة والتذكرة والمستخدم.")
    diagram_slide(prs, "مخطط الأصناف", ASSETS / "classes.png", 20, "الأصناف التي بُنيت عليها النماذج في الخادم.")
    architecture(prs)
    challenges(prs)
    summary(prs)
    conclusion(prs)
    thanks(prs)
    prs.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
