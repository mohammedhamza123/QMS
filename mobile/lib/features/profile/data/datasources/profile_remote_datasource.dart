import '../../../../core/constants/api_constants.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/network/dio_client.dart';

class ProfileRemoteDataSource {
  const ProfileRemoteDataSource(this._client);

  final DioClient _client;

  Future<Map<String, dynamic>> updateProfile({
    String? fullName,
    String? phone,
  }) async {
    final data = <String, dynamic>{};
    if (fullName != null) data['full_name'] = fullName;
    if (phone != null) data['phone'] = phone;

    final response = await _client.patchJson(ApiConstants.usersMe, data: data);
    return _requireData(response.data);
  }

  Future<void> changePassword({
    required String currentPassword,
    required String newPassword,
  }) async {
    await _client.postJson(
      ApiConstants.usersPassword,
      data: {'current_password': currentPassword, 'new_password': newPassword},
    );
  }

  Map<String, dynamic> _requireData(Map<String, dynamic>? data) {
    if (data == null) {
      throw const ServerException('استجابة فارغة من الخادم');
    }
    return data;
  }
}
