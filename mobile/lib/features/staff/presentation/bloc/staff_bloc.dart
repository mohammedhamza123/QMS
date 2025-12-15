import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/error/exceptions.dart';
import '../../data/datasources/staff_remote_datasource.dart';

abstract class StaffState extends Equatable {
  const StaffState();

  @override
  List<Object?> get props => [];
}

class StaffInitial extends StaffState {
  const StaffInitial();
}

class StaffLoading extends StaffState {
  const StaffLoading();
}

class StaffActionSuccess extends StaffState {
  const StaffActionSuccess(this.message, this.ticketNumber);

  final String message;
  final int ticketNumber;

  @override
  List<Object?> get props => [message, ticketNumber];
}

class StaffFailure extends StaffState {
  const StaffFailure(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}

class StaffBloc extends Cubit<StaffState> {
  StaffBloc(this._remote) : super(const StaffInitial());

  final StaffRemoteDataSource _remote;
  int? _currentTicketId;

  Future<void> callNext(int serviceTypeId) async {
    emit(const StaffLoading());
    try {
      final data = await _remote.callNext(serviceTypeId);
      final ticket = data['ticket'] as Map<String, dynamic>;
      _currentTicketId = ticket['id'] as int;
      emit(
        StaffActionSuccess(
          'تم استدعاء ${data['citizen_name']}',
          ticket['ticket_number'] as int,
        ),
      );
    } on ServerException catch (error) {
      emit(StaffFailure(error.message));
    } on NetworkException catch (error) {
      emit(StaffFailure(error.message));
    }
  }

  Future<void> completeCurrent() async {
    if (_currentTicketId == null) {
      emit(const StaffFailure('لا يوجد عميل قيد الخدمة'));
      return;
    }
    emit(const StaffLoading());
    try {
      final data = await _remote.completeTicket(_currentTicketId!);
      final ticket = data['ticket'] as Map<String, dynamic>;
      _currentTicketId = null;
      emit(
        StaffActionSuccess('تم إنهاء الخدمة', ticket['ticket_number'] as int),
      );
    } on ServerException catch (error) {
      emit(StaffFailure(error.message));
    } on NetworkException catch (error) {
      emit(StaffFailure(error.message));
    }
  }

  Future<void> skipCurrent() async {
    if (_currentTicketId == null) {
      emit(const StaffFailure('لا يوجد عميل قيد الخدمة'));
      return;
    }
    emit(const StaffLoading());
    try {
      final data = await _remote.skipTicket(_currentTicketId!);
      final ticket = data['ticket'] as Map<String, dynamic>;
      _currentTicketId = null;
      emit(
        StaffActionSuccess('تم تخطي العميل', ticket['ticket_number'] as int),
      );
    } on ServerException catch (error) {
      emit(StaffFailure(error.message));
    } on NetworkException catch (error) {
      emit(StaffFailure(error.message));
    }
  }
}
