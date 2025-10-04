import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import '../constants/api_constants.dart';

class AuthInterceptor extends Interceptor {
  AuthInterceptor(this._secureStorage, this._dio);

  final FlutterSecureStorage _secureStorage;
  final Dio _dio;

  static const _accessTokenKey = 'access_token';
  static const _refreshTokenKey = 'refresh_token';

  @override
  Future<void> onRequest(
    RequestOptions options,
    RequestInterceptorHandler handler,
  ) async {
    final accessToken = await _secureStorage.read(key: _accessTokenKey);
    if (accessToken != null && accessToken.isNotEmpty) {
      options.headers['Authorization'] = 'Bearer $accessToken';
    }
    handler.next(options);
  }

  @override
  Future<void> onError(
    DioException err,
    ErrorInterceptorHandler handler,
  ) async {
    if (err.response?.statusCode != 401 ||
        err.requestOptions.path.contains(ApiConstants.authRefresh)) {
      handler.next(err);
      return;
    }

    final refreshToken = await _secureStorage.read(key: _refreshTokenKey);
    if (refreshToken == null) {
      handler.next(err);
      return;
    }

    try {
      final refreshResponse = await _dio.post<Map<String, dynamic>>(
        ApiConstants.authRefresh,
        data: {'refresh_token': refreshToken},
      );
      final newAccessToken = refreshResponse.data?['access_token'] as String?;
      final newRefreshToken = refreshResponse.data?['refresh_token'] as String?;

      if (newAccessToken == null) {
        handler.next(err);
        return;
      }

      await _secureStorage.write(key: _accessTokenKey, value: newAccessToken);
      if (newRefreshToken != null) {
        await _secureStorage.write(
          key: _refreshTokenKey,
          value: newRefreshToken,
        );
      }

      final retryOptions = err.requestOptions;
      retryOptions.headers['Authorization'] = 'Bearer $newAccessToken';
      final retryResponse = await _dio.fetch<dynamic>(retryOptions);
      handler.resolve(retryResponse);
    } on DioException {
      handler.next(err);
    }
  }
}
