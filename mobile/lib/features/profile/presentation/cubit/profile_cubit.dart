import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/error/exceptions.dart';
import '../../data/datasources/profile_remote_datasource.dart';

class ProfileCubit extends Cubit<ProfileState> {
  ProfileCubit(this._remote) : super(const ProfileInitial());

  final ProfileRemoteDataSource _remote;

  Future<void> updateProfile({String? fullName, String? phone}) async {
    emit(const ProfileLoading());
    try {
      await _remote.updateProfile(fullName: fullName, phone: phone);
      emit(const ProfileSuccess('تم تحديث الملف الشخصي'));
    } on ServerException catch (error) {
      emit(ProfileFailure(error.message));
    } on NetworkException catch (error) {
      emit(ProfileFailure(error.message));
    }
  }

  Future<void> changePassword({
    required String currentPassword,
    required String newPassword,
  }) async {
    emit(const ProfileLoading());
    try {
      await _remote.changePassword(
        currentPassword: currentPassword,
        newPassword: newPassword,
      );
      emit(const ProfileSuccess('تم تغيير كلمة المرور'));
    } on ServerException catch (error) {
      emit(ProfileFailure(error.message));
    } on NetworkException catch (error) {
      emit(ProfileFailure(error.message));
    }
  }
}

abstract class ProfileState extends Equatable {
  const ProfileState();

  @override
  List<Object?> get props => [];
}

class ProfileInitial extends ProfileState {
  const ProfileInitial();
}

class ProfileLoading extends ProfileState {
  const ProfileLoading();
}

class ProfileSuccess extends ProfileState {
  const ProfileSuccess(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}

class ProfileFailure extends ProfileState {
  const ProfileFailure(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}
