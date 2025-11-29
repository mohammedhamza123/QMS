part of 'queue_bloc.dart';

abstract class QueueState extends Equatable {
  const QueueState();

  @override
  List<Object?> get props => [];
}

class QueueInitial extends QueueState {
  const QueueInitial();
}

class QueueLoading extends QueueState {
  const QueueLoading();
}

class QueueLoaded extends QueueState {
  const QueueLoaded(this.ticket, {this.liveStatus});

  final Ticket ticket;
  final QueueStatus? liveStatus;

  QueueLoaded copyWith({QueueStatus? liveStatus}) {
    return QueueLoaded(ticket, liveStatus: liveStatus ?? this.liveStatus);
  }

  @override
  List<Object?> get props => [ticket, liveStatus];
}

class QueueCancelled extends QueueState {
  const QueueCancelled();
}

class QueueFailure extends QueueState {
  const QueueFailure(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}
