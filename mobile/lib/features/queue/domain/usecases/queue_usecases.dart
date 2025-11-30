import 'package:dartz/dartz.dart';
import 'package:equatable/equatable.dart';

import '../../../../core/error/failures.dart';
import '../../../../core/usecase/usecase.dart';
import '../entities/ticket.dart';
import '../repositories/queue_repository.dart';

class JoinQueue implements UseCase<Either<Failure, Ticket>, JoinQueueParams> {
  const JoinQueue(this._repository);

  final QueueRepository _repository;

  @override
  Future<Either<Failure, Ticket>> call(JoinQueueParams params) {
    return _repository.joinQueue(params.serviceTypeId);
  }
}

class JoinQueueParams extends Equatable {
  const JoinQueueParams({required this.serviceTypeId});

  final int serviceTypeId;

  @override
  List<Object?> get props => [serviceTypeId];
}

class GetMyTicket implements UseCase<Either<Failure, Ticket>, NoParams> {
  const GetMyTicket(this._repository);

  final QueueRepository _repository;

  @override
  Future<Either<Failure, Ticket>> call(NoParams params) {
    return _repository.getMyTicket();
  }
}

class CancelTicket implements UseCase<Either<Failure, void>, int> {
  const CancelTicket(this._repository);

  final QueueRepository _repository;

  @override
  Future<Either<Failure, void>> call(int ticketId) {
    return _repository.cancelTicket(ticketId);
  }
}
