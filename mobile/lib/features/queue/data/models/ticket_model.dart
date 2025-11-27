import '../../domain/entities/ticket.dart';

class TicketModel extends Ticket {
  const TicketModel({
    required super.id,
    required super.ticketNumber,
    required super.status,
    required super.institutionId,
    required super.serviceTypeId,
    required super.position,
    required super.peopleAhead,
    required super.estimatedWaitMinutes,
    required super.institutionName,
    required super.serviceTypeName,
    super.nowServingNumber,
  });

  factory TicketModel.fromJson(Map<String, dynamic> json) {
    return TicketModel(
      id: json['id'] as int,
      ticketNumber: json['ticket_number'] as int,
      status: json['status'] as String,
      institutionId: json['institution_id'] as int,
      serviceTypeId: json['service_type_id'] as int,
      position: json['position'] as int,
      peopleAhead: json['people_ahead'] as int,
      estimatedWaitMinutes: json['estimated_wait_minutes'] as int,
      institutionName: json['institution_name'] as String,
      serviceTypeName: json['service_type_name'] as String,
      nowServingNumber: json['now_serving_number'] as int?,
    );
  }
}

class QueueStatusModel extends QueueStatus {
  const QueueStatusModel({
    required super.serviceTypeId,
    required super.waitingCount,
    required super.estimatedWaitMinutes,
    required super.averageServiceMinutes,
    super.nowServingNumber,
  });

  factory QueueStatusModel.fromJson(Map<String, dynamic> json) {
    return QueueStatusModel(
      serviceTypeId: json['service_type_id'] as int,
      waitingCount: json['waiting_count'] as int,
      estimatedWaitMinutes: json['estimated_wait_minutes'] as int,
      averageServiceMinutes: json['average_service_minutes'] as int,
      nowServingNumber: json['now_serving_number'] as int?,
    );
  }
}
