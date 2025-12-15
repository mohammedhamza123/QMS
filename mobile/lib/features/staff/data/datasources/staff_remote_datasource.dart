import '../../../../core/constants/api_constants.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/network/dio_client.dart';

class StaffRemoteDataSource {
  const StaffRemoteDataSource(this._client);

  final DioClient _client;

  Future<Map<String, dynamic>> callNext(int serviceTypeId) async {
    final response = await _client.postJson(
      ApiConstants.staffCallNext,
      data: {'service_type_id': serviceTypeId},
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> completeTicket(int ticketId) async {
    final response = await _client.postJson(
      ApiConstants.completeTicket(ticketId),
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> skipTicket(int ticketId) async {
    final response = await _client.postJson(ApiConstants.skipTicket(ticketId));
    return _requireData(response.data);
  }

  Future<List<Map<String, dynamic>>> getWaitingList(int serviceTypeId) async {
    final response = await _client.getList(
      ApiConstants.queueWaiting(serviceTypeId),
    );
    final items = response.data ?? [];
    return items.cast<Map<String, dynamic>>();
  }

  Future<Map<String, dynamic>> reportDelay({
    required int serviceTypeId,
    required int delayMinutes,
    String? reason,
  }) async {
    final response = await _client.postJson(
      ApiConstants.staffDelays,
      data: {
        'service_type_id': serviceTypeId,
        'delay_minutes': delayMinutes,
        if (reason != null && reason.isNotEmpty) 'reason': reason,
      },
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> getQueueStatus(int serviceTypeId) async {
    final response = await _client.getJson(
      ApiConstants.queueStatus(serviceTypeId),
    );
    return _requireData(response.data);
  }

  Map<String, dynamic> _requireData(Map<String, dynamic>? data) {
    if (data == null) {
      throw const ServerException('استجابة فارغة من الخادم');
    }
    return data;
  }
}
