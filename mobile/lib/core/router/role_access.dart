import '../../features/auth/domain/entities/user.dart';

/// حارس المسارات. الخادم يبقى مصدر الصلاحية؛ هذا المنع للتجربة فقط.
abstract final class RoleAccess {
  static const String login = '/login';
  static const String register = '/register';

  static String homeLocation(User user) {
    if (user.isCitizen) return '/institutions';
    if (user.isStaff) return '/staff';
    final institutionId = user.institutionId;
    if (user.isInstitutionAdmin && institutionId != null) {
      return '/admin/report/$institutionId';
    }
    if (user.isSystemAdmin) return '/admin/institutions';
    return '/home';
  }

  static bool canAccess(User user, String location) {
    if (_isShared(location)) return true;
    if (user.isSystemAdmin) return _allowsSystemAdmin(location);
    if (user.isInstitutionAdmin) return _allowsInstitutionAdmin(user, location);
    if (user.isStaff) return _allowsStaff(location);
    return _allowsCitizen(location);
  }

  static bool _isShared(String location) {
    return location == '/home' ||
        location == '/profile' ||
        location == '/notifications';
  }

  static bool _allowsCitizen(String location) {
    return location == '/institutions' ||
        location.startsWith('/institutions/') ||
        location.startsWith('/queue/');
  }

  static bool _allowsStaff(String location) {
    return location == '/staff' ||
        location.startsWith('/staff/') ||
        location.startsWith('/display/');
  }

  static bool _allowsInstitutionAdmin(User user, String location) {
    if (_allowsStaff(location)) return true;
    final adminInstitutionId = scopedAdminInstitutionId(location);
    if (adminInstitutionId != null)
      return adminInstitutionId == user.institutionId;
    final kioskInstitutionId = _kioskInstitutionId(location);
    if (kioskInstitutionId != null)
      return kioskInstitutionId == user.institutionId;
    return false;
  }

  static bool _allowsSystemAdmin(String location) {
    return location == '/admin' ||
        location.startsWith('/admin/') ||
        location == '/institutions' ||
        location.startsWith('/institutions/') ||
        location.startsWith('/kiosk/') ||
        location.startsWith('/display/');
  }

  static int? scopedAdminInstitutionId(String location) {
    final match = RegExp(
      r'^/admin/(?:services|members|report|announcements|hours)/(\d+)(?:/|$)',
    ).firstMatch(location);
    return match == null ? null : int.tryParse(match.group(1)!);
  }

  static int? _kioskInstitutionId(String location) {
    final match = RegExp(r'^/kiosk/(\d+)(?:/|$)').firstMatch(location);
    return match == null ? null : int.tryParse(match.group(1)!);
  }
}
