import 'package:dio/dio.dart';

import '../../../../core/constants/api_constants.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/network/dio_client.dart';

class ManagementRemoteDataSource {
  const ManagementRemoteDataSource(this._client);

  final DioClient _client;

  Future<List<Map<String, dynamic>>> getInstitutions({
    String? search,
    int page = 1,
    int pageSize = 50,
  }) async {
    final response = await _client.getJson(
      ApiConstants.institutions,
      queryParameters: {
        'page': page,
        'page_size': pageSize,
        if (search != null && search.isNotEmpty) 'search': search,
      },
    );
    return _itemsFromPage(response.data);
  }

  Future<String> uploadInstitutionLogo(String filePath, String fileName) async {
    final form = FormData.fromMap({
      'file': await MultipartFile.fromFile(filePath, filename: fileName),
    });
    final response = await _client.postMultipart(
      ApiConstants.institutionLogos,
      form,
    );
    final logoUrl = response.data?['logo_url'];
    if (logoUrl is! String || logoUrl.isEmpty) {
      throw const ServerException('لم يُحفظ الشعار');
    }
    return logoUrl;
  }

  Future<Map<String, dynamic>> createInstitution(
    Map<String, dynamic> payload,
  ) async {
    final response = await _client.postJson(
      ApiConstants.institutions,
      data: payload,
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> getInstitution(int institutionId) async {
    final response = await _client.getJson(
      ApiConstants.institution(institutionId),
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> updateWorkingHours(
    int institutionId,
    Map<String, dynamic> payload,
  ) async {
    final response = await _client.patchJson(
      ApiConstants.institutionHours(institutionId),
      data: payload,
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> updateInstitution(
    int institutionId,
    Map<String, dynamic> payload,
  ) async {
    final response = await _client.patchJson(
      ApiConstants.institution(institutionId),
      data: payload,
    );
    return _requireData(response.data);
  }

  Future<void> deleteInstitution(int institutionId) async {
    await _client.delete(ApiConstants.institution(institutionId));
  }

  Future<List<Map<String, dynamic>>> getMembers(
    int institutionId, {
    int page = 1,
    int pageSize = 50,
  }) async {
    final response = await _client.getJson(
      ApiConstants.institutionMembers(institutionId),
      queryParameters: {'page': page, 'page_size': pageSize},
    );
    return _itemsFromPage(response.data);
  }

  Future<Map<String, dynamic>> createMember(
    int institutionId,
    Map<String, dynamic> payload,
  ) async {
    final response = await _client.postJson(
      ApiConstants.institutionMembers(institutionId),
      data: payload,
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> updateMember(
    int institutionId,
    int memberId,
    Map<String, dynamic> payload,
  ) async {
    final response = await _client.patchJson(
      ApiConstants.institutionMember(institutionId, memberId),
      data: payload,
    );
    return _requireData(response.data);
  }

  Future<void> deleteMember(int institutionId, int memberId) async {
    await _client.delete(
      ApiConstants.institutionMember(institutionId, memberId),
    );
  }

  Future<Map<String, dynamic>> createServiceType(
    int institutionId,
    Map<String, dynamic> payload,
  ) async {
    final response = await _client.postJson(
      ApiConstants.institutionServiceTypes(institutionId),
      data: payload,
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> updateServiceType(
    int institutionId,
    int serviceTypeId,
    Map<String, dynamic> payload,
  ) async {
    final response = await _client.patchJson(
      ApiConstants.institutionServiceType(institutionId, serviceTypeId),
      data: payload,
    );
    return _requireData(response.data);
  }

  Future<List<Map<String, dynamic>>> getServiceTypes(int institutionId) async {
    final response = await _client.getList(
      ApiConstants.institutionServiceTypes(institutionId),
    );
    return _mapsFromList(response.data);
  }

  Future<List<int>> getAssignments(int institutionId, int memberId) async {
    final response = await _client.getJson(
      ApiConstants.memberAssignments(institutionId, memberId),
    );
    final ids = response.data?['service_type_ids'] as List<dynamic>? ?? [];
    return ids.map((id) => id as int).toList();
  }

  Future<void> replaceAssignments(
    int institutionId,
    int memberId,
    List<int> serviceTypeIds,
  ) async {
    await _client.putJson(
      ApiConstants.memberAssignments(institutionId, memberId),
      data: {'service_type_ids': serviceTypeIds},
    );
  }

  Future<List<Map<String, dynamic>>> getAnnouncements(int institutionId) async {
    final response = await _client.getList(
      ApiConstants.institutionAnnouncements(institutionId),
    );
    return _mapsFromList(response.data);
  }

  Future<Map<String, dynamic>> createAnnouncement(
    int institutionId,
    Map<String, dynamic> payload,
  ) async {
    final response = await _client.postJson(
      ApiConstants.institutionAnnouncements(institutionId),
      data: payload,
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> updateAnnouncement(
    int institutionId,
    int announcementId,
    Map<String, dynamic> payload,
  ) async {
    final response = await _client.patchJson(
      ApiConstants.institutionAnnouncement(institutionId, announcementId),
      data: payload,
    );
    return _requireData(response.data);
  }

  Future<void> deleteAnnouncement(int institutionId, int announcementId) async {
    await _client.delete(
      ApiConstants.institutionAnnouncement(institutionId, announcementId),
    );
  }

  Future<void> deleteServiceType(int institutionId, int serviceTypeId) async {
    await _client.delete(
      ApiConstants.institutionServiceType(institutionId, serviceTypeId),
    );
  }

  Future<Map<String, dynamic>> getAuditLogs({
    int page = 1,
    int pageSize = 20,
  }) async {
    final response = await _client.getJson(
      ApiConstants.auditLogs,
      queryParameters: {'page': page, 'page_size': pageSize},
    );
    return _requireData(response.data);
  }

  Future<Map<String, dynamic>> getRealtimeConnections() async {
    final response = await _client.getJson(ApiConstants.realtimeConnections);
    return _requireData(response.data);
  }

  List<Map<String, dynamic>> _mapsFromList(List<dynamic>? items) {
    return (items ?? []).map((item) => item as Map<String, dynamic>).toList();
  }

  List<Map<String, dynamic>> _itemsFromPage(Map<String, dynamic>? data) {
    if (data == null) return [];
    final items = data['items'] as List<dynamic>? ?? [];
    return items.map((item) => item as Map<String, dynamic>).toList();
  }

  Map<String, dynamic> _requireData(Map<String, dynamic>? data) {
    if (data == null) {
      throw const ServerException('استجابة فارغة من الخادم');
    }
    return data;
  }
}
