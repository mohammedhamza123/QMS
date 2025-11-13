import 'package:dartz/dartz.dart';

import '../../../../core/error/exceptions.dart';
import '../../../../core/error/failures.dart';
import '../../domain/entities/institution.dart';
import '../../domain/repositories/institution_repository.dart';
import '../datasources/institution_remote_datasource.dart';

class InstitutionRepositoryImpl implements InstitutionRepository {
  const InstitutionRepositoryImpl(this._remote);

  final InstitutionRemoteDataSource _remote;

  @override
  Future<Either<Failure, List<InstitutionDirectoryItem>>> getDirectory({
    String? search,
    String? category,
  }) async {
    try {
      final items = await _remote.getDirectory(
        search: search,
        category: category,
      );
      return Right(items);
    } on ServerException catch (error) {
      return Left(ServerFailure(error.message));
    } on NetworkException catch (error) {
      return Left(NetworkFailure(error.message));
    }
  }

  @override
  Future<Either<Failure, InstitutionDetail>> getInstitutionDetail(
    int institutionId,
  ) async {
    try {
      final detail = await _remote.getInstitutionDetail(institutionId);
      return Right(detail);
    } on ServerException catch (error) {
      return Left(ServerFailure(error.message));
    } on NetworkException catch (error) {
      return Left(NetworkFailure(error.message));
    }
  }

  @override
  Future<Either<Failure, List<Institution>>> getInstitutions() async {
    try {
      final institutions = await _remote.getInstitutions();
      return Right(institutions);
    } on ServerException catch (error) {
      return Left(ServerFailure(error.message));
    } on NetworkException catch (error) {
      return Left(NetworkFailure(error.message));
    }
  }

  @override
  Future<Either<Failure, List<ServiceType>>> getServiceTypes(
    int institutionId,
  ) async {
    try {
      final serviceTypes = await _remote.getServiceTypes(institutionId);
      return Right(serviceTypes);
    } on ServerException catch (error) {
      return Left(ServerFailure(error.message));
    } on NetworkException catch (error) {
      return Left(NetworkFailure(error.message));
    }
  }
}
