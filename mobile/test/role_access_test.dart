import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:qms/core/router/role_access.dart';
import 'package:qms/core/scheduling/institution_schedule.dart';
import 'package:qms/core/theme/institution_accent.dart';
import 'package:qms/features/auth/domain/entities/user.dart';
import 'package:qms/features/management/presentation/pages/audit_log_page.dart';

User _user(String role, {int? institutionId}) {
  return User(
    id: 1,
    fullName: 'مستخدم',
    phone: '0900000000',
    role: role,
    isActive: true,
    institutionId: institutionId,
  );
}

void main() {
  test('citizen home is the institution directory', () {
    expect(RoleAccess.homeLocation(_user('citizen')), '/institutions');
  });

  test('institution admin home is their own report', () {
    expect(
      RoleAccess.homeLocation(_user('institution_admin', institutionId: 4)),
      '/admin/report/4',
    );
  });

  test('citizen cannot open staff or another role admin path', () {
    final citizen = _user('citizen');
    expect(RoleAccess.canAccess(citizen, '/institutions/3'), isTrue);
    expect(RoleAccess.canAccess(citizen, '/queue/my-ticket'), isTrue);
    expect(RoleAccess.canAccess(citizen, '/staff'), isFalse);
    expect(RoleAccess.canAccess(citizen, '/admin/institutions'), isFalse);
  });

  test('staff stays on assigned console paths', () {
    final staff = _user('staff', institutionId: 2);
    expect(RoleAccess.canAccess(staff, '/staff/console/9'), isTrue);
    expect(RoleAccess.canAccess(staff, '/admin/services/2'), isFalse);
  });

  test('institution admin is limited to their institution', () {
    final admin = _user('institution_admin', institutionId: 2);
    expect(RoleAccess.canAccess(admin, '/admin/services/2'), isTrue);
    expect(RoleAccess.canAccess(admin, '/admin/members/2'), isTrue);
    expect(RoleAccess.canAccess(admin, '/admin/announcements/2'), isTrue);
    expect(RoleAccess.canAccess(admin, '/admin/hours/2'), isTrue);
    expect(RoleAccess.canAccess(admin, '/admin/announcements/9'), isFalse);
    expect(RoleAccess.canAccess(admin, '/admin/hours/9'), isFalse);
    expect(RoleAccess.canAccess(admin, '/admin/report/9'), isFalse);
    expect(RoleAccess.canAccess(admin, '/kiosk/2'), isTrue);
    expect(RoleAccess.canAccess(admin, '/kiosk/9'), isFalse);
    expect(RoleAccess.canAccess(admin, '/admin/system-report'), isFalse);
  });

  test('system admin reaches global tools and not citizen tickets', () {
    final admin = _user('system_admin');
    expect(RoleAccess.canAccess(admin, '/admin/monitor'), isTrue);
    expect(RoleAccess.canAccess(admin, '/admin/institutions/3/edit'), isTrue);
    expect(RoleAccess.canAccess(admin, '/queue/my-ticket'), isFalse);
  });

  test('desk status follows hours and suspension', () {
    final morning = DateTime(2026, 11, 9, 10);
    final evening = DateTime(2026, 11, 9, 18);
    expect(
      InstitutionSchedule.status(
        isActive: true,
        opensAt: '08:00',
        closesAt: '14:00',
        now: morning,
      ),
      DeskStatus.open,
    );
    expect(
      InstitutionSchedule.status(
        isActive: true,
        opensAt: '08:00',
        closesAt: '14:00',
        now: evening,
      ),
      DeskStatus.closed,
    );
    expect(
      InstitutionSchedule.status(
        isActive: false,
        opensAt: '08:00',
        closesAt: '14:00',
        now: morning,
      ),
      DeskStatus.suspended,
    );
  });

  test('accent color and audit labels stay explicit', () {
    expect(InstitutionAccent.tryParse('#3D4F7C'), const Color(0xFF3D4F7C));
    expect(InstitutionAccent.tryParse('blue'), isNull);
    expect(auditActionLabel('institution_created'), 'إنشاء');
    expect(RoleAccess.canAccess(_user('system_admin'), '/admin/audit'), isTrue);
    expect(RoleAccess.canAccess(_user('institution_admin', institutionId: 2), '/admin/audit'), isFalse);
  });
}
