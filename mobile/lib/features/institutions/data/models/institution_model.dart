import '../../domain/entities/institution.dart';

class InstitutionModel extends Institution {
  const InstitutionModel({
    required super.id,
    required super.name,
    required super.address,
    required super.isActive,
    required super.category,
    required super.opensAt,
    required super.closesAt,
    super.logoUrl,
    super.accentColor,
    super.description,
  });

  factory InstitutionModel.fromJson(Map<String, dynamic> json) {
    return InstitutionModel(
      id: json['id'] as int,
      name: json['name'] as String,
      address: json['address'] as String,
      isActive: json['is_active'] as bool,
      category: json['category'] as String? ?? 'government',
      opensAt: _clock(json['opens_at']),
      closesAt: _clock(json['closes_at']),
      logoUrl: json['logo_url'] as String?,
      accentColor: json['accent_color'] as String?,
      description: json['description'] as String?,
    );
  }
}

class InstitutionDirectoryItemModel extends InstitutionDirectoryItem {
  const InstitutionDirectoryItemModel({
    required super.id,
    required super.name,
    required super.address,
    required super.isActive,
    required super.category,
    required super.opensAt,
    required super.closesAt,
    super.logoUrl,
    super.accentColor,
    required super.totalWaiting,
    required super.estimatedWaitMinutes,
    required super.queueLoad,
    required super.activeServiceCount,
    super.announcements,
    super.queues,
    super.description,
  });

  factory InstitutionDirectoryItemModel.fromJson(Map<String, dynamic> json) {
    return InstitutionDirectoryItemModel(
      id: json['id'] as int,
      name: json['name'] as String,
      address: json['address'] as String,
      isActive: json['is_active'] as bool,
      category: json['category'] as String? ?? 'government',
      opensAt: _clock(json['opens_at']),
      closesAt: _clock(json['closes_at']),
      logoUrl: json['logo_url'] as String?,
      accentColor: json['accent_color'] as String?,
      description: json['description'] as String?,
      totalWaiting: json['total_waiting'] as int? ?? 0,
      estimatedWaitMinutes: json['estimated_wait_minutes'] as int? ?? 0,
      queueLoad: json['queue_load'] as String? ?? 'calm',
      activeServiceCount: json['active_service_count'] as int? ?? 0,
      announcements: _announcements(json['announcements']),
      queues: _queues(json['queues']),
    );
  }
}

String _clock(Object? value) {
  if (value is String && value.length >= 5) return value.substring(0, 5);
  return '00:00';
}

List<InstitutionAnnouncement> _announcements(Object? value) {
  if (value is! List) return const [];
  return [
    for (final item in value)
      if (item is Map)
        InstitutionAnnouncementModel.fromJson(Map<String, dynamic>.from(item)),
  ];
}

List<ServiceType> _queues(Object? value) {
  if (value is! List) return const [];
  return [
    for (final item in value)
      if (item is Map)
        ServiceTypeModel.fromJson(Map<String, dynamic>.from(item)),
  ];
}

class InstitutionAnnouncementModel extends InstitutionAnnouncement {
  const InstitutionAnnouncementModel({
    required super.id,
    required super.institutionId,
    required super.title,
    required super.body,
    required super.kind,
    super.isPinned,
  });

  factory InstitutionAnnouncementModel.fromJson(Map<String, dynamic> json) {
    return InstitutionAnnouncementModel(
      id: json['id'] as int,
      institutionId: json['institution_id'] as int,
      title: json['title'] as String,
      body: json['body'] as String,
      kind: json['kind'] as String,
      isPinned: json['is_pinned'] as bool? ?? false,
    );
  }
}

class InstitutionDetailModel extends InstitutionDetail {
  const InstitutionDetailModel({
    required super.institution,
    required super.announcements,
    required super.totalWaiting,
    required super.estimatedWaitMinutes,
    required super.queueLoad,
  });

  factory InstitutionDetailModel.fromJson(Map<String, dynamic> json) {
    final institutionJson = json['institution'] as Map<String, dynamic>;
    final announcementsJson = json['announcements'] as List<dynamic>? ?? [];
    return InstitutionDetailModel(
      institution: InstitutionModel.fromJson(institutionJson),
      announcements: announcementsJson
          .map(
            (item) => InstitutionAnnouncementModel.fromJson(
              item as Map<String, dynamic>,
            ),
          )
          .toList(),
      totalWaiting: json['total_waiting'] as int? ?? 0,
      estimatedWaitMinutes: json['estimated_wait_minutes'] as int? ?? 0,
      queueLoad: json['queue_load'] as String? ?? 'calm',
    );
  }
}

class ServiceTypeModel extends ServiceType {
  const ServiceTypeModel({
    required super.id,
    required super.institutionId,
    required super.name,
    required super.defaultServiceMinutes,
    required super.isActive,
    required super.waitingCount,
    required super.estimatedWaitMinutes,
    super.description,
    super.queueState,
    super.capacity,
  });

  factory ServiceTypeModel.fromJson(Map<String, dynamic> json) {
    return ServiceTypeModel(
      id: json['id'] as int,
      institutionId: json['institution_id'] as int,
      name: json['name'] as String,
      defaultServiceMinutes: json['default_service_minutes'] as int,
      isActive: json['is_active'] as bool,
      waitingCount: json['waiting_count'] as int,
      estimatedWaitMinutes: json['estimated_wait_minutes'] as int,
      description: json['description'] as String?,
      queueState: json['queue_state'] as String? ?? 'open',
      capacity: json['capacity'] as int?,
    );
  }
}
