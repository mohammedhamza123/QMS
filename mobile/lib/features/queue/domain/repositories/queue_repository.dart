import 'package:dartz/dartz.dart';

import '../../../../core/error/failures.dart';
import '../entities/ticket.dart';

abstract class QueueRepository {
  Future<Either<Failure, Ticket>> joinQueue(int serviceTypeId);

  Future<Either<Failure, Ticket>> getMyTicket();

  Future<Either<Failure, void>> cancelTicket(int ticketId);

  Stream<QueueStatus> watchQueueStatus({
    required int serviceTypeId,
    required String accessToken,
  });
}
