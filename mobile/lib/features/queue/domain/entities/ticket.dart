import 'package:equatable/equatable.dart';

class Ticket extends Equatable {
  const Ticket({
    required this.id,
    required this.ticketNumber,
    required this.status,
    required this.institutionId,
    required this.serviceTypeId,
    required this.position,
    required this.peopleAhead,
    required this.estimatedWaitMinutes,
    required this.institutionName,
    required this.serviceTypeName,
    this.nowServingNumber,
  });

  final int id;
  final int ticketNumber;
  final String status;
  final int institutionId;
  final int serviceTypeId;
  final int position;
  final int peopleAhead;
  final int estimatedWaitMinutes;
  final String institutionName;
  final String serviceTypeName;
  final int? nowServingNumber;

  @override
  List<Object?> get props => [
    id,
    ticketNumber,
    status,
    institutionId,
    serviceTypeId,
    position,
    peopleAhead,
    estimatedWaitMinutes,
    institutionName,
    serviceTypeName,
    nowServingNumber,
  ];
}

class QueueStatus extends Equatable {
  const QueueStatus({
    required this.serviceTypeId,
    required this.waitingCount,
    required this.estimatedWaitMinutes,
    required this.averageServiceMinutes,
    this.nowServingNumber,
  });

  final int serviceTypeId;
  final int waitingCount;
  final int estimatedWaitMinutes;
  final int averageServiceMinutes;
  final int? nowServingNumber;

  @override
  List<Object?> get props => [
    serviceTypeId,
    waitingCount,
    estimatedWaitMinutes,
    averageServiceMinutes,
    nowServingNumber,
  ];
}
