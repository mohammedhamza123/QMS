import 'package:dartz/dartz.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import '../../../../core/error/exceptions.dart';
import '../../../../core/error/failures.dart';
import '../../../../core/storage/storage_keys.dart';
import '../../../notifications/data/datasources/notifications_remote_datasource.dart';
import '../../domain/entities/auth_session.dart';
import '../../domain/entities/user.dart';
import '../../domain/repositories/auth_repository.dart';
import '../datasources/auth_remote_datasource.dart';
import '../models/user_model.dart';

class AuthRepositoryImpl implements AuthRepository {
  AuthRepositoryImpl(this._remote, this._secureStorage, this._notifications);

  final AuthRemoteDataSource _remote;
  final FlutterSecureStorage _secureStorage;
  final NotificationsRemoteDataSource _notifications;

  static const _accessTokenKey = 'access_token';
  static const _refreshTokenKey = 'refresh_token';

  @override
  Future<Either<Failure, AuthSession>> login({
    required String phone,
    required String password,
  }) async {
    return _authenticate(() => _remote.login(phone: phone, password: password));
  }

  @override
  Future<Either<Failure, AuthSession>> register({
    required String fullName,
    required String phone,
    required String password,
  }) async {
    return _authenticate(
      () => _remote.register(
        fullName: fullName,
        phone: phone,
        password: password,
      ),
    );
  }

  Future<Either<Failure, AuthSession>> _authenticate(
    Future<Map<String, dynamic>> Function() request,
  ) async {
    try {
      final data = await request();
      final user = UserModel.fromJson(data['user'] as Map<String, dynamic>);
      final tokens = data['tokens'] as Map<String, dynamic>;
      final accessToken = tokens['access_token'] as String;
      final refreshToken = tokens['refresh_token'] as String;

      await _secureStorage.write(key: _accessTokenKey, value: accessToken);
      await _secureStorage.write(key: _refreshTokenKey, value: refreshToken);

      return Right(AuthSession(user: user, accessToken: accessToken));
    } on ServerException catch (error) {
      return Left(ServerFailure(error.message));
    } on NetworkException catch (error) {
      return Left(NetworkFailure(error.message));
    }
  }

  @override
  Future<Either<Failure, User>> getCurrentUser() async {
    try {
      final user = await _remote.getCurrentUser();
      return Right(user);
    } on ServerException catch (error) {
      return Left(ServerFailure(error.message));
    } on NetworkException catch (error) {
      return Left(NetworkFailure(error.message));
    }
  }

  @override
  Future<Either<Failure, void>> logout() async {
    try {
      await _stopPushOnThisDevice();
      await _secureStorage.delete(key: _accessTokenKey);
      await _secureStorage.delete(key: _refreshTokenKey);
      return const Right(null);
    } on CacheException catch (error) {
      return Left(CacheFailure(error.message));
    }
  }

  Future<void> _stopPushOnThisDevice() async {
    final token = await _secureStorage.read(key: StorageKeys.fcmToken);
    if (token == null || token.isEmpty) {
      return;
    }
    try {
      await _notifications.unregisterDevice(fcmToken: token);
    } on ServerException {
      // الخروج يكمل حتى لو تعذّر إيقاف الجهاز على الخادم.
    } on NetworkException {
      // الجهاز قد يكون دون اتصال، والخروج المحلي يبقى مطلوباً.
    }
    await _secureStorage.delete(key: StorageKeys.fcmToken);
  }

  Future<String?> readAccessToken() {
    return _secureStorage.read(key: _accessTokenKey);
  }
}
