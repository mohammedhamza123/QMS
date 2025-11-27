import '../../../../core/constants/api_constants.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/network/dio_client.dart';
import '../models/ticket_model.dart';

class QueueRemoteDataSource {
  const QueueRemoteDataSource(this._client);

  final DioClient _client;

  Future<TicketModel> joinQueue(int serviceTypeId) async {
    final response = await _client.postJson(
      ApiConstants.queueJoin,
      data: {'service_type_id': serviceTypeId},
    );
    return TicketModel.fromJson(_requireData(response.data));
  }

  Future<TicketModel> getMyTicket() async {
    final response = await _client.getJson(ApiConstants.queueMyTicket);
    return TicketModel.fromJson(_requireData(response.data));
  }

  Future<void> cancelTicket(int ticketId) async {
    await _client.delete(ApiConstants.cancelTicket(ticketId));
  }

  Map<String, dynamic> _requireData(Map<String, dynamic>? data) {
    if (data == null) {
      throw const ServerException('استجابة فارغة من الخادم');
    }
    return data;
  }
}
