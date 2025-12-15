import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/error/exceptions.dart';
import '../../data/datasources/staff_remote_datasource.dart';

class StaffWaitingCubit extends Cubit<StaffWaitingState> {
  StaffWaitingCubit(this._remote) : super(const StaffWaitingInitial());

  final StaffRemoteDataSource _remote;

  Future<void> load(int serviceTypeId) async {
    emit(const StaffWaitingLoading());
    try {
      final waiting = await _remote.getWaitingList(serviceTypeId);
      final status = await _remote.getQueueStatus(serviceTypeId);
      emit(StaffWaitingLoaded(waiting: waiting, queueStatus: status));
    } on ServerException catch (error) {
      emit(StaffWaitingFailure(error.message));
    } on NetworkException catch (error) {
      emit(StaffWaitingFailure(error.message));
    }
  }

  Future<String?> reportDelay({
    required int serviceTypeId,
    required int delayMinutes,
    String? reason,
  }) async {
    try {
      final result = await _remote.reportDelay(
        serviceTypeId: serviceTypeId,
        delayMinutes: delayMinutes,
        reason: reason,
      );
      await load(serviceTypeId);
      final notified = result['notified_citizens'] as int? ?? 0;
      return 'تم إبلاغ $notified مواطناً بالتأخير';
    } on ServerException catch (error) {
      emit(StaffWaitingFailure(error.message));
      return null;
    } on NetworkException catch (error) {
      emit(StaffWaitingFailure(error.message));
      return null;
    }
  }
}

abstract class StaffWaitingState extends Equatable {
  const StaffWaitingState();
  @override
  List<Object?> get props => [];
}

class StaffWaitingInitial extends StaffWaitingState {
  const StaffWaitingInitial();
}

class StaffWaitingLoading extends StaffWaitingState {
  const StaffWaitingLoading();
}

class StaffWaitingLoaded extends StaffWaitingState {
  const StaffWaitingLoaded({required this.waiting, required this.queueStatus});

  final List<Map<String, dynamic>> waiting;
  final Map<String, dynamic> queueStatus;

  @override
  List<Object?> get props => [waiting, queueStatus];
}

class StaffWaitingFailure extends StaffWaitingState {
  const StaffWaitingFailure(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}
