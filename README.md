# QMS — نظام إدارة الطوابير الإلكتروني الموحد

منظومة ذكية موحدة لإدارة الطوابير في المؤسسات. تتيح للمواطن الانضمام إلى طابور إلكتروني عن بُعد، ومتابعة ترتيبه والوقت المتوقع لحظياً، واستقبال إشعار عند اقتراب دوره.

## الأدوار

| الدور | القيمة | الصلاحيات |
|------|--------|-----------|
| المواطن | `citizen` | الانضمام للطابور، عرض التذكرة، إلغاء الانتظار |
| موظف المؤسسة | `staff` | استدعاء العميل التالي، إنهاء/تخطي/تأخير الخدمة |
| مدير المؤسسة | `institution_admin` | إدارة الخدمات والموظفين وإحصائيات المؤسسة |
| الإدارة المركزية | `system_admin` | إنشاء وإدارة المؤسسات وتقارير النظام |

## البنية

```
backend/   FastAPI + SQLAlchemy (async) + SQLite + JWT + WebSocket + FCM
mobile/    Flutter + BLoC + get_it + Dio + go_router
docs/      مخططات ووثائق المشروع
```

## التشغيل السريع

### الخادم

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload --workers 1 --host 0.0.0.0 --port 8000
```

### التطبيق

```bash
cd mobile
flutter pub get
flutter run
```

التوثيق التفاعلي: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
