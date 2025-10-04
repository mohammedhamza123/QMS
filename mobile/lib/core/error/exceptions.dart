class ServerException implements Exception {
  const ServerException(this.message, {this.code});

  final String message;
  final String? code;
}

class NetworkException implements Exception {
  const NetworkException([this.message = 'تحقق من اتصال الإنترنت']);

  final String message;
}

class CacheException implements Exception {
  const CacheException([this.message = 'خطأ في التخزين المحلي']);

  final String message;
}
