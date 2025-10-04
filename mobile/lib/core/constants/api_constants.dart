import 'api_config.dart';

class ApiConstants {
  static String get baseUrl => ApiConfig.baseUrl;
  static String get wsBaseUrl => ApiConfig.wsBaseUrl;
  static const String apiPrefix = '/api/v1';

  static const String authRegister = '$apiPrefix/auth/register';
  static const String authLogin = '$apiPrefix/auth/login';
  static const String authRefresh = '$apiPrefix/auth/refresh';
  static const String usersMe = '$apiPrefix/users/me';
  static const String usersPassword = '$apiPrefix/users/me/password';

  static const String institutions = '$apiPrefix/institutions';
  static const String institutionLogos = '$apiPrefix/institutions/logos';
  static const String institutionsDirectory =
      '$apiPrefix/institutions/directory';

  static const String queueJoin = '$apiPrefix/queue/join';
  static const String queueMyTicket = '$apiPrefix/queue/my-ticket';
  static const String staffCallNext = '$apiPrefix/staff/call-next';
  static const String staffDelays = '$apiPrefix/staff/delays';

  static const String systemReport = '$apiPrefix/reports/system';
  static const String auditLogs = '$apiPrefix/audit';
  static const String notifications = '$apiPrefix/notifications';
  static const String notificationsDevices = '$apiPrefix/notifications/devices';
  static const String realtimeConnections = '$apiPrefix/realtime/connections';

  static String institution(int institutionId) =>
      '$apiPrefix/institutions/$institutionId';

  static String institutionHours(int institutionId) =>
      '$apiPrefix/institutions/$institutionId/hours';

  static String institutionDetail(int institutionId) =>
      '$apiPrefix/institutions/$institutionId/detail';

  static String institutionMembers(int institutionId) =>
      '$apiPrefix/institutions/$institutionId/members';

  static String institutionMember(int institutionId, int memberId) =>
      '$apiPrefix/institutions/$institutionId/members/$memberId';

  static String memberAssignments(int institutionId, int memberId) =>
      '$apiPrefix/institutions/$institutionId/members/$memberId/assignments';

  static String institutionAnnouncements(int institutionId) =>
      '$apiPrefix/institutions/$institutionId/announcements';

  static String institutionAnnouncement(
    int institutionId,
    int announcementId,
  ) => '$apiPrefix/institutions/$institutionId/announcements/$announcementId';

  static String institutionServiceTypes(int institutionId) =>
      '$apiPrefix/institutions/$institutionId/service-types';

  static String institutionServiceType(int institutionId, int serviceTypeId) =>
      '$apiPrefix/institutions/$institutionId/service-types/$serviceTypeId';

  static String cancelTicket(int ticketId) =>
      '$apiPrefix/queue/tickets/$ticketId';

  static String queueStatus(int serviceTypeId) =>
      '$apiPrefix/queue/service-types/$serviceTypeId/status';

  static String queueWaiting(int serviceTypeId) =>
      '$apiPrefix/queue/service-types/$serviceTypeId/waiting';

  static String completeTicket(int ticketId) =>
      '$apiPrefix/staff/tickets/$ticketId/complete';

  static String skipTicket(int ticketId) =>
      '$apiPrefix/staff/tickets/$ticketId/skip';

  static String institutionReport(int institutionId) =>
      '$apiPrefix/reports/institutions/$institutionId';

  static String queueWebSocket(int serviceTypeId, String token) =>
      '$wsBaseUrl/api/v1/ws/queue/$serviceTypeId?token=$token';
}
