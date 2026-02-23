"""Professional Arabic use-case diagram: one system box, no crossing lines."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).with_name("qms-use-case-diagram.drawio")

THEMES = {
    "citizen": ("#CCFBF1", "#0F766E", "#0D9488"),
    "staff": ("#DCFCE7", "#15803D", "#16A34A"),
    "admin": ("#FFEDD5", "#C2410C", "#EA580C"),
    "system": ("#EDE9FE", "#6D28D9", "#7C3AED"),
    "shared": ("#F8FAFC", "#334155", "#475569"),
    "helper": ("#FEF3C7", "#B45309", "#D97706"),
}

PAGE_W = 3600
PAGE_H = 4500
UC_W = 240
UC_H = 68
GAP_Y = 24
GAP_X = 40


def cell(cid, value, x, y, w, h, style, parent="1") -> str:
    return (
        f'<mxCell id="{cid}" value="{escape(value)}" style="{style}" '
        f'vertex="1" parent="{parent}">'
        f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>'
        f"</mxCell>"
    )


def edge(cid, source, target, style, value="", parent="1") -> str:
    label = f' value="{escape(value)}"' if value else ' value=""'
    return (
        f'<mxCell id="{cid}"{label} style="{style}" edge="1" parent="{parent}" '
        f'source="{source}" target="{target}">'
        f'<mxGeometry relative="1" as="geometry"/>'
        f"</mxCell>"
    )


def actor_style(stroke: str, fill: str) -> str:
    return (
        "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;"
        f"outlineConnect=0;strokeWidth=2;strokeColor={stroke};fillColor={fill};"
        f"fontColor={stroke};fontStyle=1;fontSize=13;"
    )


def usecase_style(fill: str, stroke: str) -> str:
    return (
        "ellipse;whiteSpace=wrap;html=1;strokeWidth=2;"
        f"fillColor={fill};strokeColor={stroke};fontColor={stroke};"
        "fontSize=11;fontStyle=1;align=center;verticalAlign=middle;"
    )


def assoc_style(color: str) -> str:
    return (
        f"endArrow=none;html=1;strokeWidth=1.5;strokeColor={color};"
        "edgeStyle=orthogonalEdgeStyle;rounded=0;"
        "exitX=1;exitY=0.5;entryX=0;entryY=0.5;"
    )


def include_style() -> str:
    return (
        "endArrow=open;html=1;dashed=1;dashPattern=6 6;endFill=0;strokeWidth=1.5;"
        "strokeColor=#B45309;fontSize=10;fontColor=#B45309;"
        "labelBackgroundColor=#FFFBEB;edgeStyle=orthogonalEdgeStyle;rounded=0;"
        "exitX=1;exitY=0.5;entryX=0;entryY=0.5;"
    )


def extend_style() -> str:
    return (
        "endArrow=open;html=1;dashed=1;dashPattern=6 6;endFill=0;strokeWidth=1.5;"
        "strokeColor=#0369A1;fontSize=10;fontColor=#0369A1;"
        "labelBackgroundColor=#E0F2FE;edgeStyle=orthogonalEdgeStyle;rounded=0;"
        "exitX=0;exitY=0.5;entryX=1;entryY=0.5;"
    )


def main() -> None:
    cells: list[str] = []
    n = 2

    def nid() -> str:
        nonlocal n
        v = str(n)
        n += 1
        return v

    usecases: dict[str, str] = {}

    def add_uc(name: str, theme: str, x: float, y: float) -> str:
        fill, stroke, _ = THEMES[theme]
        uid = nid()
        usecases[name] = uid
        cells.append(cell(uid, name, x, y, UC_W, UC_H, usecase_style(fill, stroke)))
        return uid

    def title_chip(text: str, theme: str, x: float, y: float) -> None:
        fill, stroke, _ = THEMES[theme]
        cells.append(
            cell(
                nid(),
                text,
                x,
                y,
                240,
                34,
                "rounded=1;whiteSpace=wrap;html=1;fontStyle=1;fontSize=13;align=center;"
                f"fillColor={fill};strokeColor={stroke};fontColor={stroke};",
            )
        )

    def note(text: str, x: float, y: float, w: float, h: float, fill: str, stroke: str) -> None:
        cells.append(
            cell(
                nid(),
                text,
                x,
                y,
                w,
                h,
                "shape=note;whiteSpace=wrap;html=1;size=14;"
                f"fillColor={fill};strokeColor={stroke};fontColor={stroke};"
                "fontSize=11;align=right;spacing=6;",
            )
        )

    # One system box
    cells.append(
        cell(
            nid(),
            "نظام إدارة الطوابير الإلكتروني الموحد",
            200,
            40,
            3200,
            4300,
            "rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;align=center;"
            "spacingTop=12;strokeWidth=3;strokeColor=#0F172A;fillColor=#FFFFFF;"
            "fontStyle=1;fontSize=20;fontColor=#0F172A;",
        )
    )

    # Shared row — no association lines from actors
    title_chip("حالات مشتركة", "shared", 280, 100)
    shared = [
        "تسجيل الدخول",
        "تحديث رمز الوصول",
        "عرض الملف الشخصي",
        "تعديل الملف الشخصي",
        "تغيير كلمة المرور",
    ]
    for i, name in enumerate(shared):
        add_uc(name, "shared", 280 + i * (UC_W + GAP_X), 155)
    note(
        "الحالات المشتركة يستخدمها كل ممثل.\n"
        "بدون أسهم من الممثلين لتجنب أي تقاطع.",
        280,
        245,
        620,
        64,
        "#FFFBEB",
        "#B45309",
    )

    # ---------- مدير النظام ----------
    title_chip("مسار مدير النظام", "system", 280, 360)
    aid_sys = nid()
    _, st_sys, fl_sys = THEMES["system"]
    cells.append(cell(aid_sys, "مدير النظام", 50, 520, 70, 120, actor_style(st_sys, fl_sys)))
    system_ucs = [
        "إنشاء مؤسسة ومديرها",
        "تعديل مؤسسة",
        "إيقاف مؤسسة",
        "حذف مؤسسة",
        "رفع شعار مؤسسة",
        "عرض تقرير النظام",
        "عرض سجل العمليات",
        "عرض الاتصالات اللحظية",
    ]
    y = 420
    for name in system_ucs:
        add_uc(name, "system", 280, y)
        cells.append(edge(nid(), aid_sys, usecases[name], assoc_style(st_sys)))
        y += UC_H + GAP_Y
    add_uc("إنشاء حساب مدير المؤسسة", "helper", 280 + UC_W + GAP_X, 420)
    cells.append(
        edge(
            nid(),
            usecases["إنشاء مؤسسة ومديرها"],
            usecases["إنشاء حساب مدير المؤسسة"],
            include_style(),
            "«include»",
        )
    )

    # ---------- مدير المؤسسة ----------
    title_chip("مسار مدير المؤسسة", "admin", 280, 1240)
    aid_adm = nid()
    _, st_adm, fl_adm = THEMES["admin"]
    cells.append(cell(aid_adm, "مدير المؤسسة", 50, 1400, 70, 120, actor_style(st_adm, fl_adm)))
    admin_ucs = [
        "إدارة أنواع الخدمة",
        "إدارة الموظفين",
        "تعيين طوابير الموظف",
        "إدارة الإعلانات",
        "تحديد ساعات العمل",
        "عرض تقرير المؤسسة",
        "شاشة العرض العام",
    ]
    y = 1300
    for name in admin_ucs:
        add_uc(name, "admin", 280, y)
        cells.append(edge(nid(), aid_adm, usecases[name], assoc_style(st_adm)))
        y += UC_H + GAP_Y
    # extend target on the right of first admin UC
    add_uc("فتح أو إيقاف أو إغلاق طابور", "admin", 280 + UC_W + GAP_X, 1300)
    cells.append(
        edge(
            nid(),
            usecases["فتح أو إيقاف أو إغلاق طابور"],
            usecases["إدارة أنواع الخدمة"],
            extend_style(),
            "«extend»",
        )
    )
    note(
        "مدير المؤسسة يملك أيضاً صلاحيات تشغيل الطابور\n"
        "دون أسهم عابرة إلى مسار الموظف.",
        1500,
        1300,
        480,
        80,
        "#FFEDD5",
        "#C2410C",
    )

    # ---------- الموظف ----------
    title_chip("مسار الموظف", "staff", 280, 2060)
    aid_stf = nid()
    _, st_stf, fl_stf = THEMES["staff"]
    cells.append(cell(aid_stf, "الموظف", 50, 2220, 70, 120, actor_style(st_stf, fl_stf)))

    # Row 1: قائمة المنتظرين | الإبلاغ عن تأخير (extend)
    add_uc("عرض قائمة المنتظرين", "staff", 280, 2120)
    add_uc("الإبلاغ عن تأخير", "staff", 280 + UC_W + GAP_X, 2120)
    cells.append(edge(nid(), aid_stf, usecases["عرض قائمة المنتظرين"], assoc_style(st_stf)))
    cells.append(
        edge(
            nid(),
            usecases["الإبلاغ عن تأخير"],
            usecases["عرض قائمة المنتظرين"],
            extend_style(),
            "«extend»",
        )
    )

    # Row 2: استدعاء | تخطي (extend) | جلب (include) | إشعار (include)
    # Order chosen so include arrows go right and extend arrow goes left without crossing:
    # استدعاء --include--> جلب -- and استدعاء --include--> إشعار on far right
    # تخطي placed immediately right of استدعاء for short extend
    # Final order: استدعاء | تخطي | جلب | إشعار
    # Problem: includes cross تخطي. So: استدعاء | جلب | إشعار in row2
    # تخطي in row3 under تخطي x = right of استدعاء, extend upward-left only to استدعاء
    call_y = 2120 + UC_H + GAP_Y
    add_uc("استدعاء التالي", "staff", 280, call_y)
    add_uc("جلب أقدم منتظر", "helper", 280 + UC_W + GAP_X, call_y)
    add_uc(
        "إرسال إشعار اقتراب الدور",
        "helper",
        280 + UC_W + GAP_X,
        call_y + UC_H + GAP_Y,
    )
    cells.append(edge(nid(), aid_stf, usecases["استدعاء التالي"], assoc_style(st_stf)))
    cells.append(
        edge(
            nid(),
            usecases["استدعاء التالي"],
            usecases["جلب أقدم منتظر"],
            include_style(),
            "«include»",
        )
    )
    cells.append(
        edge(
            nid(),
            usecases["استدعاء التالي"],
            usecases["إرسال إشعار اقتراب الدور"],
            include_style() + "exitX=1;exitY=0.8;entryX=0;entryY=0.5;",
            "«include»",
        )
    )

    add_uc("إنهاء الخدمة", "staff", 280, call_y + 2 * (UC_H + GAP_Y))
    add_uc("تخطي العميل", "staff", 280, call_y + 3 * (UC_H + GAP_Y))
    cells.append(edge(nid(), aid_stf, usecases["إنهاء الخدمة"], assoc_style(st_stf)))
    cells.append(edge(nid(), aid_stf, usecases["تخطي العميل"], assoc_style(st_stf)))
    # تخطي كحالة مستقلة في نفس المسار لتفادي تقاطع سهم extend مع مساعدات الاستدعاء
    note(
        "تخطي العميل امتداد اختياري لمسار الاستدعاء\n"
        "ويظهر كحالة مستقلة لتجنب تقاطع الأسهم.",
        1500,
        call_y,
        480,
        70,
        "#DCFCE7",
        "#15803D",
    )

    # ---------- المواطن ----------
    title_chip("مسار المواطن", "citizen", 280, 2580)
    aid_cit = nid()
    _, st_cit, fl_cit = THEMES["citizen"]
    cells.append(cell(aid_cit, "المواطن", 50, 3000, 70, 120, actor_style(st_cit, fl_cit)))
    citizen_top = [
        "إنشاء حساب",
        "استعراض دليل المؤسسات",
        "عرض تفاصيل مؤسسة",
        "عرض خدمات المؤسسة",
        "الانضمام للطابور",
    ]
    y = 2640
    for name in citizen_top:
        add_uc(name, "citizen", 280, y)
        cells.append(edge(nid(), aid_cit, usecases[name], assoc_style(st_cit)))
        y += UC_H + GAP_Y

    join_y = 2640 + 4 * (UC_H + GAP_Y)
    add_uc("التحقق من عدم وجود دور نشط", "helper", 280 + UC_W + GAP_X, join_y)
    add_uc(
        "التحقق من قبول الطابور",
        "helper",
        280 + UC_W + GAP_X,
        join_y + UC_H + GAP_Y,
    )
    cells.append(
        edge(
            nid(),
            usecases["الانضمام للطابور"],
            usecases["التحقق من عدم وجود دور نشط"],
            include_style(),
            "«include»",
        )
    )
    cells.append(
        edge(
            nid(),
            usecases["الانضمام للطابور"],
            usecases["التحقق من قبول الطابور"],
            include_style() + "exitX=1;exitY=0.75;entryX=0;entryY=0.5;",
            "«include»",
        )
    )

    # صف فارغ بعد مساعدات الانضمام حتى لا يتداخل مع امتدادات التذكرة
    ticket_y = join_y + 2 * (UC_H + GAP_Y)
    add_uc("عرض تذكرتي", "citizen", 280, ticket_y)
    cells.append(edge(nid(), aid_cit, usecases["عرض تذكرتي"], assoc_style(st_cit)))
    add_uc("متابعة الطابور لحظياً", "citizen", 280 + UC_W + GAP_X, ticket_y)
    add_uc(
        "إلغاء الانتظار",
        "citizen",
        280 + UC_W + GAP_X,
        ticket_y + UC_H + GAP_Y,
    )
    cells.append(
        edge(
            nid(),
            usecases["متابعة الطابور لحظياً"],
            usecases["عرض تذكرتي"],
            extend_style(),
            "«extend»",
        )
    )
    cells.append(
        edge(
            nid(),
            usecases["إلغاء الانتظار"],
            usecases["عرض تذكرتي"],
            extend_style() + "exitX=0;exitY=0.5;entryX=1;entryY=0.75;",
            "«extend»",
        )
    )

    notif_y = ticket_y + 2 * (UC_H + GAP_Y)
    add_uc("عرض سجل الإشعارات", "citizen", 280, notif_y)
    cells.append(edge(nid(), aid_cit, usecases["عرض سجل الإشعارات"], assoc_style(st_cit)))

    note(
        "مفتاح الألوان\n"
        "بنفسجي = مدير النظام\n"
        "برتقالي = مدير المؤسسة\n"
        "أخضر = الموظف\n"
        "أخضر مزرق = المواطن\n"
        "رمادي = مشترك\n"
        "أصفر = مساعدة\n"
        "———\n"
        "برتقالي متقطع = include\n"
        "أزرق متقطع = extend\n"
        "———\n"
        "بدون WebSocket وبدون FCM",
        2900,
        155,
        400,
        280,
        "#F8FAFC",
        "#475569",
    )

    xml = f"""<mxfile host="app.diagrams.net" agent="QMS" version="22.1.0" type="device">
  <diagram id="qms-usecase" name="مخطط حالات الاستخدام">
    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{PAGE_W}" pageHeight="{PAGE_H}" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        {"".join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""
    OUT.write_text(xml, encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"Use cases: {len(usecases)}")


if __name__ == "__main__":
    main()
