import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../domain/entities/institution.dart';
import '../../domain/usecases/get_institutions.dart';

abstract class ServiceTypeState extends Equatable {
  const ServiceTypeState();

  @override
  List<Object?> get props => [];
}

class ServiceTypeInitial extends ServiceTypeState {
  const ServiceTypeInitial();
}

class ServiceTypeLoading extends ServiceTypeState {
  const ServiceTypeLoading();
}

class ServiceTypeLoaded extends ServiceTypeState {
  const ServiceTypeLoaded(this.serviceTypes);

  final List<ServiceType> serviceTypes;

  @override
  List<Object?> get props => [serviceTypes];
}

class ServiceTypeFailure extends ServiceTypeState {
  const ServiceTypeFailure(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}

class ServiceTypeCubit extends Cubit<ServiceTypeState> {
  ServiceTypeCubit(this._getServiceTypes) : super(const ServiceTypeInitial());

  final GetServiceTypes _getServiceTypes;

  Future<void> load(int institutionId) async {
    emit(const ServiceTypeLoading());
    final result = await _getServiceTypes(institutionId);
    result.fold(
      (failure) => emit(ServiceTypeFailure(failure.message)),
      (serviceTypes) => emit(ServiceTypeLoaded(serviceTypes)),
    );
  }
}
