import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/usecase/usecase.dart';
import '../../domain/entities/ticket.dart';
import '../../domain/usecases/queue_usecases.dart';

part 'queue_event.dart';
part 'queue_state.dart';

class QueueBloc extends Bloc<QueueEvent, QueueState> {
  QueueBloc({
    required JoinQueue joinQueue,
    required GetMyTicket getMyTicket,
    required CancelTicket cancelTicket,
  }) : _joinQueue = joinQueue,
       _getMyTicket = getMyTicket,
       _cancelTicket = cancelTicket,
       super(const QueueInitial()) {
    on<QueueJoinRequested>(_onJoinRequested);
    on<QueueLoadMyTicketRequested>(_onLoadMyTicket);
    on<QueueCancelRequested>(_onCancelRequested);
    on<QueueStatusUpdated>(_onStatusUpdated);
  }

  final JoinQueue _joinQueue;
  final GetMyTicket _getMyTicket;
  final CancelTicket _cancelTicket;

  Future<void> _onJoinRequested(
    QueueJoinRequested event,
    Emitter<QueueState> emit,
  ) async {
    emit(const QueueLoading());
    final result = await _joinQueue(
      JoinQueueParams(serviceTypeId: event.serviceTypeId),
    );
    result.fold(
      (failure) => emit(QueueFailure(failure.message)),
      (ticket) => emit(QueueLoaded(ticket)),
    );
  }

  Future<void> _onLoadMyTicket(
    QueueLoadMyTicketRequested event,
    Emitter<QueueState> emit,
  ) async {
    emit(const QueueLoading());
    final result = await _getMyTicket(const NoParams());
    result.fold(
      (failure) => emit(QueueFailure(failure.message)),
      (ticket) => emit(QueueLoaded(ticket)),
    );
  }

  Future<void> _onCancelRequested(
    QueueCancelRequested event,
    Emitter<QueueState> emit,
  ) async {
    emit(const QueueLoading());
    final result = await _cancelTicket(event.ticketId);
    result.fold(
      (failure) => emit(QueueFailure(failure.message)),
      (_) => emit(const QueueCancelled()),
    );
  }

  void _onStatusUpdated(QueueStatusUpdated event, Emitter<QueueState> emit) {
    if (state is QueueLoaded) {
      final current = state as QueueLoaded;
      emit(current.copyWith(liveStatus: event.status));
    }
  }
}
