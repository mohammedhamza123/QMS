import '../../../../core/constants/api_constants.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/network/dio_client.dart';
import '../models/user_model.dart';

class AuthRemoteDataSource {
  const AuthRemoteDataSource(this._client);

  final DioClient _client;

  Future<Map<String, dynamic>> login({
    required String phone,
    required String password,
  }) async {
    final response = await _client.postJson(
      ApiConstants.authLogin,
      data: {'phone': phone, 'password': password},
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> register({
    required String fullName,
    required String phone,
    required String password,
  }) async {
    final response = await _client.postJson(
      ApiConstants.authRegister,
      data: {'full_name': fullName, 'phone': phone, 'password': password},
    );
    return _requireData(response.data);
  }

  Future<UserModel> getCurrentUser() async {
    final response = await _client.getJson(ApiConstants.usersMe);
    return UserModel.fromJson(_requireData(response.data));
  }

  Map<String, dynamic> _requireData(Map<String, dynamic>? data) {
    if (data == null) {
      throw const ServerException('استجابة فارغة من الخادم');
    }
    return data;
  }
}
