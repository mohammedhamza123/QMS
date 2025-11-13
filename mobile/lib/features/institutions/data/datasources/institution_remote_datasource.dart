import '../../../../core/constants/api_constants.dart';
import '../../../../core/network/dio_client.dart';
import '../models/institution_model.dart';

class InstitutionRemoteDataSource {
  const InstitutionRemoteDataSource(this._client);

  final DioClient _client;

  Future<List<InstitutionDirectoryItemModel>> getDirectory({
    String? search,
    String? category,
  }) async {
    final queryParameters = <String, dynamic>{'page': 1, 'page_size': 50};
    if (search != null && search.isNotEmpty) {
      queryParameters['search'] = search;
    }
    if (category != null && category.isNotEmpty) {
      queryParameters['category'] = category;
    }

    final response = await _client.getJson(
      ApiConstants.institutionsDirectory,
      queryParameters: queryParameters,
    );
    final items = response.data?['items'] as List<dynamic>? ?? [];
    return items
        .map(
          (item) => InstitutionDirectoryItemModel.fromJson(
            item as Map<String, dynamic>,
          ),
        )
        .toList();
  }

  Future<InstitutionDetailModel> getInstitutionDetail(int institutionId) async {
    final response = await _client.getJson(
      ApiConstants.institutionDetail(institutionId),
    );
    return InstitutionDetailModel.fromJson(response.data!);
  }

  Future<List<InstitutionModel>> getInstitutions() async {
    final response = await _client.getJson(
      ApiConstants.institutions,
      queryParameters: {'page': 1, 'page_size': 50},
    );
    final items = response.data?['items'] as List<dynamic>? ?? [];
    return items
        .map((item) => InstitutionModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<ServiceTypeModel>> getServiceTypes(int institutionId) async {
    final response = await _client.getList(
      ApiConstants.institutionServiceTypes(institutionId),
    );
    final items = response.data ?? [];
    return items
        .map((item) => ServiceTypeModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }
}
