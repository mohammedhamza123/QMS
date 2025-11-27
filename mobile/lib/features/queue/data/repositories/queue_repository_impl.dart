import 'package:dartz/dartz.dart';

import '../../../../core/error/exceptions.dart';
import '../../../../core/error/failures.dart';
import '../../../../core/network/ws_client.dart';
import '../../domain/entities/ticket.dart';
import '../../domain/repositories/queue_repository.dart';
import '../datasources/queue_remote_datasource.dart';
import '../models/ticket_model.dart';

class QueueRepositoryImpl implements QueueRepository {
  QueueRepositoryImpl(this._remote, this._wsClient);

  final QueueRemoteDataSource _remote;
  final WsClient _wsClient;

  @override
  Future<Either<Failure, Ticket>> joinQueue(int serviceTypeId) async {
    try {
      final ticket = await _remote.joinQueue(serviceTypeId);
      return Right(ticket);
    } on ServerException catch (error) {
      return Left(ServerFailure(error.message));
    } on NetworkException catch (error) {
      return Left(NetworkFailure(error.message));
    }
  }

  @override
  Future<Either<Failure, Ticket>> getMyTicket() async {
    try {
      final ticket = await _remote.getMyTicket();
      return Right(ticket);
    } on ServerException catch (error) {
      return Left(ServerFailure(error.message));
    } on NetworkException catch (error) {
      return Left(NetworkFailure(error.message));
    }
  }

  @override
  Future<Either<Failure, void>> cancelTicket(int ticketId) async {
    try {
      await _remote.cancelTicket(ticketId);
      return const Right(null);
    } on ServerException catch (error) {
      return Left(ServerFailure(error.message));
    } on NetworkException catch (error) {
      return Left(NetworkFailure(error.message));
    }
  }

  @override
  Stream<QueueStatus> watchQueueStatus({
    required int serviceTypeId,
    required String accessToken,
  }) {
    _wsClient.connect(serviceTypeId: serviceTypeId, accessToken: accessToken);
    return _wsClient.messages
        .where((message) => message['event'] == 'queue_status')
        .map((message) {
          final payload = message['payload'] as Map<String, dynamic>;
          return QueueStatusModel.fromJson(payload);
        });
  }
}
