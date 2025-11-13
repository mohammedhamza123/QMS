import 'package:equatable/equatable.dart';

class Institution extends Equatable {
  const Institution({
    required this.id,
    required this.name,
    required this.address,
    required this.isActive,
    required this.category,
    required this.opensAt,
    required this.closesAt,
    this.logoUrl,
    this.accentColor,
    this.description,
  });

  final int id;
  final String name;
  final String address;
  final bool isActive;
  final String category;
  final String opensAt;
  final String closesAt;
  final String? logoUrl;
  final String? accentColor;
  final String? description;

  @override
  List<Object?> get props => [
    id,
    name,
    address,
    isActive,
    category,
    opensAt,
    closesAt,
    logoUrl,
    accentColor,
    description,
  ];
}

class InstitutionDirectoryItem extends Institution {
  const InstitutionDirectoryItem({
    required super.id,
    required super.name,
    required super.address,
    required super.isActive,
    required super.category,
    required super.opensAt,
    required super.closesAt,
    super.logoUrl,
    super.accentColor,
    required this.totalWaiting,
    required this.estimatedWaitMinutes,
    required this.queueLoad,
    required this.activeServiceCount,
    this.announcements = const [],
    this.queues = const [],
    super.description,
  });

  final int totalWaiting;
  final int estimatedWaitMinutes;
  final String queueLoad;
  final int activeServiceCount;
  final List<InstitutionAnnouncement> announcements;
  final List<ServiceType> queues;

  @override
  List<Object?> get props => [
    ...super.props,
    totalWaiting,
    estimatedWaitMinutes,
    queueLoad,
    activeServiceCount,
    announcements,
    queues,
  ];
}

class InstitutionAnnouncement extends Equatable {
  const InstitutionAnnouncement({
    required this.id,
    required this.institutionId,
    required this.title,
    required this.body,
    required this.kind,
    this.isPinned = false,
  });

  final int id;
  final int institutionId;
  final String title;
  final String body;
  final String kind;
  final bool isPinned;

  @override
  List<Object?> get props => [id, institutionId, title, body, kind, isPinned];
}

class InstitutionDetail extends Equatable {
  const InstitutionDetail({
    required this.institution,
    required this.announcements,
    required this.totalWaiting,
    required this.estimatedWaitMinutes,
    required this.queueLoad,
  });

  final Institution institution;
  final List<InstitutionAnnouncement> announcements;
  final int totalWaiting;
  final int estimatedWaitMinutes;
  final String queueLoad;

  @override
  List<Object?> get props => [
    institution,
    announcements,
    totalWaiting,
    estimatedWaitMinutes,
    queueLoad,
  ];
}

class ServiceType extends Equatable {
  const ServiceType({
    required this.id,
    required this.institutionId,
    required this.name,
    required this.defaultServiceMinutes,
    required this.isActive,
    required this.waitingCount,
    required this.estimatedWaitMinutes,
    this.description,
    this.queueState = 'open',
    this.capacity,
  });

  final int id;
  final int institutionId;
  final String name;
  final int defaultServiceMinutes;
  final bool isActive;
  final int waitingCount;
  final int estimatedWaitMinutes;
  final String? description;
  final String queueState;
  final int? capacity;

  @override
  List<Object?> get props => [
    id,
    institutionId,
    name,
    defaultServiceMinutes,
    isActive,
    waitingCount,
    estimatedWaitMinutes,
    description,
    queueState,
    capacity,
  ];
}
