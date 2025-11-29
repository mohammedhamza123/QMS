part of 'queue_bloc.dart';

abstract class QueueEvent extends Equatable {
  const QueueEvent();

  @override
  List<Object?> get props => [];
}

class QueueJoinRequested extends QueueEvent {
  const QueueJoinRequested({required this.serviceTypeId});

  final int serviceTypeId;

  @override
  List<Object?> get props => [serviceTypeId];
}

class QueueLoadMyTicketRequested extends QueueEvent {
  const QueueLoadMyTicketRequested();
}

class QueueCancelRequested extends QueueEvent {
  const QueueCancelRequested({required this.ticketId});

  final int ticketId;

  @override
  List<Object?> get props => [ticketId];
}

class QueueStatusUpdated extends QueueEvent {
  const QueueStatusUpdated(this.status);

  final QueueStatus status;

  @override
  List<Object?> get props => [status];
}
