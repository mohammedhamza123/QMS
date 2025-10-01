import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import '../constants/api_constants.dart';
import '../error/exceptions.dart';
import 'auth_interceptor.dart';

class DioClient {
  DioClient({FlutterSecureStorage? secureStorage})
    : _secureStorage = secureStorage ?? const FlutterSecureStorage() {
    _dio = Dio(
      BaseOptions(
        baseUrl: ApiConstants.baseUrl,
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 15),
        headers: {'Accept': 'application/json'},
      ),
    );
    _dio.interceptors.add(AuthInterceptor(_secureStorage, _dio));
  }

  final FlutterSecureStorage _secureStorage;
  late final Dio _dio;

  Dio get dio => _dio;

  Future<Response<Map<String, dynamic>>> getJson(
    String path, {
    Map<String, dynamic>? queryParameters,
  }) async {
    try {
      final response = await _dio.get<Map<String, dynamic>>(
        path,
        queryParameters: queryParameters,
      );
      return response;
    } on DioException catch (error) {
      throw _mapDioError(error);
    }
  }

  Future<Response<List<dynamic>>> getList(
    String path, {
    Map<String, dynamic>? queryParameters,
  }) async {
    try {
      final response = await _dio.get<List<dynamic>>(
        path,
        queryParameters: queryParameters,
      );
      return response;
    } on DioException catch (error) {
      throw _mapDioError(error);
    }
  }

  Future<Response<Map<String, dynamic>>> postMultipart(
    String path,
    FormData data,
  ) async {
    try {
      final response = await _dio.post<Map<String, dynamic>>(path, data: data);
      return response;
    } on DioException catch (error) {
      throw _mapDioError(error);
    }
  }

  Future<Response<Map<String, dynamic>>> postJson(
    String path, {
    Map<String, dynamic>? data,
  }) async {
    try {
      final response = await _dio.post<Map<String, dynamic>>(path, data: data);
      return response;
    } on DioException catch (error) {
      throw _mapDioError(error);
    }
  }

  Future<Response<Map<String, dynamic>>> patchJson(
    String path, {
    Map<String, dynamic>? data,
  }) async {
    try {
      final response = await _dio.patch<Map<String, dynamic>>(path, data: data);
      return response;
    } on DioException catch (error) {
      throw _mapDioError(error);
    }
  }

  Future<Response<Map<String, dynamic>>> putJson(
    String path, {
    Map<String, dynamic>? data,
  }) async {
    try {
      final response = await _dio.put<Map<String, dynamic>>(path, data: data);
      return response;
    } on DioException catch (error) {
      throw _mapDioError(error);
    }
  }

  Future<Response<void>> delete(
    String path, {
    Map<String, dynamic>? queryParameters,
  }) async {
    try {
      return await _dio.delete<void>(path, queryParameters: queryParameters);
    } on DioException catch (error) {
      throw _mapDioError(error);
    }
  }

  Exception _mapDioError(DioException error) {
    if (error.type == DioExceptionType.connectionError ||
        error.type == DioExceptionType.connectionTimeout ||
        error.type == DioExceptionType.sendTimeout ||
        error.type == DioExceptionType.receiveTimeout) {
      return NetworkException(
        'تعذّر الاتصال بالخادم (${ApiConstants.baseUrl}). '
        'تأكد أن الخادم يعمل وأن عنوان API صحيح لهذه المنصة.',
      );
    }

    final data = error.response?.data;
    if (data is Map<String, dynamic>) {
      return ServerException(
        data['message']?.toString() ?? 'حدث خطأ في الخادم',
        code: data['code']?.toString(),
      );
    }

    if (error.response != null) {
      return ServerException('خطأ من الخادم (${error.response!.statusCode})');
    }

    return ServerException(error.message ?? 'حدث خطأ غير متوقع');
  }
}
