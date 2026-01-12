import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/error/exceptions.dart';
import '../../data/datasources/notifications_remote_datasource.dart';

class NotificationsCubit extends Cubit<NotificationsState> {
  NotificationsCubit(this._remote) : super(const NotificationsInitial());

  final NotificationsRemoteDataSource _remote;

  Future<void> load() async {
    emit(const NotificationsLoading());
    try {
      final items = await _remote.getNotifications();
      emit(NotificationsLoaded(items));
    } on ServerException catch (error) {
      emit(NotificationsFailure(error.message));
    } on NetworkException catch (error) {
      emit(NotificationsFailure(error.message));
    }
  }
}

abstract class NotificationsState extends Equatable {
  const NotificationsState();

  @override
  List<Object?> get props => [];
}

class NotificationsInitial extends NotificationsState {
  const NotificationsInitial();
}

class NotificationsLoading extends NotificationsState {
  const NotificationsLoading();
}

class NotificationsLoaded extends NotificationsState {
  const NotificationsLoaded(this.notifications);

  final List<Map<String, dynamic>> notifications;

  @override
  List<Object?> get props => [notifications];
}

class NotificationsFailure extends NotificationsState {
  const NotificationsFailure(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}
