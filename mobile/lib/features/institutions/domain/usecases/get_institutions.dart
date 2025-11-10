import 'package:dartz/dartz.dart';
import 'package:equatable/equatable.dart';

import '../../../../core/error/failures.dart';
import '../../../../core/usecase/usecase.dart';
import '../entities/institution.dart';
import '../repositories/institution_repository.dart';

class GetInstitutionDirectory
    implements
        UseCase<
          Either<Failure, List<InstitutionDirectoryItem>>,
          DirectoryParams
        > {
  const GetInstitutionDirectory(this._repository);

  final InstitutionRepository _repository;

  @override
  Future<Either<Failure, List<InstitutionDirectoryItem>>> call(
    DirectoryParams params,
  ) {
    return _repository.getDirectory(
      search: params.search,
      category: params.category,
    );
  }
}

class DirectoryParams extends Equatable {
  const DirectoryParams({this.search, this.category});

  final String? search;
  final String? category;

  @override
  List<Object?> get props => [search, category];
}

class GetInstitutionDetail
    implements UseCase<Either<Failure, InstitutionDetail>, int> {
  const GetInstitutionDetail(this._repository);

  final InstitutionRepository _repository;

  @override
  Future<Either<Failure, InstitutionDetail>> call(int institutionId) {
    return _repository.getInstitutionDetail(institutionId);
  }
}

class GetInstitutions
    implements UseCase<Either<Failure, List<Institution>>, NoParams> {
  const GetInstitutions(this._repository);

  final InstitutionRepository _repository;

  @override
  Future<Either<Failure, List<Institution>>> call(NoParams params) {
    return _repository.getInstitutions();
  }
}

class GetServiceTypes
    implements UseCase<Either<Failure, List<ServiceType>>, int> {
  const GetServiceTypes(this._repository);

  final InstitutionRepository _repository;

  @override
  Future<Either<Failure, List<ServiceType>>> call(int institutionId) {
    return _repository.getServiceTypes(institutionId);
  }
}
