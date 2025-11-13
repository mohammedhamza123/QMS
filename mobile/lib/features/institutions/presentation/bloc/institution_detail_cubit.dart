import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../domain/entities/institution.dart';
import '../../domain/usecases/get_institutions.dart';

class InstitutionDetailCubit extends Cubit<InstitutionDetailState> {
  InstitutionDetailCubit(this._getInstitutionDetail)
    : super(const InstitutionDetailInitial());

  final GetInstitutionDetail _getInstitutionDetail;

  Future<void> load(int institutionId) async {
    emit(const InstitutionDetailLoading());
    final result = await _getInstitutionDetail(institutionId);
    result.fold(
      (failure) => emit(InstitutionDetailFailure(failure.message)),
      (detail) => emit(InstitutionDetailLoaded(detail)),
    );
  }
}

abstract class InstitutionDetailState extends Equatable {
  const InstitutionDetailState();

  @override
  List<Object?> get props => [];
}

class InstitutionDetailInitial extends InstitutionDetailState {
  const InstitutionDetailInitial();
}

class InstitutionDetailLoading extends InstitutionDetailState {
  const InstitutionDetailLoading();
}

class InstitutionDetailLoaded extends InstitutionDetailState {
  const InstitutionDetailLoaded(this.detail);

  final InstitutionDetail detail;

  @override
  List<Object?> get props => [detail];
}

class InstitutionDetailFailure extends InstitutionDetailState {
  const InstitutionDetailFailure(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}
