import 'package:dartz/dartz.dart';

import '../../../../core/error/failures.dart';
import '../entities/institution.dart';

abstract class InstitutionRepository {
  Future<Either<Failure, List<InstitutionDirectoryItem>>> getDirectory({
    String? search,
    String? category,
  });

  Future<Either<Failure, InstitutionDetail>> getInstitutionDetail(
    int institutionId,
  );

  Future<Either<Failure, List<Institution>>> getInstitutions();

  Future<Either<Failure, List<ServiceType>>> getServiceTypes(int institutionId);
}
