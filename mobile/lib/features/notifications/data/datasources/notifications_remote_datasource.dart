import '../../../../core/constants/api_constants.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/network/dio_client.dart';

class NotificationsRemoteDataSource {
  const NotificationsRemoteDataSource(this._client);

  final DioClient _client;

  Future<List<Map<String, dynamic>>> getNotifications({int limit = 20}) async {
    final response = await _client.getList(
      ApiConstants.notifications,
      queryParameters: {'limit': limit},
    );
    final items = response.data ?? [];
    return items.cast<Map<String, dynamic>>();
  }

  Future<Map<String, dynamic>> registerDevice({
    required String fcmToken,
    required String platform,
  }) async {
    final response = await _client.postJson(
      ApiConstants.notificationsDevices,
      data: {'fcm_token': fcmToken, 'platform': platform},
    );
    return _requireData(response.data);
  }

  Future<void> unregisterDevice({required String fcmToken}) async {
    await _client.delete(
      ApiConstants.notificationsDevices,
      queryParameters: {'fcm_token': fcmToken},
    );
  }

  Map<String, dynamic> _requireData(Map<String, dynamic>? data) {
    if (data == null) {
      throw const ServerException('استجابة فارغة من الخادم');
    }
    return data;
  }
}
